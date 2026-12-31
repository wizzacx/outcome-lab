"""Post-score fault: expiry while cancellation waits for resource lock."""
import argparse,importlib.util,json,os,subprocess,sys,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];HERE=ROOT/"research-design/EXP-046-v1";sys.path.insert(0,str(ROOT/"infrastructure"));sys.path.insert(0,str(HERE))
from governed_profile import initialize,refresh_install,execute,state
from repository import Repo,server
from reservation_resource import merchant_commit,packet
from canonical_contract import digest
from portable_lifecycle import token_sha
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from sdk_agency import pub
sys.path.insert(0,str(HERE.parent/"EXP-044-v1"));spec=importlib.util.spec_from_file_location("exp44",HERE.parent/"EXP-044-v1"/"run.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
from semantic_reservation_evidence import verify_proof,sha
def run(output):
    os.environ.update({"NO_PROXY":"127.0.0.1,localhost","no_proxy":"127.0.0.1,localhost","PYTHONPATH":str(ROOT/"infrastructure")})
    a,b=[Ed25519PrivateKey.generate() for _ in range(2)]
    with tempfile.TemporaryDirectory() as d:
        base=Path(d);pt,pg,lg=m.prev.start_pg(base);initialize(pt);rep=Repo(base/"repo")
        try:
            policy={"schema":"reservation-policy-v1","epoch":1,"expires":int(time.time())+600,"active":{"buyer-python-v1|seller-node-v1":[m.pin("profile","v1","v1")]},"revoked":[],"allow_cancel":True}
            files=rep.make(1,policy);rep.publish(files)
            with server(rep.root) as url:assert refresh_install(pt,url,base/"cache",rep.bootstrap)["state"]=="installed"
            results=[]
            for i,mode in enumerate(("before","after")):
                c=m.contract("profile","v1","v1",f"expiry-{i}",{"resource":str(700+i),"start":"2030-01-01T10:00:00Z","end":"2030-01-01T11:00:00Z","minor":2000,"currency":"CAD","action":"reserve"})
                g=m.prev.token(c,a);r=merchant_commit(base/"merchant.db",c,g,pub(a),b,policy["active"])["receipt"]
                assert execute(pt,c,g,r,pub(a),pub(b))["state"]=="reserved"
                grant=packet({"action":"cancel","transaction":c["transaction"],"buyer":c["buyer"],"contract_sha256":digest(c),"receipt_sha256":token_sha(r),"exp":int(time.time())+4,"nonce":"expiry-"+mode},a)
                src=HERE/"post-score"/"governed_profile_before.py" if mode=="before" else ROOT/"infrastructure"/"governed_profile.py"
                code="import importlib.util,json,sys; s=importlib.util.spec_from_file_location('tested',sys.argv[1]); m=importlib.util.module_from_spec(s);s.loader.exec_module(m); print(json.dumps(m.cancel(int(sys.argv[2]),json.load(sys.stdin),sys.argv[3])))"
                with m.prev.connect(pt) as hold:
                    hold.execute("SELECT pg_advisory_xact_lock(%s::bigint)",(c["resource"],))
                    child=subprocess.Popen([sys.executable,"-B","-c",code,str(src),str(pt),pub(a)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
                    child.stdin.write(json.dumps(grant));child.stdin.close();child.stdin=None
                    wait_seen=False
                    while time.time()<grant["body"]["exp"]:
                        with m.prev.connect(pt,True) as observer:
                            n=observer.execute("SELECT count(*) FROM pg_stat_activity WHERE wait_event_type='Lock' AND wait_event='advisory'").fetchone()[0]
                            if n:wait_seen=True;break
                        time.sleep(.02)
                    assert wait_seen
                    while time.time()<=grant["body"]["exp"]+.10:time.sleep(.02)
                    released=time.time();hold.commit()
                out,err=child.communicate(timeout=8);assert child.returncode==0,err;res=json.loads(out)
                rows=state(pt)["rows"];row=next(x for x in rows if x[0]==c["transaction"])
                results.append({"mode":mode,"request":{"contract":c,"grant":g,"receipt":r},"cancel_grant":grant,"wait_seen":wait_seen,"released_after_expiry":released>grant["body"]["exp"],"result":res,"row":row})
                print(mode,res,"active",row[9])
            output.write_text(json.dumps({"schema":"cancellation-expiry-regression-v1","roles":{"authority":pub(a),"merchant":pub(b)},"cases":results},sort_keys=True,separators=(",",":"))+"\n")
        finally:pg.terminate();pg.wait(timeout=15);lg.close()
def audit(path):
    t=json.loads(path.read_text());assert t["schema"]=="cancellation-expiry-regression-v1" and [c["mode"] for c in t["cases"]]==["before","after"]
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    for c in t["cases"]:
        q=c["request"];b=c["cancel_grant"]["body"];row=c["row"];verify_proof(q["contract"],q["grant"],q["receipt"],t["roles"])
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(t["roles"]["authority"])).verify(bytes.fromhex(c["cancel_grant"]["signature"]),__import__("rfc8785").dumps(b))
        assert b["contract_sha256"]==digest(q["contract"])==row[2] and b["receipt_sha256"]==sha(q["receipt"].encode())==row[4] and c["wait_seen"] and c["released_after_expiry"]
        if c["mode"]=="before":assert c["result"]=={"state":"cancelled","replayed":False} and row[9] is False
        else:assert c["result"]=={"state":"blocked","reason":"cancellation-expired-while-waiting"} and row[9] is True
    return {"before_expired_cancellation_effect":1,"after_expired_cancellation_effect":0}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("output",type=Path);p.add_argument("--audit",action="store_true");a=p.parse_args()
    if not a.audit:run(a.output)
    print(json.dumps(audit(a.output)))
