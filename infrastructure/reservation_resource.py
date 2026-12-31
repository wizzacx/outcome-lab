"""Synthetic resource-owner booking API; no external access or real reservation."""
import argparse,json,re,sqlite3,time,hashlib
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from pathlib import Path
import psycopg
from cryptography.hazmat.primitives.serialization import load_pem_private_key
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from canonical_contract import canonical,digest
from portable_authority import check
from portable_lifecycle import ISSUER,RESOURCE,merchant_token,verify_commit,token_sha
def valid(c,approved=None):
    # Legacy EXP-043 profile remains unchanged. New deployments explicitly
    # pin locally approved pairs and exact mapping artifact digests.
    def profile_ok():
        pair=c["buyer_profile"]+"|"+c["seller_profile"]
        if approved is None:return pair=="buyer-json-v1|seller-rdf-v1"
        return c["mapping_sha256"] in approved.get(pair,[])

    try:
        return (set(c)=={"version","service","mapping_sha256","buyer_profile","seller_profile","transaction","resource","buyer","start","end","price_minor","currency","action"} and c["version"]=="oc-portable-v1" and c["service"]=="equipment-reservation" and c["action"]=="reserve" and re.fullmatch(r"[a-f0-9]{64}",c["mapping_sha256"]) and profile_ok() and type(c["resource"]) is int and 0<=c["resource"]<=1000000000 and c["end"]>c["start"] and c["currency"]=="CAD" and type(c["price_minor"]) is int and 0<=c["price_minor"]<=100000000)
    except (TypeError,KeyError):return False
def authorized(c,g,key,action,approved=None):
    return valid(c,approved) and check(c,g,authority_public=key,issuer=ISSUER,resource=RESOURCE,subject=c["buyer"],action=action)
def merchant_commit(db,c,g,authority,merchant,approved=None):
    if not authorized(c,g,authority,"commit",approved):return {"state":"blocked","reason":"authority"}
    with sqlite3.connect(db,isolation_level=None) as z:
        z.execute("CREATE TABLE IF NOT EXISTS commitments(tx TEXT PRIMARY KEY,contract TEXT,grant_hash TEXT,receipt TEXT)")
        z.execute("BEGIN IMMEDIATE")
        old=z.execute("SELECT contract,grant_hash,receipt FROM commitments WHERE tx=?",(c["transaction"],)).fetchone()
        h,gh=digest(c),token_sha(g)
        if old:
            if old[:2]!=(h,gh):return {"state":"blocked","reason":"commitment-conflict"}
            return {"state":"committed","receipt":old[2],"replayed":True}
        receipt=merchant_token(c,g,merchant)
        z.execute("INSERT INTO commitments VALUES (?,?,?,?)",(c["transaction"],h,gh,receipt));z.commit()
        return {"state":"committed","receipt":receipt,"replayed":False}
def packet(body,key):return {"body":body,"signature":key.sign(canonical(body)).hex()}
def observed_ok(c,receipt,proof,pub):
    if proof is None:return {"enforcement":"hold","booking":"not-established","pickup":"not-established","reason":"missing-observation"}
    try:
        b=proof["body"];Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub)).verify(bytes.fromhex(proof["signature"]),canonical(b))
        expected={"kind":"reservation-confirmed","transaction":c["transaction"],"contract_sha256":digest(c),"receipt_sha256":token_sha(receipt),"resource":c["resource"],"start":c["start"],"end":c["end"],"active":True}
        if b!=expected:raise ValueError("observation mismatch")
        return {"enforcement":"approve","booking":"verified-met","pickup":"not-established","reason":"resource-confirmation"}
    except Exception:return {"enforcement":"block","booking":"not-established","pickup":"not-established","reason":"invalid-binding-or-type"}
