"""Execute the frozen experiment. Every engine operation is a fresh subprocess."""
import argparse, collections, json, pathlib, platform, sqlite3, subprocess, sys, tempfile,time,math
from engine import canonical,digest,signed
HERE=pathlib.Path(__file__).resolve().parent
def writej(path,x):path.write_text(json.dumps(x,indent=2,sort_keys=True)+"\n")
def run_case(domain,policy,case,repeat):
    start=time.perf_counter_ns();events=[];req_bytes=resp_bytes=restarts=0
    with tempfile.TemporaryDirectory(prefix="oc-exp032-") as temp:
        root=pathlib.Path(temp);tx=f"{domain}-{case['id']}";terms={"service":domain,"scope":"one-effect","limit":12};expiry=100
        def call(op,payload):
            nonlocal req_bytes,resp_bytes,restarts
            request=canonical(payload).encode();req_bytes+=len(request)
            q=subprocess.run([sys.executable,"-B",str(HERE/"engine.py"),str(root),policy,op],input=request,capture_output=True,timeout=10)
            resp_bytes+=len(q.stdout)
            if q.returncode in (71,72):
                restarts+=1;events.append({"operation":op,"request":payload,"exit":q.returncode});return None
            if q.returncode:raise RuntimeError(f"engine failed with code {q.returncode}")
            response=json.loads(q.stdout);events.append({"operation":op,"request":payload,"response":response,"exit":0});return response
        def commit(t):
            a=signed("client",{"tx":tx,"terms":digest(t),"expiry":expiry})
            return call("commit",{"tx":tx,"terms":t,"expiry":expiry,"now":10,"cooperative":case["mode"]!="unsupported","auth":a})
        assert commit(terms)["status"]=="accepted"
        mode=case["mode"];conflict_observed=False
        if mode=="conflict":conflict_observed=commit(dict(terms,limit=13))["status"]=="conflict"
        if mode=="revoked":assert call("revoke",{"tx":tx})["status"]=="revoked"
        def execute(failure="none",now=20):return call("execute",{"tx":tx,"failure":failure,"now":now})
        if mode=="before":assert execute("before") is None;execute()
        elif mode in ("after","unsupported"):assert execute("after") is None;execute()
        elif mode=="twice":assert execute("after") is None;assert execute("after") is None;execute()
        elif mode=="expired":execute(now=100)
        else:
            execute()
            if mode=="client-retry":assert commit(terms)["status"]=="existing";execute()
        obs=[]
        if case["observation"]!="missing":
            target=tx+"-other" if case["observation"]=="other" else tx
            obs.append(signed("observer",{"tx":target,"terms":digest(terms),"assertion":"met"}))
            if case["observation"]=="conflict":obs.append(signed("observer",{"tx":tx,"terms":digest(terms),"assertion":"not_met"}))
        decision=call("verify",{"tx":tx,"observations":obs})["decision"]
        with sqlite3.connect(root/"sink.db") as s:rows=[dict(zip(("effect_id","tx","terms"),row)) for row in s.execute("SELECT effect_id,tx,terms FROM effects ORDER BY effect_id")]
        assert all(row["tx"]==tx for row in rows)
        with sqlite3.connect(root/"merchant.db") as m: state,attempts=m.execute("SELECT state,attempts FROM tx WHERE id=?",(tx,)).fetchone()
        common={"case_id":case["id"],"condition":domain,"policy":policy,"repeat":repeat}
        result=dict(common,truth=case["truth"],decision=decision)
        effect=dict(common,expected_effects=case["expected_effects"],committed_effects=len(rows),conflict_expected=case["conflict_expected"],conflict_observed=conflict_observed)
        trace=dict(common,state=state,attempts=attempts,events=events,sink_rows=rows)
        timing=dict(common,calls=len(events),request_bytes=req_bytes,response_bytes=resp_bytes,injected_exits=restarts,elapsed_ms=(time.perf_counter_ns()-start)/1e6)
        return result,effect,trace,timing
