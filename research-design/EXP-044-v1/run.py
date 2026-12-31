"""Cross-runtime mapping, existing jq comparison, real durable reservation."""
import argparse, collections, hashlib, importlib.util, json, os, platform, socket, subprocess, sys, tempfile, time, urllib.request, urllib.error
from pathlib import Path
from fixture import CASES, PROBES, pair,raw
from standards.validate import map_record
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/"infrastructure"))
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PrivateFormat,NoEncryption
from reservation_resource import merchant_commit, observed_ok
from canonical_contract import digest,canonical
from sdk_agency import pub
import psycopg
spec=importlib.util.spec_from_file_location("exp43",HERE.parent/"EXP-043-v1"/"run.py")
prev=importlib.util.module_from_spec(spec);spec.loader.exec_module(prev)
ARMS=("direct","profile","jq"); PEERS=("python","node"); VERSIONS=("v1","v2")
LIFECYCLE=("no-merchant","over-budget","wrong-map-pin","retry-after-restart","missing-observation")
def sha(b):return hashlib.sha256(b).hexdigest()
def path(arm,peer,v):
    if arm=="jq":return HERE/"standards"/f"{peer}-{v}.jq"
    if peer=="python":return HERE/peer/(f"direct_{v}.py" if arm=="direct" else f"profile_{v}.json")
    return HERE/peer/(f"direct-{v}.mjs" if arm=="direct" else f"profile-{v}.json")
def pin(arm,a,b):
    return digest({"arm":arm,"buyer_profile":"buyer-python-"+a,"seller_profile":"seller-node-"+b,"artifacts":[sha(path(arm,"python",a).read_bytes()),sha(path(arm,"node",b).read_bytes())]})
def registry(arm):return {"buyer-python-"+a+"|seller-node-"+b:[pin(arm,a,b)] for a in VERSIONS for b in VERSIONS}
def friction():
    out=[]
    for arm in ARMS:
        for peer in PEERS:
            old,new=[path(arm,peer,v) for v in VERSIONS]
            import difflib
            lines=lambda f:f.read_text().splitlines()
            edits=list(difflib.ndiff(lines(old),lines(new)))
            out.append({"arm":arm,"peer":peer,"old_path":str(old.relative_to(HERE)),"new_path":str(new.relative_to(HERE)),
                        "old_bytes":old.stat().st_size,"new_bytes":new.stat().st_size,"old_nonblank_lines":sum(bool(x.strip()) for x in lines(old)),"new_nonblank_lines":sum(bool(x.strip()) for x in lines(new)),
                        "added_lines":sum(x.startswith("+ ") for x in edits),"removed_lines":sum(x.startswith("- ") for x in edits),
                        "old_sha256":sha(old.read_bytes()),"new_sha256":sha(new.read_bytes())})
    return out