def run(a):
    key=load_pem_private_key(Path(a.keyfile).read_bytes(),None)
    approved=json.loads(Path(a.agreements_file).read_text()) if a.agreements_file else None
    def reserve(v):
        c,g,r=v["contract"],v["grant"],v["receipt"]
        if not authorized(c,g,a.authority,"execute",approved) or not verify_commit(c,g,r,a.merchant):return {"state":"blocked","reason":"authority-or-commitment"}
        # Cooperating writers serialize one resource inside the database, not
        # through process-local locks. GiST exclusion remains authoritative
        # against overlapping ranges, independently of this advisory lock.
        # Retry only complete rolled-back transactions; unknown connection
        # failure is not evidence that a write did not happen.
        for attempt in range(3):
            try:
                with psycopg.connect(host="127.0.0.1",port=a.pgport,user="postgres",dbname="postgres",connect_timeout=3) as z:
                    z.execute("SET LOCAL lock_timeout = '2s'")
                    z.execute("SET LOCAL statement_timeout = '4s'")
                    z.execute("SELECT pg_advisory_xact_lock(%s::bigint)",(c["resource"],))
                    if not authorized(c,g,a.authority,"execute",approved) or not verify_commit(c,g,r,a.merchant):
                        return {"state":"blocked","reason":"authority-or-commitment"}
                    old=z.execute(f"SELECT contract,grant_hash,receipt_hash FROM {a.table} WHERE tx=%s",(c["transaction"],)).fetchone()
                    fp=(digest(c),token_sha(g),token_sha(r))
                    if old:
                        return {"state":"reserved","replayed":True} if tuple(old)==fp else {"state":"blocked","reason":"transaction-conflict"}
                    z.execute(f"INSERT INTO {a.table}(tx,resource,slot,contract,grant_hash,receipt_hash,start_iso,end_iso) VALUES (%s,%s,tstzrange(%s,%s,'[)'),%s,%s,%s,%s,%s)",(c["transaction"],c["resource"],c["start"],c["end"],*fp,c["start"],c["end"]))
                    z.commit()
                    return {"state":"reserved","replayed":False}
            except psycopg.errors.ExclusionViolation:return {"state":"blocked","reason":"resource-overlap","sqlstate":"23P01"}
            except (psycopg.errors.DeadlockDetected,psycopg.errors.SerializationFailure,psycopg.errors.UniqueViolation,psycopg.errors.LockNotAvailable) as exc:
                if attempt==2:return {"state":"unresolved","reason":"transaction-retry-exhausted","sqlstate":exc.sqlstate}
                time.sleep(.015*(attempt+1))
            except psycopg.OperationalError:
                return {"state":"unresolved","reason":"database-state-unknown"}
            except psycopg.Error:
                return {"state":"unresolved","reason":"database-error"}
        return {"state":"unresolved","reason":"transaction-retry-exhausted"}
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def respond(self,x,status=200):
            data=canonical(x);self.send_response(status);self.send_header("Content-Type","application/json");self.send_header("Content-Length",str(len(data)));self.end_headers();self.wfile.write(data)
        def do_POST(self):
            if self.path!="/reserve":return self.respond({"error":"path"},404)
            try:
                from canonical_contract import parse
                n=int(self.headers["Content-Length"])
                if not 0<n<=100000:raise ValueError()
                raw=self.rfile.read(n)
                if approved is not None:
                    # New approved mapping profile only: reject precision loss
                    # and ambiguous input before JCS, authority or writes.
                    from exact_ingress import normalize_request
                    value=normalize_request(raw)
                    if value is None:raise ValueError("invalid exact ingress")
                else:value=parse(raw)
                return self.respond(reserve(value))
            except (ValueError,KeyError,TypeError):return self.respond({"state":"blocked","reason":"malformed"})
        def do_GET(self):
            tx=self.path.removeprefix("/booking/")
            if not self.path.startswith("/booking/") or not re.fullmatch(r"[a-z0-9-]{1,100}",tx):return self.respond({"error":"path"},404)
            with psycopg.connect(host="127.0.0.1",port=a.pgport,user="postgres",dbname="postgres",options="-c default_transaction_read_only=on") as z:
                row=z.execute(f"SELECT resource,contract,receipt_hash,start_iso,end_iso,active FROM {a.table} WHERE tx=%s",(tx,)).fetchone()
            if not row:return self.respond({"error":"absent"},404)
            resource,h,rh,b,e,active=row
            return self.respond(packet({"kind":"reservation-confirmed","transaction":tx,"resource":resource,"contract_sha256":h,"receipt_sha256":rh,"start":b,"end":e,"active":active},key))
    s=ThreadingHTTPServer(("127.0.0.1",a.port),Handler);print(s.server_port,flush=True);s.serve_forever()
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--pgport",type=int,required=True);p.add_argument("--port",type=int,default=0);p.add_argument("--table",choices=["manual","profile","direct","jq"],required=True);p.add_argument("--keyfile",required=True);p.add_argument("--agreements-file");p.add_argument("--authority",required=True);p.add_argument("--merchant",required=True);run(p.parse_args())
