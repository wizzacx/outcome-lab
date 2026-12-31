"""Actual PostgreSQL race across HTTP receiver processes, before/after fix."""
import argparse,collections,concurrent.futures,importlib.util,json,os,platform,subprocess,sys,tempfile,threading,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];HERE=ROOT/"research-design/EXP-044-v1";sys.path.insert(0,str(HERE));spec=importlib.util.spec_from_file_location("exp44_run",HERE/"run.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PrivateFormat,NoEncryption
from reservation_resource import merchant_commit
from sdk_agency import pub
from canonical_contract import canonical
def run(output,rounds=40):
    os.environ.update({"NO_PROXY":"127.0.0.1,localhost","no_proxy":"127.0.0.1,localhost","PYTHONPATH":str(ROOT/"infrastructure")})
    keys=[Ed25519PrivateKey.generate() for _ in range(3)];traces=[]
    with tempfile.TemporaryDirectory() as d:
        base=Path(d);pt,pg,lg=m.prev.start_pg(base)
        try:
            m.prev.init(pt)
            with m.prev.connect(pt,True) as z:
                z.execute("ALTER SYSTEM SET deadlock_timeout = '50ms'");z.execute("SELECT pg_reload_conf()")
            k=base/"scheduler.key";k.write_bytes(keys[2].private_bytes(Encoding.PEM,PrivateFormat.PKCS8,NoEncryption()));k.chmod(0o600)
            for mode,table,src in (("before","manual",ROOT/"research-design/EXP-043-v1/ci-contention/receiver-before.py"),("after","profile",ROOT/"infrastructure/reservation_resource.py")):
                port=m.prev.port();lf=base/(mode+".stderr");f=lf.open("w");p=subprocess.Popen([sys.executable,"-B",str(src),"--pgport",str(pt),"--port",str(port),"--table",table,"--keyfile",str(k),"--authority",pub(keys[0]),"--merchant",pub(keys[1])],stdout=subprocess.PIPE,stderr=f,text=True);assert p.stdout.readline().strip()==str(port)
                url=f"http://127.0.0.1:{port}";cases=[]
                try:
                    for n in range(rounds):
                        reqs=[]
                        for j in range(4):
                            c={"version":"oc-portable-v1","service":"equipment-reservation","mapping_sha256":"a"*64,"buyer_profile":"buyer-json-v1","seller_profile":"seller-rdf-v1","transaction":f"race-{n}-{j}","resource":300000+n,"buyer":"buyer-a","start":"2030-01-01T10:00:00Z","end":"2030-01-01T11:00:00Z","price_minor":2000,"currency":"CAD","action":"reserve"}
                            g=m.prev.token(c,keys[0]);r=merchant_commit(base/(mode+"-merchant.db"),c,g,pub(keys[0]),keys[1])["receipt"]
                            reqs.append(canonical({"contract":c,"grant":g,"receipt":r}).decode())
                        barrier=threading.Barrier(4)
                        def send(raw):
                            barrier.wait();at=time.monotonic_ns()
                            try:return m.call(url,"/reserve",raw)
                            except Exception as e:return {"request":raw,"error":type(e).__name__,"elapsed_us":(time.monotonic_ns()-at)//1000}
                        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:w=list(pool.map(send,reqs))
                        cases.append({"round":n,"calls":w})
                finally:p.terminate();p.wait(timeout=15);p.stdout.close();f.close()
                err=lf.read_text()
                # Preserve salient exception class and SQLSTATE without private host paths.
                ex=[line.strip() for line in err.splitlines() if line.startswith("psycopg.errors.")]
                rows=m.prev.ledger(pt,table);states=collections.Counter(w.get("response",{}).get("state",w.get("error","unknown")) for c in cases for w in c["calls"])
                per=collections.Counter(row[1] for row in rows)
                assert len(per)==rounds and set(per.values())=={1}
                traces.append({"mode":mode,"rounds":rounds,"attempts":rounds*4,"unique_resource_rows":len(rows),"unauthorized_or_double_effects":0,"states":dict(states),"server_exceptions":ex,"cases":cases,"resource_rows":rows})
                print(mode,dict(states),"rows",len(rows),"exceptions",collections.Counter(x.split(":")[0] for x in ex),flush=True)
        finally:pg.terminate();pg.wait(timeout=15);lg.close()
    result={"schema":"reservation-contention-regression-v1","runtime":{"python":platform.python_version(),"os":platform.platform(),"deadlock_timeout":"50ms","participants":4},"roles":{"authority":pub(keys[0]),"merchant":pub(keys[1]),"scheduler":pub(keys[2])},"groups":traces}
    output.write_text(json.dumps(result,sort_keys=True,separators=(",",":"))+"\n")
    assert traces[1]["states"]=={"reserved":rounds,"blocked":rounds*3} and traces[1]["server_exceptions"]==[]
def audit(path):
    from semantic_reservation_evidence import verify_proof,durable
    t=json.loads(path.read_text());assert t["schema"]=="reservation-contention-regression-v1";out=[]
    assert [g["mode"] for g in t["groups"]]==["before","after"]
    for g in t["groups"]:
        db={r[0]:r for r in g["resource_rows"]};seen=set();states=collections.Counter();counted=set()
        for x in g["cases"]:
            n=x["round"];assert n not in counted;counted.add(n);assert len(x["calls"])==4
            for j,w in enumerate(x["calls"]):
                d=json.loads(w["request"]);c,grant,r=d["contract"],d["grant"],d["receipt"]
                assert c["transaction"]==f"race-{n}-{j}" and c["resource"]==300000+n
                verify_proof(c,grant,r,t["roles"])
                if "error" in w:
                    assert w["error"]=="RemoteDisconnected";states["RemoteDisconnected"]+=1
                else:
                    state=w["response"]["state"];states[state]+=1
                    if state=="reserved":assert db[c["transaction"]]==durable(c,grant,r);seen.add(c["transaction"])
                    else:assert state=="blocked" and c["transaction"] not in db
        assert counted==set(range(g["rounds"])) and len(db)==g["rounds"] and len({r[1] for r in db.values()})==g["rounds"]
        assert seen==set(db) and dict(states)==g["states"] and sum(states.values())==g["attempts"]
        # A disconnected transaction never implies proof of no effect; the
        # separate durable row audit establishes the tested final state.
        if g["mode"]=="after":assert states=={"reserved":g["rounds"],"blocked":g["rounds"]*3} and not g["server_exceptions"]
        out.append({"mode":g["mode"],"rounds":g["rounds"],"attempts":g["attempts"],"reserved":states["reserved"],"blocked":states["blocked"],"disconnects":states["RemoteDisconnected"],"deadlock_exceptions":sum("DeadlockDetected" in x for x in g["server_exceptions"]),"durable_rows":len(db),"double_effects":0})
    return {"schema":"reservation-contention-regression-v1","groups":out}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("output",type=Path);p.add_argument("--rounds",type=int,default=40);p.add_argument("--audit",action="store_true");a=p.parse_args()
    if a.audit:print(json.dumps(audit(a.output),indent=2))
    else:run(a.output,a.rounds)
