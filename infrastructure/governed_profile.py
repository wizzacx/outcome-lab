"""Experimental TUF-backed profile policy + transactional resource boundary.

No private keys in policy; no external businesses. TUF verifies distribution,
not legal authority. Policy epoch and effect disposition are application logic.
"""
from pathlib import Path
import json,re,time
from tuf.ngclient import Updater
from canonical_contract import canonical,digest,parse
from reservation_resource import authorized,packet
from portable_lifecycle import verify_commit,token_sha
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
import psycopg

TARGET="reservation-policy.json"
def verified_target(url,cache,bootstrap=None):
    cache=Path(cache);cache.mkdir(parents=True,exist_ok=True)
    u=Updater(str(cache),url+"/metadata/",str(cache),url+"/targets/",bootstrap=bootstrap)
    u.refresh()
    info=u.get_targetinfo(TARGET)
    if info is None:raise LookupError("target absent")
    path=u.download_target(info,str(cache/"downloaded-policy.json"))
    return Path(path).read_bytes()
def valid_policy(raw):
    x=parse(raw)
    if not isinstance(x,dict) or set(x)!={"schema","epoch","expires","active","revoked","allow_cancel"} or x["schema"]!="reservation-policy-v1" or type(x["epoch"]) is not int or x["epoch"]<1 or type(x["expires"]) is not int or x["expires"]<=int(time.time()) or type(x["allow_cancel"]) is not bool:raise ValueError("policy shape/time")
    if type(x["active"]) is not dict or type(x["revoked"]) is not list:raise ValueError("registry")
    for p,hs in x["active"].items():
        if not re.fullmatch(r"[a-z0-9-]+\|[a-z0-9-]+",p) or type(hs) is not list or len(set(hs))!=len(hs) or any(not isinstance(h,str) or not re.fullmatch(r"[0-9a-f]{64}",h) for h in hs):raise ValueError("pairs")
    if any(not isinstance(h,str) or not re.fullmatch(r"[0-9a-f]{64}",h) for h in x["revoked"]) or any(h in x["revoked"] for hs in x["active"].values() for h in hs):raise ValueError("revocation")
    return x
def conn(pgport):
    return psycopg.connect(host="127.0.0.1",port=pgport,user="postgres",dbname="postgres",connect_timeout=3)
def initialize(pgport):
    with conn(pgport) as z:
        z.execute("CREATE TABLE governance (singleton boolean PRIMARY KEY CHECK(singleton), epoch bigint NOT NULL, body jsonb, hash text, ready boolean NOT NULL)")
        z.execute("INSERT INTO governance VALUES (true,0,NULL,NULL,false)")
        z.execute("""CREATE TABLE governed_booking (tx text PRIMARY KEY, resource bigint NOT NULL, resource_span int8range GENERATED ALWAYS AS(int8range(resource,resource+1,'[)')) STORED, slot tstzrange NOT NULL, contract text NOT NULL, grant_hash text NOT NULL, receipt_hash text NOT NULL, buyer text NOT NULL, mapping text NOT NULL, epoch bigint NOT NULL, can_cancel boolean NOT NULL, active boolean NOT NULL, cancel_hash text, EXCLUDE USING GIST(resource_span WITH &&,slot WITH &&) WHERE(active))""")
def install(pgport,raw):
    try:p=valid_policy(raw)
    except (ValueError,TypeError,KeyError):mark_unready(pgport);return {"state":"hold","reason":"invalid-policy"}
    h=digest(p)
    with conn(pgport) as z:
        old=z.execute("SELECT epoch,hash,body FROM governance WHERE singleton FOR UPDATE").fetchone()
        if p["epoch"]<old[0] or (p["epoch"]==old[0] and old[1]!=h) or (old[2] and not set(old[2]["revoked"])<=set(p["revoked"])):
            z.execute("UPDATE governance SET ready=false WHERE singleton");return {"state":"hold","reason":"application-epoch-rollback-or-conflict"}
        z.execute("UPDATE governance SET epoch=%s,body=%s::jsonb,hash=%s,ready=true WHERE singleton",(p["epoch"],canonical(p).decode(),h))
        return {"state":"installed","epoch":p["epoch"],"hash":h}
def mark_unready(pgport):
    with conn(pgport) as z:z.execute("UPDATE governance SET ready=false WHERE singleton")
def refresh_install(pgport,url,cache,bootstrap=None):
    try:raw=verified_target(url,cache,bootstrap)
    except Exception as e:mark_unready(pgport);return {"state":"hold","reason":type(e).__name__}
    return install(pgport,raw)
def state(pgport):
    with conn(pgport) as z:
        p=z.execute("SELECT epoch,hash,ready FROM governance WHERE singleton").fetchone()
        rows=z.execute("SELECT tx,resource,contract,grant_hash,receipt_hash,buyer,mapping,epoch,can_cancel,active,cancel_hash FROM governed_booking ORDER BY tx").fetchall()
        return {"policy":{"epoch":p[0],"hash":p[1],"ready":p[2]},"rows":[list(r) for r in rows]}