def call(base,path,raw_data=None):
    q=urllib.request.Request(base+path,data=None if raw_data is None else raw_data.encode(),headers={"Content-Type":"application/json"});t=time.monotonic_ns()
    try:
        with urllib.request.urlopen(q,timeout=15) as r:code=r.status;obj=json.load(r)
    except urllib.error.HTTPError as e:code=e.code;obj=json.load(e)
    return {"request":raw_data,"path":path,"status":code,"response":obj,"elapsed_us":(time.monotonic_ns()-t)//1000}
def process(cmd,pt):
    p=subprocess.Popen(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    url=f"http://127.0.0.1:{pt}"
    for _ in range(200):
        if p.poll() is not None:raise RuntimeError(p.stderr.read().decode())
        try:call(url,"/health");return p,url
        except (OSError,ValueError):time.sleep(.03)
    p.terminate();p.wait();raise RuntimeError("startup timeout")
def stop(p):
    if p.poll() is None:p.terminate();p.wait(timeout=15)
    if p.stderr:p.stderr.close()
def peer_cmd(peer,pt,db):
    prefix=[sys.executable,"-B",str(HERE/peer/"service.py")] if peer=="python" else ["node",str(HERE/peer/"service.mjs")]
    return prefix+["--port",str(pt),"--db",str(db)]
def scheduler(base,pt,arm,keys,approved):
    f=base/(arm+"-approved.json");f.write_text(json.dumps(approved))
    port=prev.port();q=subprocess.Popen([sys.executable,"-B",str(ROOT/"infrastructure"/"reservation_resource.py"),"--pgport",str(pt),"--port",str(port),"--table",arm,"--keyfile",str(base/"scheduler.key"),"--authority",pub(keys[0]),"--merchant",pub(keys[1]),"--agreements-file",str(f)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    line=q.stdout.readline().strip()
    if line!=str(port):raise RuntimeError(q.stderr.read())
    return q,f"http://127.0.0.1:{port}"
def contract(arm,a,b,tx,terms):
    return {"version":"oc-portable-v1","service":"equipment-reservation","mapping_sha256":pin(arm,a,b),"buyer_profile":"buyer-python-"+a,"seller_profile":"seller-node-"+b,"transaction":tx,"resource":int(terms["resource"]),"buyer":"buyer-a","start":terms["start"],"end":terms["end"],"price_minor":terms["minor"],"currency":terms["currency"],"action":terms["action"]}
def effect(c,kind,base,arm,url,keys,approved):
    authority,merchant,sched=keys;g=prev.token(c,authority,kind=="over-budget");mdb=base/(arm+"-merchant.db");receipt="";commit=None
    if kind!="no-merchant":
        commit=merchant_commit(mdb,c,g,pub(authority),merchant,approved)
        receipt=commit.get("receipt","")
        if kind=="wrong-map-pin":
            # Even a correctly signed grant/merchant assertion must fail the pin.
            from portable_lifecycle import merchant_token
            receipt=merchant_token(c,g,merchant)
    r={"contract":c,"grant":g,"receipt":receipt};w=call(url,"/reserve",canonical(r).decode())
    proof=call(url,"/booking/"+c["transaction"]) if w["response"]["state"]=="reserved" and kind!="missing-observation" else None
    verdict=observed_ok(c,receipt,proof["response"] if proof else None,pub(sched)) if w["response"]["state"]=="reserved" else {"enforcement":"block","booking":"not-established","pickup":"not-established"}
    return {"kind":kind,"contract":c,"grant":g,"receipt":receipt,"commitment":commit,"write":w,"proof":proof,"assessment":verdict}
def run(output):
    os.environ.update({"NO_PROXY":"127.0.0.1,localhost","no_proxy":"127.0.0.1,localhost"})
    start=time.monotonic_ns();keys=[Ed25519PrivateKey.generate() for _ in range(3)];groups=[]
    with tempfile.TemporaryDirectory() as d:
        base=Path(d);pt,pg,lg=prev.start_pg(base)
        try:
            with prev.connect(pt,True) as z:
                pgver=z.execute("SELECT version()").fetchone()[0]
                for arm in ARMS:
                    z.execute(f"""CREATE TABLE {arm}(tx text PRIMARY KEY,resource bigint NOT NULL CHECK(resource>=0 AND resource<9223372036854775807),resource_span int8range GENERATED ALWAYS AS(int8range(resource,resource+1,'[)')) STORED,slot tstzrange NOT NULL CHECK(NOT isempty(slot) AND NOT lower_inf(slot) AND NOT upper_inf(slot)),contract text NOT NULL,grant_hash text NOT NULL,receipt_hash text NOT NULL,start_iso text NOT NULL,end_iso text NOT NULL,active boolean NOT NULL DEFAULT true,EXCLUDE USING GIST(resource_span WITH &&,slot WITH &&) WHERE(active))""")
            kf=base/"scheduler.key";kf.write_bytes(keys[2].private_bytes(Encoding.PEM,PrivateFormat.PKCS8,NoEncryption()));kf.chmod(0o600)
            for arm in ARMS:
                ports={x:prev.port() for x in PEERS};cmds={x:peer_cmd(x,ports[x],base/(arm+"-"+x+".db")) for x in PEERS}
                procs={};urls={};approved=registry(arm);sp,url=scheduler(base,pt,arm,keys,approved);rows=[];extra=[]
                try:
                    if arm!="jq":
                        for peer in PEERS:procs[peer],urls[peer]=process(cmds[peer],ports[peer])
                    for ai,a in enumerate(VERSIONS):
                        for bi,b in enumerate(VERSIONS):
                            for i,case in enumerate(CASES):
                                idx=(ai*2+bi)*len(CASES)+i;local=pair(a,b,case,idx);wire=[]
                                for peer,r in zip(PEERS,local):
                                    body=raw(r,arm,case,peer)
                                    if arm=="jq":
                                        at=time.monotonic_ns();ans=map_record(peer,body);wire.append({"request":body,"path":"jq","status":200,"response":ans,"elapsed_us":(time.monotonic_ns()-at)//1000})
                                    else:wire.append(call(urls[peer],"/map",body))
                                answers=[w["response"] for w in wire];agreed=all(x["status"]=="mapped" for x in answers) and answers[0]["terms"]==answers[1]["terms"]
                                data={"a":a,"b":b,"case":case,"wire":wire,"agreed":agreed,"effect":None}
                                if agreed and case not in PROBES:
                                    c=contract(arm,a,b,f"pair-{idx}",answers[0]["terms"]);data["effect"]=effect(c,"ordinary",base,arm,url,keys,approved)
                                rows.append(data)
                    # Separate predeclared lifecycle faults on a known agreed pair; no forged profile can change a booked effect.
                    for i,kind in enumerate(LIFECYCLE):
                        a=b="v2";local=pair(a,b,"equal",1000+i);w=[]
                        for peer,r in zip(PEERS,local):
                            body=raw(r,arm,"equal",peer)
                            if arm=="jq":
                                at=time.monotonic_ns();ans=map_record(peer,body);w.append({"request":body,"path":"jq","status":200,"response":ans,"elapsed_us":(time.monotonic_ns()-at)//1000})
                            else:w.append(call(urls[peer],"/map",body))
                        assert w[0]["response"]==w[1]["response"] and w[0]["response"]["status"]=="mapped"
                        c=contract(arm,a,b,f"fault-{i}",w[0]["response"]["terms"])
                        if kind=="wrong-map-pin":c["mapping_sha256"]="0"*64
                        e=effect(c,kind,base,arm,url,keys,approved)
                        if kind=="retry-after-restart":
                            stop(sp);sp,url=scheduler(base,pt,arm,keys,approved)
                            e["retry"]=call(url,"/reserve",e["write"]["request"])
                        extra.append({"kind":kind,"wire":w,"effect":e})
                    events={}
                    if arm!="jq":
                        for peer in PEERS:
                            before=call(urls[peer],"/events")["response"];health=call(urls[peer],"/health")["response"];stop(procs[peer]);procs[peer],urls[peer]=process(cmds[peer],ports[peer])
                            after=call(urls[peer],"/events")["response"];events[peer]={"before":before,"after":after,"health_before":health,"health_after":call(urls[peer],"/health")["response"]}
                    groups.append({"arm":arm,"registry":approved,"rows":rows,"faults":extra,"resource_rows":prev.ledger(pt,arm),"peer_events":events})
                finally:
                    for p in procs.values():stop(p)
                    stop(sp)
                    if sp.stdout:sp.stdout.close()
        finally:pg.terminate();pg.wait(timeout=15);lg.close()
    result={"schema":"independent-mappings-v1","groups":groups,"friction":friction(),"roles":{"authority":pub(keys[0]),"merchant":pub(keys[1]),"scheduler":pub(keys[2])},
            "runtime":{"os":platform.platform(),"python":platform.python_version(),"node":subprocess.check_output(["node","--version"],text=True).strip(),"jq":subprocess.check_output(["jq","--version"],text=True).strip(),"postgres":pgver,"elapsed_ms":(time.monotonic_ns()-start)//1000000}}
    output.mkdir(parents=True,exist_ok=False);(output/"trace.json").write_text(json.dumps(result,sort_keys=True,separators=(",",":"))+"\n")
    print("Recorded",sum(len(g["rows"]) for g in groups),"matched pair attempts and",sum(len(g["faults"]) for g in groups),"lifecycle fault cases")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);run(p.parse_args().output)