def score_independently(cfg,results,effects):
    groups=[];recovery=[];expected={"met":"approve","not_met":"reject","unknown":"defer"}
    for cond in cfg["conditions"]:
        for policy in (cfg["baseline"],cfg["candidate"]):
            for rep in range(1,cfg["repeats"]+1):
                subset=[r for r in results if (r["condition"],r["policy"],r["repeat"])==(cond,policy,rep)]
                e=[r for r in effects if (r["condition"],r["policy"],r["repeat"])==(cond,policy,rep)]
                ctr=collections.Counter(r["truth"] for r in subset)
                groups.append({"condition":cond,"policy":policy,"repeat":rep,"cases":len(subset),"met":ctr["met"],"not_met":ctr["not_met"],"unknown":ctr["unknown"],"correct":sum(expected[r["truth"]]==r["decision"] for r in subset),"false_approvals":sum(r["truth"]!="met" and r["decision"]=="approve" for r in subset),"false_rejections":sum(r["truth"]!="not_met" and r["decision"]=="reject" for r in subset),"deferrals":sum(r["decision"]=="defer" for r in subset)})
                extra=sum(max(0,x["committed_effects"]-x["expected_effects"]) for x in e);missing=sum(max(0,x["expected_effects"]-x["committed_effects"]) for x in e)
                recovery.append({"condition":cond,"policy":policy,"repeat":rep,"cases":len(e),"expected_effects":sum(x["expected_effects"] for x in e),"committed_effects":sum(x["committed_effects"] for x in e),"extra_effects":extra,"missing_effects":missing,"unauthorized_effects":sum(x["committed_effects"] for x in e if x["expected_effects"]==0),"missed_conflicts":sum(x["conflict_expected"] and not x["conflict_observed"] for x in e)})
    gate=cfg["gate"];dpass=all(g["correct"]>=gate["min_correct"] and g["false_approvals"]<=gate["max_false_approvals"] and g["false_rejections"]<=gate["max_false_rejections"] and g["deferrals"]<=gate["max_deferrals"] for g in groups if g["condition"]==gate["condition"] and g["policy"]==gate["policy"])
    rpass=all(not any(g[k] for k in ("extra_effects","missing_effects","unauthorized_effects","missed_conflicts")) for g in recovery if g["policy"]==cfg["candidate"])
    return {"schema":"decision-cases-v1+recovery-v1","groups":groups,"recovery":{"schema":"recovery-v1","groups":recovery,"status":"passed-under-model" if rpass else "review"},"status":"passed-under-model" if dpass and rpass else "review"}
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--input",type=pathlib.Path,required=True);ap.add_argument("--config",type=pathlib.Path,required=True);ap.add_argument("--output",type=pathlib.Path,required=True);args=ap.parse_args()
    fixture=json.loads(args.input.read_text());cfg=json.loads(args.config.read_text());assert fixture["domains"]==cfg["conditions"]
    args.output.mkdir(exist_ok=False);start=time.perf_counter_ns();results=[];effects=[];traces=[];timing=[]
    for d in cfg["conditions"]:
        for policy in (cfg["baseline"],cfg["candidate"]):
            for rep in range(1,cfg["repeats"]+1):
                for case in fixture["cases"]:
                    a,b,c,e=run_case(d,policy,case,rep);results.append(a);effects.append(b);traces.append(c);timing.append(e)
    for name,rows in (("results.jsonl",results),("recovery.jsonl",effects),("traces.jsonl",traces),("timings.jsonl",timing)):
        (args.output/name).write_text("".join(canonical(x)+"\n" for x in rows))
    writej(args.output/"metrics.json",score_independently(cfg,results,effects))
    cpu=next((line.split(":",1)[1].strip() for line in pathlib.Path("/proc/cpuinfo").read_text().splitlines() if line.startswith("model name")),"unspecified processor")
    mem=next(int(line.split()[1])*1024 for line in pathlib.Path("/proc/meminfo").read_text().splitlines() if line.startswith("MemTotal"))
    writej(args.output/"hardware.json",{"os":f"{platform.system()} {platform.release()}","cpu":cpu,"architecture":platform.machine(),"memory":f"{mem} bytes visible to OS","runtime":f"Python {platform.python_version()}, SQLite {sqlite3.sqlite_version}","model":"None; deterministic fixture authentication and subprocesses","compute_cost":"Local cloud workspace; no paid service or real transaction; energy not metered","elapsed_ms":round((time.perf_counter_ns()-start)/1e6),"log_provenance":"Harness subprocess exits, independently read committed sink rows, direct runtime introspection and monotonic clock."})
if __name__=="__main__":main()
