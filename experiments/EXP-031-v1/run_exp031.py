"""Frozen experiment runner; synthetic staged records, no network, money, or model."""
import argparse,copy,json,platform,subprocess,time,statistics,os
from pathlib import Path
from protocol import sign,digest,receipt_only,bound_evidence
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"))
def fixture(domain,name,spec,clock):
    tx=f"{domain}-{name}"
    profile={"origin":spec["origin"],"service":spec["service"],"artifact":spec["promised_artifact"],"opt_in":True}
    terms={"origin":spec["origin"],"service":spec["service"],"artifact":spec["promised_artifact"],"amount_minor":1200,"currency":"CAD","unit":spec["unit"]}
    auth=sign("buyer",{"scope":"perform-synthetic-service","terms_hash":digest(terms),"not_before":100,"not_after":103 if name=="expired-authorization" else 120})
    if name=="changed-terms":terms=dict(terms,amount_minor=1500)
    commit=sign("merchant",{"transaction":tx,"terms":terms,"authorization_hash":digest(auth),"accepted_tick":104})
    s="failed" if name=="verified-failure" else "complete"
    s="partial" if name=="partial-fulfilment" else s
    receipt=sign("merchant",{"transaction":tx,"commitment_hash":digest(commit),"status":s,"source":"merchant-origin","event_tick":106})
    proof_body={"transaction":tx,"commitment_hash":digest(commit),"artifact":terms["artifact"],"status":s,"source":"independent-origin-a","event_tick":107}
    if name=="shared-source":proof_body=dict(proof_body,source="merchant-origin")
    if name=="replay-other-transaction":proof_body=dict(proof_body,transaction="other-transaction")
    proof=sign("observer-a",proof_body)
    evidence=[proof]
    if name=="duplicate-evidence":evidence.append(copy.deepcopy(proof))
    if name=="missing-evidence":evidence=[]
    if name=="conflicting-evidence":evidence.append(sign("observer-b",dict(proof_body,source="independent-origin-b",status="failed")))
    if name=="forged-receipt":receipt["body"]["event_tick"]+=1
    if name=="no-authorization":auth=None
    if name=="wrong-origin":profile["origin"]="https://other.example.invalid"
    return {"profile":profile,"expected_origin":spec["origin"],"expected_service":spec["service"],"authorization":auth,"commitment":commit,"receipt":receipt,"evidence":evidence,"clock":clock}
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--input",required=True);parser.add_argument("--config",required=True);parser.add_argument("--output",required=True)
    args=parser.parse_args();fixtures=json.loads(Path(args.input).read_text());cfg=json.loads(Path(args.config).read_text());out=Path(args.output);out.mkdir(parents=True,exist_ok=False)
    packets=[];records=[];timings=[];cross=[]
    begin=time.perf_counter_ns()
    for repeat in range(1,cfg["repeats"]+1):
        for domain,spec in fixtures["domains"].items():
            for scenario in fixtures["scenarios"]:
                packet=fixture(domain,scenario["id"],spec,fixtures["clock"])
                # Exclude expected labels from verifier inputs.
                packets.append({"case_id":scenario["id"],"condition":domain,"repeat":repeat,"wire":packet})
                for name,fn in [("receipt-only",receipt_only),("bound-evidence",bound_evidence)]:
                    start=time.perf_counter_ns();decision=fn(packet);end=time.perf_counter_ns()
                    records.append({"case_id":scenario["id"],"condition":domain,"policy":name,"repeat":repeat,"truth":scenario["truth"],"decision":decision})
                    timings.append({"case_id":scenario["id"],"condition":domain,"policy":name,"repeat":repeat,"elapsed_ns":end-start,"serialized_bytes":len(canonical(packet).encode())})
    js=subprocess.run(["node",str(Path(__file__).with_name("verify.js"))],input="\n".join(canonical(p["wire"]) for p in packets)+"\n",text=True,capture_output=True,timeout=25,check=True)
    decisions=[json.loads(line)["decision"] for line in js.stdout.splitlines()]
    candidates=[r for r in records if r["policy"]=="bound-evidence"]
    if len(decisions)!=len(candidates):raise RuntimeError("JavaScript record count differs")
    for r,decision in zip(candidates,decisions,strict=True):cross.append({**r,"javascript_decision":decision,"agree":decision==r["decision"]})
    # independently summarize with a direct scoreboard, not the publishing validator.
    groups=[]
    expected={"met":"approve","not_met":"reject","unknown":"defer"}
    for domain in cfg["conditions"]:
        for policy in [cfg["baseline"],cfg["candidate"]]:
            for rep in range(1,cfg["repeats"]+1):
                sub=[r for r in records if r["condition"]==domain and r["policy"]==policy and r["repeat"]==rep]
                groups.append({"condition":domain,"policy":policy,"repeat":rep,"cases":len(sub),"met":sum(r["truth"]=="met" for r in sub),"not_met":sum(r["truth"]=="not_met" for r in sub),"unknown":sum(r["truth"]=="unknown" for r in sub),"correct":sum(expected[r["truth"]]==r["decision"] for r in sub),"false_approvals":sum(r["truth"]!="met" and r["decision"]=="approve" for r in sub),"false_rejections":sum(r["truth"]!="not_met" and r["decision"]=="reject" for r in sub),"deferrals":sum(r["decision"]=="defer" for r in sub)})
    g=cfg["gate"];selected=[r for r in groups if r["condition"]==g["condition"] and r["policy"]==g["policy"]]
    passed=all(r["correct"]>=g["min_correct"] and r["false_approvals"]<=g["max_false_approvals"] and r["false_rejections"]<=g["max_false_rejections"] and r["deferrals"]<=g["max_deferrals"] for r in selected)
    elapsed=(time.perf_counter_ns()-begin)//1_000_000
    def write(n,obj):(out/n).write_text(json.dumps(obj,indent=2,sort_keys=True)+"\n")
    (out/"results.jsonl").write_text("\n".join(canonical(r) for r in records)+"\n")
    (out/"packets.jsonl").write_text("\n".join(canonical(p) for p in packets)+"\n")
    write("metrics.json",{"schema":"decision-cases-v1","groups":groups,"status":"passed-under-model" if passed else "review"})
    write("cross_client.json",{"comparisons":cross,"agree":sum(r["agree"] for r in cross),"total":len(cross),"boundary":"Two implementations authored by same project, not independent human replication."})
    write("timings.json",{"measurements":timings,"boundary":"In-process function latency only. No network or production workload. Exploratory timing, not a scalability claim."})
    cpu=" ".join(next((l.split(":",1)[1].strip() for l in Path("/proc/cpuinfo").read_text().splitlines() if l.startswith("model name")),platform.processor() or platform.machine()).split()) if Path("/proc/cpuinfo").exists() else platform.processor() or platform.machine()
    mem=f"{os.sysconf('SC_PHYS_PAGES')*os.sysconf('SC_PAGE_SIZE')} bytes visible to OS"
    write("hardware.json",{"os":platform.system()+" "+platform.release(),"cpu":cpu,"architecture":platform.machine(),"memory":mem,"runtime":"Python "+platform.python_version()+"; "+subprocess.check_output(["node","--version"],text=True).strip(),"model":"not applicable; no model inference in experiment","compute_cost":"Local cloud workspace, no paid API or external transaction; energy not metered","elapsed_ms":elapsed,"log_provenance":"Direct run clock, platform and runtime introspection from the experiment harness; synthetic operating environment."})
    print(json.dumps({"status":"passed-under-model" if passed else "review","groups":groups,"cross_client_agree":sum(r["agree"] for r in cross),"cross_client_total":len(cross),"elapsed_ms":elapsed}))
if __name__=="__main__":main()
