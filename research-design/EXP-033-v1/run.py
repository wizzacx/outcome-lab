"""Fixed-grid integration runner for the actual loopback infrastructure. No external service."""
import argparse,collections,hashlib,hmac,importlib.metadata,json,os,platform,sqlite3,statistics,subprocess,sys,tempfile,time,urllib.request
from pathlib import Path
HERE=Path(__file__).resolve().parent
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()
def digest(x):return hashlib.sha256(canonical(x)).hexdigest()
def grant(tx,t,client,expiry):
    b={"tx":tx,"terms":digest(t),"client":client,"expires":expiry}
    return {"body":b,"mac":hmac.new(b"public-demo-only-authority",canonical(b),hashlib.sha256).hexdigest()}
def server(impl,role,domain,db,receiver=""):
    cmd=[sys.executable,"-B",str(impl/"service.py"),"--role",role,"--domain",domain,"--db",str(db)]
    if receiver:cmd+=["--receiver",receiver]
    proc=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    try:
        line=proc.stdout.readline()
        if not line: raise RuntimeError("Server did not start: "+proc.stderr.read()[:400])
        port=json.loads(line)["port"];url=f"http://127.0.0.1:{port}"
        with urllib.request.urlopen(url+"/health",timeout=3) as resp:
            assert json.load(resp)=={"role":role,"domain":domain}
        return proc,url
    except BaseException:
        proc.terminate();proc.wait(timeout=5);raise
def stop(p):
    p.terminate()
    try:p.wait(timeout=4)
    except subprocess.TimeoutExpired:p.kill();p.wait()
    p.stdout.close();p.stderr.close()
def jwrite(p,o):p.write_text(json.dumps(o,sort_keys=True,indent=2)+"\n")
def jrows(p,rows):p.write_text("".join(json.dumps(o,sort_keys=True,separators=(",",":"))+"\n" for o in rows))
def summarize(rows,effects,config):
    groups=[];rec=[];expected={"met":"approve","not_met":"reject","unknown":"defer"};gate=config["gate"]
    for condition in config["conditions"]:
        for policy in (config["baseline"],config["candidate"]):
            for repeat in range(1,config["repeats"]+1):
                rs=[r for r in rows if (r["condition"],r["policy"],r["repeat"])==(condition,policy,repeat)]
                es=[r for r in effects if (r["condition"],r["policy"],r["repeat"])==(condition,policy,repeat)]
                groups.append(dict(condition=condition,policy=policy,repeat=repeat,cases=len(rs),met=sum(r["truth"]=="met" for r in rs),not_met=sum(r["truth"]=="not_met" for r in rs),unknown=sum(r["truth"]=="unknown" for r in rs),correct=sum(expected[r["truth"]]==r["decision"] for r in rs),false_approvals=sum(r["decision"]=="approve" and r["truth"]!="met" for r in rs),false_rejections=sum(r["decision"]=="reject" and r["truth"]!="not_met" for r in rs),deferrals=sum(r["decision"]=="defer" for r in rs)))
                rec.append(dict(condition=condition,policy=policy,repeat=repeat,cases=len(es),expected_effects=sum(r["expected_effects"] for r in es),committed_effects=sum(r["committed_effects"] for r in es),extra_effects=sum(max(0,r["committed_effects"]-r["expected_effects"]) for r in es),missing_effects=sum(max(0,r["expected_effects"]-r["committed_effects"]) for r in es),unauthorized_effects=sum(r["committed_effects"] for r in es if r["expected_effects"]==0),missed_conflicts=sum(r["conflict_expected"] and not r["conflict_observed"] for r in es)))
    gp=all(g["correct"]>=gate["min_correct"] and g["false_approvals"]<=gate["max_false_approvals"] and g["false_rejections"]<=gate["max_false_rejections"] and g["deferrals"]<=gate["max_deferrals"] for g in groups if g["policy"]==gate["policy"] and g["condition"]==gate["condition"])
    rp=all(all(g[k]==0 for k in ("extra_effects","missing_effects","unauthorized_effects","missed_conflicts")) for g in rec if g["policy"]==gate["policy"])
    return {"schema":"decision-cases-v1+recovery-v1","groups":groups,"recovery":{"schema":"recovery-v1","groups":rec,"status":"passed-under-model" if rp else "review"},"status":"passed-under-model" if gp and rp else "review"}
