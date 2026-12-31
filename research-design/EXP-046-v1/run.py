"""Actual TUF HTTP distribution and governed reservation lifecycle."""
import argparse,hashlib,importlib.util,json,os,platform,subprocess,sys,tempfile,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sys.path.insert(0,str(ROOT/"infrastructure"))
from repository import Repo,server,direct
from governed_profile import verified_target,initialize,refresh_install,state
from reservation_resource import merchant_commit,packet
from canonical_contract import digest,canonical
from portable_lifecycle import token_sha
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PrivateFormat,NoEncryption
from sdk_agency import pub
PREV=HERE.parent/"EXP-044-v1";sys.path.insert(0,str(PREV));spec=importlib.util.spec_from_file_location("exp44",PREV/"run.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
MODES=("valid","rollback","tampered","single","expired","mixed","missing")
PAIR="buyer-python-v1|seller-node-v1";OLD=m.pin("profile","v1","v1");NEW=m.pin("profile","v1","v2");THIRD=m.pin("profile","v2","v1")
def policy(epoch,active,revoked=()):
    return {"schema":"reservation-policy-v1","epoch":epoch,"expires":int(time.time())+600,"active":active,"revoked":list(revoked),"allow_cancel":True}
def get(mode,url,cache,root):
    try:
        data=direct(url,cache,root) if mode=="direct" else verified_target(url,cache,root)
        return {"state":"delivered","target":data.decode(),"sha256":hashlib.sha256(data).hexdigest()}
    except Exception as e:return {"state":"hold","error":type(e).__name__}
def distribution(base):
    groups=[]
    for repeat in range(2):
        for scenario in MODES:
            root=base/f"repo-{repeat}-{scenario}";rep=Repo(root)
            v1=rep.make(1,policy(1,{PAIR:[OLD]}));v2=rep.make(2,policy(2,{"buyer-python-v1|seller-node-v2":[NEW]}))
            v3=rep.make(3,policy(3,{},[OLD,NEW]),scenario if scenario in ("tampered","single","expired","missing") else "valid")
            fault=v1 if scenario=="rollback" else v3
            if scenario=="mixed":fault={**v3,"metadata/targets.json":v2["metadata/targets.json"]}
            outcomes={}
            with server(root) as url:
                for arm in ("direct","bridge"):
                    cache=base/f"cache-{repeat}-{scenario}-{arm}"
                    rep.publish(v1);a=get(arm,url,cache,rep.bootstrap)
                    rep.publish(v2);b=get(arm,url,cache,None)
                    assert a["state"]==b["state"]=="delivered"
                    rep.publish(fault);c=get(arm,url,cache,None)
                    outcomes[arm]=[a,b,c]
            groups.append({"repeat":repeat,"scenario":scenario,"versions":[v1,v2,fault],"outcomes":outcomes})
    return groups
def lifecycle(base):
    pt,pg,lg=m.prev.start_pg(base);keys=[Ed25519PrivateKey.generate() for _ in range(3)]
    k=base/"resource.key";k.write_bytes(keys[2].private_bytes(Encoding.PEM,PrivateFormat.PKCS8,NoEncryption()));k.chmod(0o600)
    rep=Repo(base/"lifecycle-repo");cache=base/"receiver-tuf";records=[];versions={};requests={}
    initialize(pt)
    def add(name,value):records.append({"step":name,"observed":value,"state":state(pt)})
    def publish(url,name,version,p,mode="valid"):
        f=rep.make(version,p,mode);rep.publish(f);versions[name]=f
        add(name,refresh_install(pt,url,cache,rep.bootstrap if version==1 else None))
    def sign(tx,resource,a,b,p):
        c=m.contract("profile",a,b,tx,{"resource":str(resource),"start":"2030-01-01T10:00:00Z","end":"2030-01-01T11:00:00Z","minor":2000,"currency":"CAD","action":"reserve"})
        g=m.prev.token(c,keys[0]);r=merchant_commit(base/"merchant.db",c,g,pub(keys[0]),keys[1],p["active"])
        assert r["state"]=="committed";q={"contract":c,"grant":g,"receipt":r["receipt"]};requests[tx]=q
        return q
    def call(name,op,payload,crash=False):
        cmd=[sys.executable,"-B",str(HERE/"child.py"),"--pgport",str(pt),"--authority",pub(keys[0]),"--merchant",pub(keys[1]),"--keyfile",str(k),"--operation",op]+(["--crash-after-commit"] if crash else [])
        run=subprocess.run(cmd,input=json.dumps(payload),capture_output=True,text=True,timeout=10);v=json.loads(run.stdout) if run.stdout else None
        add(name,{"operation":op,"request":payload,"exit":run.returncode,"response":v})
    try:
        with server(rep.root) as url:
            p1=policy(1,{PAIR:[OLD]});publish(url,"install-v1",1,p1)
            old=sign("old-booked",500,"v1","v1",p1);pending=sign("old-pending",501,"v1","v1",p1)
            call("old-booked","execute",old)
            p2=policy(2,{"buyer-python-v1|seller-node-v2":[NEW]});publish(url,"rotate-v2",2,p2)
            call("old-pending-held","execute",pending);call("old-booked-replay","execute",old)
            new=sign("new-booked",600,"v1","v2",p2);new_pending=sign("new-pending",601,"v1","v2",p2)
            call("crash-after-write","execute",new,True);call("retry-crash","execute",new);call("readback-after-crash","observe",{"tx":"new-booked"})
            # TUF metadata version advances, but its authenticated target carries
            # an older application epoch. Policy layer must refuse.
            publish(url,"semantic-rollback",3,p1);call("failed-refresh-hold","execute",new_pending)
            p3=policy(3,{},[OLD,NEW]);publish(url,"revoke-v3",4,p3)
            call("revoked-pending-held","execute",new_pending);call("revoked-booked-replay","execute",new)
            call("cancel-missing","cancel",{})
            c=new["contract"];body={"action":"cancel","transaction":c["transaction"],"buyer":c["buyer"],"contract_sha256":digest(c),"receipt_sha256":token_sha(new["receipt"]),"exp":int(time.time())+300,"nonce":"cancellation-1"}
            call("cancel-forged","cancel",packet(body,keys[1]));grant=packet(body,keys[0])
            call("cancel-valid","cancel",grant);call("cancel-retry","cancel",grant);call("cancel-readback","observe",{"tx":"new-booked"})
            p4=policy(4,{"buyer-python-v2|seller-node-v1":[THIRD]},[OLD,NEW]);publish(url,"fresh-v4",5,p4)
            fresh=sign("fresh-booked",600,"v2","v1",p4);call("rebook-released-slot","execute",fresh);call("fresh-readback","observe",{"tx":"fresh-booked"})
            return {"versions":versions,"requests":requests,"steps":records,"roles":{"authority":pub(keys[0]),"merchant":pub(keys[1]),"resource":pub(keys[2])}}
    finally:pg.terminate();pg.wait(timeout=15);lg.close()
def main(output):
    os.environ.update({"NO_PROXY":"127.0.0.1,localhost","no_proxy":"127.0.0.1,localhost"})
    at=time.monotonic_ns()
    with tempfile.TemporaryDirectory() as d:
        base=Path(d);g=distribution(base);l=lifecycle(base)
    output.mkdir();(output/"trace.json").write_text(json.dumps({"schema":"governed-mapping-v1","distribution":g,"lifecycle":l,"runtime":{"python":platform.python_version(),"os":platform.platform(),"tuf":__import__("tuf").__version__,"elapsed_ms":(time.monotonic_ns()-at)//1000000}},sort_keys=True,separators=(",",":"))+"\n")
    print("Recorded",len(g),"TUF paired cases and",len(l["steps"]),"actual lifecycle steps")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);main(p.parse_args().output)
