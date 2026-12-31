"""SPDX-License-Identifier: Apache-2.0
Fail-closed local commitment kernel. Actual PyJWT EdDSA, not a new signature
scheme. Keys are supplied by the role operator; this synthetic profile is not
a production OAuth issuer, trust registry, revocation service, or payment rail.
"""
import base64,hashlib,json,re,sqlite3,time
from pathlib import Path
import jwt
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey,Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import Encoding,PublicFormat

DOMAINS=("digital-build","equipment-reservation")
TOKEN_TYPES={"delegation":"oc-delegation+jwt","commitment":"oc-commitment+jwt","observation":"oc-observation+jwt"}
TX=re.compile(r"[A-Za-z0-9_-]{1,100}\Z")
HASH=re.compile(r"[0-9a-f]{64}\Z")
class Denied(ValueError):pass
class Conflict(ValueError):pass

def canonical(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
def digest(v):return hashlib.sha256(canonical(v)).hexdigest()
def token_digest(v):return hashlib.sha256(v.encode("ascii")).hexdigest()
def terms(domain):
    if domain not in DOMAINS:raise Denied("domain")
    return {"domain":domain,"service":domain,"units":1,"limit":12,"cost":2}
def effect_id(tx,termhash):return digest({"tx":tx,"terms":termhash})
def public(key):return key.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw).hex()
def pubkey(key):
    try:return Ed25519PublicKey.from_public_bytes(bytes.fromhex(key))
    except (ValueError,TypeError):raise Denied("public-key")
def private_file(filename):
    # Local harness files have owner-only permission. A production role uses an
    # isolated signer/HSM or credential service, not these fixture key files.
    p=Path(filename)
    if p.stat().st_mode&0o077:raise Denied("private-file-permissions")
    return Ed25519PrivateKey.from_private_bytes(bytes.fromhex(p.read_text().strip()))
def strict_json(raw):
    def pairs(items):
        out={}
        for k,v in items:
            if k in out:raise Denied("duplicate-json-key")
            out[k]=v
        return out
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda _: (_ for _ in ()).throw(Denied("nonfinite-json")))
def decode_segment(segment):
    if not re.fullmatch(r"[A-Za-z0-9_-]+",segment):raise Denied("bad-jws-segment")
    return strict_json(base64.urlsafe_b64decode(segment+"="*(-len(segment)%4)))
def sign(key,kind,claims):
    return jwt.encode(claims,key,algorithm="EdDSA",headers={"typ":TOKEN_TYPES[kind]})
def verify(token,key,kind,issuer,audience,fields):
    # Do not trust token-selected key URLs, types, algorithms or identity.
    try:
        if not isinstance(token,str) or not 0<len(token)<=8192:raise Denied("token-length")
        h,p,s=token.split(".")
        header=decode_segment(h);body=decode_segment(p)
        if header!={"alg":"EdDSA","typ":TOKEN_TYPES[kind]}:raise Denied("token-type-or-algorithm")
        if type(body) is not dict or set(body)!=set(fields):raise Denied("claim-shape")
        if any(type(body.get(x)) is not int for x in ("iat","nbf","exp")):raise Denied("clock-claim-type")
        actual=jwt.decode(token,pubkey(key),algorithms=["EdDSA"],issuer=issuer,audience=audience,options={"require":["iat","nbf","exp","iss","aud","sub","jti"],"strict_aud":True})
        if actual!=body or not TX.fullmatch(body["sub"]) or not TX.fullmatch(body["jti"]):raise Denied("claim-identity")
        if not body["iat"]<=body["nbf"]<body["exp"] or body["exp"]-body["iat"]>600:raise Denied("clock-scope")
        return actual
    except (jwt.PyJWTError,ValueError,TypeError,KeyError,UnicodeError) as e:raise Denied("invalid-token") from e

DELEGATION_FIELDS=("iss","aud","sub","jti","iat","nbf","exp","tx","terms_sha256","budget")
COMMIT_FIELDS=("iss","aud","sub","jti","iat","nbf","exp","tx","terms_sha256","delegation_sha256")
OBS_FIELDS=("iss","aud","sub","jti","iat","nbf","exp","tx","terms_sha256","delegation_sha256","commitment_sha256","effect_id","domain","status")
def claims_base(kind,domain,client,tx,exp):
    if not TX.fullmatch(tx) or not TX.fullmatch(client):raise Denied("id")
    now=int(time.time())
    iss={"delegation":"oc-authority","commitment":"oc-merchant:"+domain,"observation":"oc-observer:"+domain}[kind]
    aud={"delegation":"oc-service:"+domain,"commitment":"oc-receiver:"+domain,"observation":"oc-verifier:"+domain}[kind]
    return {"iss":iss,"aud":aud,"sub":client,"jti":tx,"iat":now,"nbf":now,"exp":exp,"tx":tx}
def delegation(key,domain,tx,client,budget,exp,termhash=None):
    b=claims_base("delegation",domain,client,tx,exp)
    b.update(terms_sha256=termhash or digest(terms(domain)),budget=budget)
    return sign(key,"delegation",b)