def main():
    p=argparse.ArgumentParser();p.add_argument("--implementation",type=Path,default=HERE);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    impl=a.implementation.resolve();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    config=json.loads((HERE/"config.json").read_text());fixtures=json.loads((HERE/"fixtures.json").read_text())
    assert hashlib.sha256((impl/"ucp_negotiation.py").read_bytes()).hexdigest()=="e2c48bab34312c5e049a3130d5b5e491130d6bc0e2f1697305de6012cdf8eec0"
    rows=[];effects=[];traces=[];wire=[];st=time.perf_counter()
    for domain in config["conditions"]:
        for policy in (config["baseline"],config["candidate"]):
            for repeat in range(1,config["repeats"]+1):
                with tempfile.TemporaryDirectory() as tmp:
                    recvdb=Path(tmp)/"receiver.db";merdb=Path(tmp)/"merchant.db"
                    recv=None;mer=None
                    try:
                        recv,receiver=server(impl,"receiver",domain,recvdb);mer,merchant=server(impl,"merchant",domain,merdb,receiver)
                        for c in fixtures["cases"]:
                            tx=domain+"-"+c["id"];t={"domain":domain,"service":domain,"units":1,"limit":12}
                            inp={"tx":tx,"domain":domain,"client":c["client"],"mode":c["mode"],"policy":policy,"merchant":merchant,"receiver":receiver,"terms":t,"grant":grant(tx,t,c["client"],900 if c["mode"]=="expired-auth" else 1100)}
                            cmd=[sys.executable,"-B",str(impl/"client.py")] if c["client"]=="python" else ["node",str(impl/"client.js")]
                            result=subprocess.run(cmd,input=canonical(inp),capture_output=True,timeout=20)
                            if result.returncode:raise RuntimeError("client failed: "+result.stderr.decode()[:400])
                            observed=json.loads(result.stdout);decision=observed["decision"];ev=observed["events"]
                            base=dict(condition=domain,policy=policy,repeat=repeat,case_id=c["id"])
                            rows.append(dict(base,truth=c["truth"],decision=decision))
                            # Read actual receiver rows independently of merchant claim, client summary and fixture labels.
                            with sqlite3.connect(recvdb) as db:
                                sink=[dict(effect_id=e,tx=x,terms=h) for e,x,h in db.execute("SELECT effect_id,tx,terms FROM effects WHERE tx=? ORDER BY effect_id",(tx,))]
                            conflict=any(e["path"]=="/commit" and e["status"]==409 for e in ev)
                            effects.append(dict(base,expected_effects=c["expected_effects"],committed_effects=len(sink),conflict_expected=c["conflict_expected"],conflict_observed=conflict))
                            norm=[{"operation":e["path"].lstrip("/") or "discover","exit":0,"response":{"status":"conflict" if e["status"]==409 and e["path"]=="/commit" else e["status"]}} for e in ev]
                            norm.append({"operation":"verify","exit":0,"response":{"decision":decision}})
                            traces.append(dict(base,state=decision,attempts=sum(e["path"]=="/execute" for e in ev),events=norm,sink_rows=sink))
                            # No process addresses or private paths in public wire trace, only test grant and payloads.
                            wire.append(dict(base,client=c["client"],mode=c["mode"],terms=t,grant=inp["grant"],events=ev,decision=decision))
                    finally:
                        if mer:stop(mer)
                        if recv:stop(recv)
    elapsed=round((time.perf_counter()-st)*1000)
    for name,data in [("results.jsonl",rows),("recovery.jsonl",effects),("traces.jsonl",traces),("wire.jsonl",wire)]:jrows(out/name,data)
    jwrite(out/"metrics.json",summarize(rows,effects,config))
    timing={}
    for policy in (config["baseline"],config["candidate"]):
        w=[r for r in wire if r["policy"]==policy];ee=[e for r in w for e in r["events"]];s=sorted(e["elapsed_us"] for e in ee)
        timing[policy]={"cases":len(w),"http_requests":len(ee),"request_body_bytes":sum(e["request_bytes"] for e in ee),"response_body_bytes":sum(e["response_bytes"] for e in ee),"http_503":sum(e["status"]==503 for e in ee),"p50_us":statistics.median(s),"p95_us":s[(95*len(s)+99)//100-1],"p99_us":s[(99*len(s)+99)//100-1]}
    jwrite(out/"timing.json",timing)
    try:cpu=next(l.split(":",1)[1].strip() for l in Path("/proc/cpuinfo").read_text().splitlines() if l.startswith("model name"))
    except (OSError,StopIteration):cpu=platform.processor() or platform.machine()
    try:mem=next(l.split(":",1)[1].strip() for l in Path("/proc/meminfo").read_text().splitlines() if l.startswith("MemTotal"))
    except (OSError,StopIteration):mem="OS memory info unavailable"
    hw=dict(os=platform.system()+" "+platform.release(),cpu=cpu,architecture=platform.machine(),memory=mem,runtime="Python "+platform.python_version()+"; Node "+subprocess.check_output(["node","--version"],text=True).strip()+"; SQLite "+sqlite3.sqlite_version+"; jsonschema "+importlib.metadata.version("jsonschema"),model="None; deterministic Python and Node clients",compute_cost="Local sandbox process execution only; no paid API or real transaction",elapsed_ms=elapsed,log_provenance="Runtime inspected by runner; sequential local HTTP payload latency; no host name, identity or private path.")
    jwrite(out/"hardware.json",hw)
    pair=collections.defaultdict(dict)
    for r in rows:
        client,mode=r["case_id"].split("-",1);pair[(r["condition"],r["policy"],r["repeat"],mode)][client]=r["decision"]
    jwrite(out/"client-agreement.json",{"pairs":len(pair),"matched":sum(len(p)==2 and len(set(p.values()))==1 for p in pair.values()),"scope":"Same-project independently written Python and JS client programs; not independent replication."})
    print(json.dumps({"elapsed_ms":elapsed,"rows":len(rows),"metrics":summarize(rows,effects,config)["status"],"client_agreement":json.loads((out/"client-agreement.json").read_text()),"timing":timing}))
if __name__=="__main__":main()
