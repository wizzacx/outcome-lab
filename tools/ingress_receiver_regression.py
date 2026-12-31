"""Post-score integration regression: real resource receiver uses exact ingress."""
import argparse,importlib.util,json,os,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];HERE=ROOT/"research-design/EXP-044-v1"
sys.path.insert(0,str(HERE))
spec=importlib.util.spec_from_file_location("exp44_run",HERE/"run.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PrivateFormat,NoEncryption
from reservation_resource import merchant_commit
from sdk_agency import pub
from canonical_contract import canonical
def main(output):
    os.environ.update({"NO_PROXY":"127.0.0.1,localhost","no_proxy":"127.0.0.1,localhost"})
    keys=[Ed25519PrivateKey.generate() for _ in range(3)]
    with tempfile.TemporaryDirectory() as d:
        base=Path(d);pt,pg,lg=m.prev.start_pg(base)
        try:
            m.prev.init(pt)
            kf=base/"scheduler.key";kf.write_bytes(keys[2].private_bytes(Encoding.PEM,PrivateFormat.PKCS8,NoEncryption()));kf.chmod(0o600)
            arm="profile";approved=m.registry(arm);sp,url=m.scheduler(base,pt,arm,keys,approved)
            try:
                c=m.contract(arm,"v1","v2","exact-ingress-regression",{"resource":"555","action":"reserve","currency":"CAD","minor":2000,"start":"2030-01-01T10:00:00Z","end":"2030-01-01T11:00:00Z"})
                g=m.prev.token(c,keys[0]);r=merchant_commit(base/"m.db",c,g,pub(keys[0]),keys[1],approved)["receipt"]
                raw=canonical({"contract":c,"grant":g,"receipt":r}).decode()
                decimal=raw.replace('"price_minor":2000','"price_minor":2000.0')
                trap=raw.replace('"price_minor":2000','"price_minor":2000.00000000000000000001')
                dup=raw.replace('"price_minor":2000','"price_minor":1,"price_minor":2000')
                p=m.call(url,"/reserve",trap);q=m.call(url,"/reserve",dup)
                assert p["response"]["state"]==q["response"]["state"]=="blocked" and len(m.prev.ledger(pt,arm))==0
                a=m.call(url,"/reserve",decimal);b=m.call(url,"/reserve",raw)
                assert a["response"]=={"state":"reserved","replayed":False} and b["response"]=={"state":"reserved","replayed":True}
                ledger=m.prev.ledger(pt,arm);assert len(ledger)==1
                report={"schema":"receiver-exact-ingress-regression-v1","precision_trap_blocked":1,"duplicate_blocked":1,"integral_decimal_accepted":1,"canonical_retry_replayed":1,"durable_rows":len(ledger),"wire":[p,q,a,b],"resource_rows":ledger,"roles":{"authority":pub(keys[0]),"merchant":pub(keys[1]),"scheduler":pub(keys[2])}}
                output.write_text(json.dumps(report,sort_keys=True)+"\n");print("Receiver: exact decimal accepted, precision trap and duplicate refused, canonical retry replayed, one durable row")
            finally:m.stop(sp);sp.stdout.close()
        finally:pg.terminate();pg.wait(timeout=15);lg.close()
def audit(path):
    from semantic_reservation_evidence import verify_proof,durable
    t=json.loads(path.read_text());assert t["schema"]=="receiver-exact-ingress-regression-v1"
    p,q,a,b=t["wire"]
    fixture=json.loads(b["request"]);c,g,r=(fixture[k] for k in ("contract","grant","receipt"))
    verify_proof(c,g,r,t["roles"])
    raw=b["request"]
    assert p["request"]==raw.replace('"price_minor":2000','"price_minor":2000.00000000000000000001') and q["request"]==raw.replace('"price_minor":2000','"price_minor":1,"price_minor":2000') and a["request"]==raw.replace('"price_minor":2000','"price_minor":2000.0')
    assert p["response"]["state"]==q["response"]["state"]=="blocked"
    assert a["response"]=={"state":"reserved","replayed":False} and b["response"]=={"state":"reserved","replayed":True}
    assert t["resource_rows"]==[durable(c,g,r)]
    assert all(t[k]==1 for k in ("precision_trap_blocked","duplicate_blocked","integral_decimal_accepted","canonical_retry_replayed","durable_rows"))
    print("Post-score receiver trace: signed binding, precision refusal and one durable row checked.")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("output",type=Path);p.add_argument("--audit",action="store_true");a=p.parse_args();audit(a.output) if a.audit else main(a.output)