def check_grant(grant,key,domain,tx,t,client=None,*,budget=True):
    if not TX.fullmatch(tx) or t!=terms(domain):raise Denied("terms")
    b=verify(grant,key,"delegation","oc-authority","oc-service:"+domain,DELEGATION_FIELDS)
    if b["tx"]!=tx or b["jti"]!=tx or b["terms_sha256"]!=digest(t) or (client is not None and b["sub"]!=client):raise Denied("delegation-scope")
    if type(b["budget"]) is not int or b["budget"]<0 or (budget and b["budget"]<t["cost"]):raise Denied("budget")
    return b
def make_receipt(key,domain,tx,t,gbody,grant):
    b=claims_base("commitment",domain,gbody["sub"],tx,gbody["exp"])
    b.update(terms_sha256=digest(t),delegation_sha256=token_digest(grant))
    return sign(key,"commitment",b)
def check_receipt(receipt,merchant,domain,tx,t,gbody,grant):
    b=verify(receipt,merchant,"commitment","oc-merchant:"+domain,"oc-receiver:"+domain,COMMIT_FIELDS)
    if any((b["tx"]!=tx,b["jti"]!=tx,b["sub"]!=gbody["sub"],b["terms_sha256"]!=digest(t),b["delegation_sha256"]!=token_digest(grant),b["exp"]>gbody["exp"])):raise Denied("commitment-scope")
    return b
def connect(path):
    c=sqlite3.connect(path,timeout=10,isolation_level=None)
    return c
def init(path,role):
    with connect(path) as c:
        c.execute("PRAGMA journal_mode=WAL")
        if role=="merchant":
            c.execute("CREATE TABLE IF NOT EXISTS commits(tx TEXT PRIMARY KEY,terms_sha256 TEXT NOT NULL,grant_sha256 TEXT NOT NULL,receipt TEXT NOT NULL)")
            cols=[x[1] for x in c.execute("PRAGMA table_info(commits)")]
            if cols!=["tx","terms_sha256","grant_sha256","receipt"]:raise Denied("old merchant database: use a fresh test database; no silent migration")
        else:
            c.execute("CREATE TABLE IF NOT EXISTS effects(tx TEXT PRIMARY KEY,effect_id TEXT UNIQUE NOT NULL,terms_sha256 TEXT NOT NULL,grant_sha256 TEXT NOT NULL,receipt_sha256 TEXT NOT NULL,client TEXT NOT NULL,domain TEXT NOT NULL)")
            cols=[x[1] for x in c.execute("PRAGMA table_info(effects)")]
            if cols!=["tx","effect_id","terms_sha256","grant_sha256","receipt_sha256","client","domain"]:raise Denied("old receiver database: use fresh database")
def commit(db,domain,tx,t,grant,client,authority,merchant_key):
    # Serialize check + insert under one write transaction. Return the stored
    # receipt only after durable commit; a conflicting request cannot get a yes.
    with connect(db) as c:
        c.execute("BEGIN IMMEDIATE")
        try:
            g=check_grant(grant,authority,domain,tx,t,client)
            fp,gh=digest(t),token_digest(grant)
            old=c.execute("SELECT terms_sha256,grant_sha256,receipt FROM commits WHERE tx=?",(tx,)).fetchone()
            if old:
                if old[:2]!=(fp,gh):raise Conflict("commit-conflict")
                receipt=old[2]
            else:
                receipt=make_receipt(merchant_key,domain,tx,t,g,grant)
                c.execute("INSERT INTO commits VALUES(?,?,?,?)",(tx,fp,gh,receipt))
            c.commit()
        except BaseException:c.rollback();raise
    return receipt
def perform(db,domain,tx,t,grant,receipt,eid,authority,merchant):
    with connect(db) as c:
        c.execute("BEGIN IMMEDIATE")
        try:
            g=check_grant(grant,authority,domain,tx,t)
            check_receipt(receipt,merchant,domain,tx,t,g,grant)
            fp=digest(t)
            if eid!=effect_id(tx,fp):raise Denied("effect-id")
            gh,rh=token_digest(grant),token_digest(receipt)
            expected=(eid,fp,gh,rh,g["sub"],domain)
            old=c.execute("SELECT effect_id,terms_sha256,grant_sha256,receipt_sha256,client,domain FROM effects WHERE tx=?",(tx,)).fetchone()
            if old and old!=expected:raise Conflict("effect-conflict")
            if not old:c.execute("INSERT INTO effects VALUES(?,?,?,?,?,?,?)",(tx,*expected))
            c.commit()
        except BaseException:c.rollback();raise
    return {"effect_id":eid,"status":"recorded","replayed":bool(old)}
def observe(db,domain,key):
    # The observer role reads only the receiver database, with a distinct key.
    # It is not an independently administered physical observer in this study.
    with sqlite3.connect(f"file:{Path(db).resolve()}?mode=ro",uri=True) as c:
        rows=c.execute("SELECT tx,effect_id,terms_sha256,grant_sha256,receipt_sha256,client,domain FROM effects ORDER BY tx").fetchall()
    result=[]
    for tx,eid,fp,gh,rh,client,rdomain in rows:
        if rdomain!=domain:raise Denied("observation-domain")
        b=claims_base("observation",domain,client,tx,int(time.time())+300)
        b.update(terms_sha256=fp,delegation_sha256=gh,commitment_sha256=rh,effect_id=eid,domain=domain,status="recorded")
        result.append(sign(key,"observation",b))
    return result