def binding(c,g,r):return digest(c),token_sha(g),token_sha(r)
def emit_booking(row,replayed):
    return {"state":"reserved" if row[9] else "cancelled","replayed":replayed,"epoch":row[7]}
def execute(pgport,c,g,r,authority,merchant):
    # Verify the immutable contract + signatures even for historical replay.
    pair=c["buyer_profile"]+"|"+c["seller_profile"];m=c["mapping_sha256"]
    if not authorized(c,g,authority,"execute",{pair:[m]}) or not verify_commit(c,g,r,merchant):return {"state":"blocked","reason":"authority-or-commitment"}
    fp=binding(c,g,r)
    try:
        with conn(pgport) as z:
            z.execute("SET LOCAL lock_timeout='2s'")
            z.execute("SELECT pg_advisory_xact_lock(%s::bigint)",(c["resource"],))
            epoch,p,ready=z.execute("SELECT epoch,body,ready FROM governance WHERE singleton FOR SHARE").fetchone()
            row=z.execute("SELECT tx,resource,contract,grant_hash,receipt_hash,buyer,mapping,epoch,can_cancel,active,cancel_hash FROM governed_booking WHERE tx=%s",(c["transaction"],)).fetchone()
            if row:return emit_booking(row,True) if tuple(row[2:5])==fp else {"state":"blocked","reason":"transaction-conflict"}
            if not ready or not p or p["expires"]<=int(time.time()):return {"state":"hold","reason":"policy-unavailable"}
            if not authorized(c,g,authority,"execute",p["active"]) or not verify_commit(c,g,r,merchant):return {"state":"blocked","reason":"inactive-map-or-expired-grant"}
            z.execute("""INSERT INTO governed_booking (tx,resource,slot,contract,grant_hash,receipt_hash,buyer,mapping,epoch,can_cancel,active) VALUES (%s,%s,tstzrange(%s,%s,'[)'),%s,%s,%s,%s,%s,%s,%s,true)""",(c["transaction"],c["resource"],c["start"],c["end"],*fp,c["buyer"],m,epoch,p["allow_cancel"]))
            z.commit();return {"state":"reserved","replayed":False,"epoch":epoch}
    except psycopg.errors.ExclusionViolation:return {"state":"blocked","reason":"resource-overlap"}
    except psycopg.Error:return {"state":"unresolved","reason":"database"}
def cancel(pgport,grant,authority):
    # Separate operation-specific signed grant; old execute grant not authority.
    try:
        b=grant["body"];Ed25519PublicKey.from_public_bytes(bytes.fromhex(authority)).verify(bytes.fromhex(grant["signature"]),canonical(b))
        if set(b)!={"action","transaction","buyer","contract_sha256","receipt_sha256","exp","nonce"} or b["action"]!="cancel" or type(b["exp"]) is not int or not int(time.time())<b["exp"]<=int(time.time())+600:raise ValueError()
    except Exception:return {"state":"blocked","reason":"invalid-cancellation-grant"}
    h=digest(grant)
    try:
        with conn(pgport) as z:
            z.execute("SET LOCAL lock_timeout='5s'")
            row=z.execute("SELECT resource FROM governed_booking WHERE tx=%s",(b["transaction"],)).fetchone()
            if not row:return {"state":"blocked","reason":"unknown-booking"}
            z.execute("SELECT pg_advisory_xact_lock(%s::bigint)",(row[0],))
            r=z.execute("SELECT contract,receipt_hash,buyer,can_cancel,active,cancel_hash FROM governed_booking WHERE tx=%s FOR UPDATE",(b["transaction"],)).fetchone()
            if int(time.time())>=b["exp"]:return {"state":"blocked","reason":"cancellation-expired-while-waiting"}
            if tuple(r[:3])!=(b["contract_sha256"],b["receipt_sha256"],b["buyer"]) or not r[3]:return {"state":"blocked","reason":"cancellation-scope"}
            if not r[4]:return {"state":"cancelled","replayed":True} if r[5]==h else {"state":"blocked","reason":"cancellation-conflict"}
            z.execute("UPDATE governed_booking SET active=false,cancel_hash=%s WHERE tx=%s",(h,b["transaction"]));z.commit()
            return {"state":"cancelled","replayed":False}
    except psycopg.Error:return {"state":"unresolved","reason":"database"}
def observe(pgport,tx,key):
    with conn(pgport) as z:
        r=z.execute("SELECT contract,receipt_hash,resource,mapping,epoch,active,cancel_hash FROM governed_booking WHERE tx=%s",(tx,)).fetchone()
        if not r:return {"state":"absent"}
        return packet({"kind":"governed-resource-state","transaction":tx,"contract_sha256":r[0],"receipt_sha256":r[1],"resource":r[2],"mapping_sha256":r[3],"epoch":r[4],"active":r[5],"cancellation_sha256":r[6]},key)
