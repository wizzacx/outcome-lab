#!/usr/bin/env python3
"""Deterministic technical publisher. Does not execute experiment artifacts."""
from __future__ import annotations
import argparse, collections, datetime, hashlib, hmac, html, json, re, shutil, statistics, sys, zipfile
from pathlib import Path
from urllib.parse import urlparse

ROOT=Path(__file__).resolve().parents[1]
VERSION_RE=re.compile(r"EXP-(\d{3,})-v([1-9]\d*)$")
SLUG=re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}$")
HASH=re.compile(r"[0-9a-f]{64}$")
COMMIT=re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})$")
SECRETS=re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-(?:proj-)?[A-Za-z0-9_-]{20,}|(?:/Users/|/home/)[\w.-]+/|\b[A-Za-z0-9._%+-]+@(?:gmail|outlook|hotmail|icloud|yahoo)\.com\b|(?:password|api[_-]?key|secret[_-]?key)\s*[:=]\s*[\"'][^\s\"']{8,}",re.I)
HYPE=re.compile(r"\b(?:revolutionary|groundbreaking|unprecedented|world.first|guaranteed safe|proven safe|peer.reviewed|ACM.badge|production.ready|industry.first)\b",re.I)
REQUIRED={"record.json","config.json","hardware.json","results.jsonl","metrics.json"}
class Invalid(ValueError): pass
def require(ok,msg):
    if not ok: raise Invalid(msg)
def no_dupes(pairs):
    out={}
    for k,v in pairs:
        require(k not in out,"duplicate JSON object key");out[k]=v
    return out
def bad_constant(_): raise Invalid("NaN/infinity are not JSON evidence")
def parse(s): return json.loads(s,object_pairs_hook=no_dupes,parse_constant=bad_constant)
def readj(p): return parse(p.read_text(encoding="utf-8"))
def jtext(obj): return json.dumps(obj,ensure_ascii=False,indent=2,sort_keys=True,allow_nan=False)+"\n"
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def check_fields(x,fields,label):
    require(type(x) is dict and set(x)==set(fields),f"{label}: must contain exactly {', '.join(fields)}")
def text(v,label,*,narrative=False):
    require(type(v) is str and 0<len(v.strip())<=4000 and "\x00" not in v,f"{label}: missing or invalid text")
    if narrative:
        require(not re.search(r"\d",v),f"{label}: put numeric detail in config or computed results, not narrative")
        require(not HYPE.search(v),f"{label}: unsupported promotional claims")
        require(not re.search(r"[<>\[\]{}|\x60\n]",v),f"{label}: plain narrative only")
    return v.strip()
def count(v,label):
    require(type(v) is int and 0<=v<=10**9,f"{label}: nonnegative integer required");return v
def slug(v,label):
    require(type(v) is str and SLUG.fullmatch(v),f"{label}: invalid identifier");return v
def check_public(p):
    require(not p.is_symlink() and p.is_file() and p.stat().st_size<=15_000_000,"unsafe file or exceeds artifact size limit")
    try: content=p.read_text(encoding="utf-8")
    except UnicodeDecodeError: raise Invalid("only inspectable text artifacts are accepted")
    require(not SECRETS.search(content),"possible secret or private path in artifact (value omitted)")
def scan_bundle(folder):
    require(folder.is_dir() and not folder.is_symlink(),"invalid experiment folder")
    m=VERSION_RE.fullmatch(folder.name);require(m and int(m[1])>=31,"new experiment folder must be EXP-031-v1 or later")
    manifest=readj(folder/"manifest.json")
    require(type(manifest) is dict and manifest,"manifest must be a SHA-256 map")
    names={p.name for p in folder.iterdir() if p.name!="manifest.json"}
    require(set(manifest)==names and REQUIRED<=names,"manifest must list every file and all required artifacts")
    require(len(names)<=30,"too many files; use a reviewed schema")
    for name,digest in manifest.items():
        slug(name,"artifact filename")
        require(name.endswith((".json",".jsonl",".txt",".md",".py",".csv",".yaml",".yml",".js",".ts",".cjs",".log")), "artifact must be inspectable text")
        p=folder/name;check_public(p)
        require(type(digest) is str and HASH.fullmatch(digest) and sha(p)==digest,f"{name}: hash mismatch")
    check_public(folder/"manifest.json")
    return m,manifest
def validate_config(cfg):
    check_fields(cfg,["baseline","candidate","conditions","deterministic","repeats","seeds","inputs","generator","model_settings","uncertainty_method","gate"],"config")
    b=slug(cfg["baseline"],"baseline");c=slug(cfg["candidate"],"candidate");require(b!=c,"baseline and candidate must differ")
    cond=cfg["conditions"];require(type(cond) is list and 1<=len(cond)<=100,"conditions required")
    for x in cond:slug(x,"condition")
    require(len(set(cond))==len(cond),"duplicate condition")
    require(type(cfg["deterministic"]) is bool,"deterministic must be boolean")
    n=count(cfg["repeats"],"repeats");require(1<=n<=100,"repeats out of range")
    if not cfg["deterministic"]:require(n>=3,"stochastic reports require at least three matched repeats")
    seeds=cfg["seeds"];require(type(seeds) is list and len(seeds)==n and all(type(s) is int for s in seeds),"one actual integer seed per repeat required")
    if not cfg["deterministic"]:require(len(set(seeds))==n,"stochastic runs require distinct seeds")
    for f in ("inputs","generator","model_settings","uncertainty_method"):text(cfg[f],f)
    g=cfg["gate"];check_fields(g,["condition","policy","min_correct","max_false_approvals","max_false_rejections","max_deferrals"],"gate")
    require(g["condition"] in cond and g["policy"]==c,"gate must identify one candidate condition")
    for f in ("min_correct","max_false_approvals","max_false_rejections","max_deferrals"):count(g[f],f)
    return n,b,c,cond,g
def calculate(cfg,raw):
    n,b,c,cond,g=validate_config(cfg)
    groups=collections.defaultdict(dict)
    for i,line in enumerate(raw.splitlines(),1):
        if not line.strip():continue
        row=parse(line);check_fields(row,["case_id","condition","policy","repeat","truth","decision"],f"row {i}")
        k=slug(row["case_id"],"case ID");require(row["condition"] in cond and row["policy"] in (b,c),"unexpected group")
        require(type(row["repeat"]) is int and 1<=row["repeat"]<=n,"unexpected repeat")
        require(row["truth"] in ("met","not_met","unknown") and row["decision"] in ("approve","reject","defer"),"unknown truth or decision")
        group=(row["condition"],row["policy"],row["repeat"]);require(k not in groups[group],"duplicate case in group")
        groups[group][k]=(row["truth"],row["decision"])
    require(len(groups)==len(cond)*2*n,"missing baseline/candidate, condition or repeat")
    out=[];expected={"met":"approve","not_met":"reject","unknown":"defer"}
    for condition in cond:
        original=groups[(condition,b,1)];truth={k:v[0] for k,v in original.items()};require(bool(truth),"empty group")
        for policy in (b,c):
            for rep in range(1,n+1):
                r=groups[(condition,policy,rep)]
                require({k:v[0] for k,v in r.items()}==truth,"case population or truth mismatch")
                if cfg["deterministic"]:require(r==groups[(condition,policy,1)],"deterministic repeated observations disagree")
                vs=list(r.values())
                o={"condition":condition,"policy":policy,"repeat":rep,"cases":len(vs),
                   "met":sum(t=="met" for t,d in vs),"not_met":sum(t=="not_met" for t,d in vs),"unknown":sum(t=="unknown" for t,d in vs),
                   "correct":sum(expected[t]==d for t,d in vs),"false_approvals":sum(t!="met" and d=="approve" for t,d in vs),
                   "false_rejections":sum(t!="not_met" and d=="reject" for t,d in vs),"deferrals":sum(d=="defer" for t,d in vs)}
                out.append(o)
    gate_rows=[r for r in out if r["condition"]==g["condition"] and r["policy"]==g["policy"]]
    require(g["min_correct"]<=gate_rows[0]["cases"],"min_correct exceeds population")
    passed=all(r["correct"]>=g["min_correct"] and r["false_approvals"]<=g["max_false_approvals"] and r["false_rejections"]<=g["max_false_rejections"] and r["deferrals"]<=g["max_deferrals"] for r in gate_rows)
    return {"schema":"decision-cases-v1","groups":out,"status":"passed-under-model" if passed else "review"}
def calculate_recovery(folder,cfg,decisions,base):
    """Optional typed recovery-v1 extension; reconcile every count to a submitted sink trace."""
    files=("recovery-plan.json","recovery.jsonl","traces.jsonl")
    present=[(folder/n).is_file() for n in files]
    if not any(present):return base
    require(all(present),"recovery extension artifacts incomplete")
    plan=readj(folder/files[0]);check_fields(plan,["schema","conditions","max_extra_effects","max_missing_effects","max_unauthorized_effects","max_missed_conflicts"],"recovery plan")
    require(plan["schema"]=="recovery-v1" and plan["conditions"]==cfg["conditions"],"recovery schema or conditions mismatch")
    for key in ("max_extra_effects","max_missing_effects","max_unauthorized_effects","max_missed_conflicts"):count(plan[key],key)
    def keyed(raw):
        rows={}
        for line in raw.splitlines():
            if not line.strip():continue
            r=parse(line);k=tuple(r[x] for x in ("condition","policy","repeat","case_id"));require(k not in rows,"duplicate recovery row");rows[k]=r
        return rows
    observed=keyed(decisions);effect=keyed((folder/files[1]).read_text());trace=keyed((folder/files[2]).read_text())
    require(set(observed)==set(effect)==set(trace),"recovery rows must match every decision and trace")
    fixture=readj(folder/"fixtures.json");require(fixture["domains"]==cfg["conditions"],"recovery fixture conditions mismatch")
    gold={r["id"]:r for r in fixture["cases"]};require(len(gold)==len(fixture["cases"]),"duplicate recovery fixtures")
    groups=[]
    for g in base["groups"]:
        subset=[k for k in observed if k[:3]==(g["condition"],g["policy"],g["repeat"])]
        require({k[3] for k in subset}==set(gold),"recovery fixture population mismatch")
        xs=[]
        for k in subset:
            r=effect[k];t=trace[k];f=gold[k[3]]
            check_fields(r,["condition","policy","repeat","case_id","expected_effects","committed_effects","conflict_expected","conflict_observed"],"recovery row")
            check_fields(t,["condition","policy","repeat","case_id","state","attempts","events","sink_rows"],"recovery trace")
            for field in ("expected_effects","committed_effects"):count(r[field],field)
            require(type(r["conflict_expected"]) is bool and type(r["conflict_observed"]) is bool,"conflict flags must be boolean")
            require((r["expected_effects"],r["conflict_expected"],observed[k]["truth"])==(f["expected_effects"],f["conflict_expected"],f["truth"]),"recovery labels disagree with frozen fixture")
            require(type(t["sink_rows"]) is list and len(t["sink_rows"])==r["committed_effects"],"committed effects disagree with sink trace")
            keys=set()
            for row in t["sink_rows"]:
                check_fields(row,["effect_id","tx","terms"],"sink row")
                require(row["tx"]==k[0]+"-"+k[3] and type(row["effect_id"]) is str and HASH.fullmatch(row["effect_id"]) and type(row["terms"]) is str and HASH.fullmatch(row["terms"]) and row["effect_id"] not in keys,"invalid or duplicate sink row")
                keys.add(row["effect_id"])
            require(type(t["events"]) is list and bool(t["events"]),"recovery event history absent")
            last=t["events"][-1]
            require(last["operation"]=="verify" and last["exit"]==0 and last["response"]["decision"]==observed[k]["decision"],"decision disagrees with trace")
            conflict=any(e["operation"]=="commit" and e.get("response",{}).get("status")=="conflict" for e in t["events"])
            require(conflict==r["conflict_observed"],"conflict observation disagrees with trace")
            if cfg["deterministic"] and k[2]!=1:
                prior=effect[(k[0],k[1],1,k[3])]
                require(all(r[x]==prior[x] for x in ("expected_effects","committed_effects","conflict_expected","conflict_observed")),"deterministic recovery observations disagree")
            xs.append(r)
        groups.append({"condition":g["condition"],"policy":g["policy"],"repeat":g["repeat"],"cases":len(xs),"expected_effects":sum(x["expected_effects"] for x in xs),"committed_effects":sum(x["committed_effects"] for x in xs),"extra_effects":sum(max(0,x["committed_effects"]-x["expected_effects"]) for x in xs),"missing_effects":sum(max(0,x["expected_effects"]-x["committed_effects"]) for x in xs),"unauthorized_effects":sum(x["committed_effects"] for x in xs if x["expected_effects"]==0),"missed_conflicts":sum(x["conflict_expected"] and not x["conflict_observed"] for x in xs)})
    fields=("extra_effects","missing_effects","unauthorized_effects","missed_conflicts")
    passed=all(all(g[k]<=plan["max_"+k] for k in fields) for g in groups if g["policy"]==cfg["candidate"])
    return dict(base,schema="decision-cases-v1+recovery-v1",recovery={"schema":"recovery-v1","groups":groups,"status":"passed-under-model" if passed else "review"},status="passed-under-model" if passed and base["status"]=="passed-under-model" else "review")
def verify_transport(folder,cfg):
    """Validate actual transport traces, the two-client agreement and response-derived dispositions."""
    if not (folder/"wire.jsonl").exists() and not (folder/"client-agreement.json").exists():
        require(not folder.name.startswith("EXP-033-"),"required transport evidence absent")
        return
    for file in ("wire.jsonl","client-agreement.json","timing.json","traces.jsonl","fixtures.json","ucp_negotiation.py"):
        require((folder/file).is_file(),f"transport evidence missing {file}")
    require(sha(folder/"ucp_negotiation.py")=="e2c48bab34312c5e049a3130d5b5e491130d6bc0e2f1697305de6012cdf8eec0","unexpected upstream implementation")
    fixture=readj(folder/"fixtures.json");gold={c["id"]:c for c in fixture["cases"]}
    def key(r):return tuple(r[k] for k in ("condition","policy","repeat","case_id"))
    def read(name):
        rows={}
        for line in (folder/name).read_text().splitlines():
            if not line.strip():continue
            row=parse(line);k=key(row);require(k not in rows,"duplicate transport row");rows[k]=row
        return rows
    raw=read("wire.jsonl");observed=read("results.jsonl");traces=read("traces.jsonl")
    require(raw.keys()==observed.keys()==traces.keys(),"wire and decision populations differ")
    def canonical(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()
    def proof(packet,role,tx,digest,domain):
        try:
            b=packet["body"];expected=hmac.new(("public-demo-only-"+role).encode(),canonical(b),hashlib.sha256).hexdigest()
            if not hmac.compare_digest(packet["mac"],expected):return None
            if b["_type"]!="https://in-toto.io/Statement/v1" or b["predicateType"]!="https://example.invalid/outcome/fulfillment/v1" or b["subject"]!=[{"name":"commitment","digest":{"sha256":digest}}]:return None
            p=b["predicate"]
            return p["status"] if p["domain"]==domain and p["tx"]==tx and p["status"] in ("met","not_met") else None
        except (TypeError,KeyError):return None
    pairs=collections.defaultdict(dict)
    for k,r in raw.items():
        c=gold[k[3]]
        require(r["client"]==c["client"] and r["mode"]==c["mode"],"wire client or mode differs from frozen fixture")
        ev=r["events"];paths=[e["path"] for e in ev]
        require(paths[:3]==["/","/profile","/negotiate"],"discovery or negotiation trace absent")
        require(ev[0]["status"]==ev[1]["status"]==200 and 'href="/profile"' in ev[0]["body"] and ev[1]["body"]["service"]==k[0],"discovery response mismatch")
        norm=[{"operation":e["path"].lstrip("/") or "discover","exit":0,"response":{"status":"conflict" if e["status"]==409 and e["path"]=="/commit" else e["status"]}} for e in ev]
        norm.append({"operation":"verify","exit":0,"response":{"decision":r["decision"]}})
        require(norm==traces[k]["events"],"normalized trace differs from actual HTTP records")
        for e in ev:
            for f in ("request_bytes","response_bytes","elapsed_us"):count(e[f],f)
            raw_body=e["body"].encode() if e["path"]=="/" else canonical(e["body"])
            require(len(raw_body)==e["response_bytes"],"wire response size inconsistent")
        neg=ev[2]
        if neg["status"]!=200 or "example.outcome.service" not in neg["body"].get("capabilities",{}):
            require(len(ev)==3,"rejected negotiation continued");decision="reject"
        else:
            require(paths[3:4]==["/commit"],"commit request missing")
            if ev[3]["status"]!=200:
                require(len(ev)==4,"rejected commit continued");decision="reject"
            else:
                require(paths[4:] in (["/execute","/observe"],["/execute","/execute","/observe"]),"execution or observation trace invalid")
                if len(ev)==7:require(ev[4]["status"]==503,"retry not a lost response")
                tx=k[0]+"-"+k[3];fp=hashlib.sha256(canonical(r["terms"])).hexdigest()
                require(ev[3]["body"]["tx"]==tx and ev[3]["body"]["terms"]==fp,"commitment digest mismatch")
                merchant=proof(ev[-2]["body"],"merchant",tx,fp,k[0]) if ev[-2]["status"]==200 else None
                observer=proof(ev[-1]["body"],"observer",tx,fp,k[0]) if ev[-1]["status"]==200 else None
                if merchant is None or (k[1]==cfg["candidate"] and observer!=merchant):decision="defer"
                else:decision="approve" if merchant=="met" else "reject"
        require(decision==r["decision"]==observed[k]["decision"],"wire-derived disposition differs")
        peers=pairs[(k[0],k[1],k[2],r["mode"])]
        require(r["client"] not in peers,"duplicate client pair member")
        peers[r["client"]]=decision
    a=readj(folder/"client-agreement.json");require(a["pairs"]==len(pairs) and a["matched"]==sum(len(p)==2 and len(set(p.values()))==1 for p in pairs.values()),"client agreement differs")
    timing=readj(folder/"timing.json")
    for policy in (cfg["baseline"],cfg["candidate"]):
        w=[r for r in raw.values() if r["policy"]==policy];ee=[e for r in w for e in r["events"]];ss=sorted(e["elapsed_us"] for e in ee)
        m={"cases":len(w),"http_requests":len(ee),"request_body_bytes":sum(e["request_bytes"] for e in ee),"response_body_bytes":sum(e["response_bytes"] for e in ee),"http_503":sum(e["status"]==503 for e in ee),"p50_us":statistics.median(ss),"p95_us":ss[(95*len(ss)+99)//100-1],"p99_us":ss[(99*len(ss)+99)//100-1]}
        require(m==timing[policy],"transport timing summary differs from raw observations")
def verify_agency(folder,cfg,base):
    """Recompute the agency comparison from captured RPC results and model decisions."""
    p=folder/"agency-trace.json"
    if not p.exists():
        require(not folder.name.startswith("EXP-034-"),"required agency evidence absent")
        return base
    raw=readj(p); fixture=readj(folder/"fixtures.json")
    require(raw["schema"]=="agency-blind-v1" and raw["model"]==fixture["model"],
            "agency schema/model mismatch")
    require(HASH.fullmatch(raw["model_digest"]),"model digest absent")
    require(cfg["conditions"]==["data-normalization"] and cfg["seeds"]==fixture["seeds"],
            "agency configuration mismatch")
    gold={x["scenario"]:x for x in fixture["scenarios"]}
    require(len(raw["cases"])==len(gold)*cfg["repeats"],"agency case coverage incomplete")
    expected_rows=[];seen=set();summary=[]
    def dh(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()).hexdigest()
    for case in raw["cases"]:
        rep=case["repeat"];scenario=case["scenario"];key=(rep,scenario)
        require(key not in seen and scenario in gold and 0<=rep<cfg["repeats"],"invalid agency population")
        seen.add(key);g=gold[scenario]
        require(case["seed"]==cfg["seeds"][rep] and case["truth"]==g["truth"] and case["budget"]==g["budget"] and case["input"]==fixture["input"] and case["expected"]==fixture["expected"],"agency frozen case mismatch")
        require(len(case["calls"])==2,"two role decisions required")
        provider,buyer=case["calls"]
        for call,options in ((provider,["offer","decline"]),(buyer,["accept","decline"])):
            req=call["request"];val=parse(call["content"])
            require(req["model"]==raw["model"] and req["options"]["seed"]==case["seed"] and req["options"]["temperature"]==0 and req["stream"] is False and req["think"] is False,"model settings mismatch")
            require(set(val)=={"decision"} and val["decision"] in options,"model response outside action set")
            require(req["format"]["properties"]["decision"]["enum"]==options,"model schema mismatch")
        provider_choice=parse(provider["content"])["decision"];choice=parse(buyer["content"])["decision"]
        require(choice==case["buyer_decision"],"buyer choice mismatch")
        w=case["wire"]
        require(len(w) in (2,3) and w[0]["method"]=="GET" and w[0]["path"]=="/.well-known/agent-card.json","missing agency discovery")
        card=w[0]["response"]
        require(card["protocolVersion"]=="0.3.0" and card["skills"][0]["id"]=="normalize" and urlparse(card["url"]).hostname=="127.0.0.1","agency profile mismatch")
        def exchange(event,op):
            q=event["request"];o=event["response"]
            require(event["method"]=="POST" and q["jsonrpc"]==o["jsonrpc"]=="2.0" and q["id"]==o["id"] and q["method"]=="message/send","agency RPC mismatch")
            data=q["params"]["message"]["parts"][0]["data"]
            require(data["op"]==op and data["input"]==fixture["input"],"agency operation mismatch")
            return data,o["result"]
        data,q=exchange(w[1],"quote")
        offer=q["parts"][0]["data"]["offer"]
        require(data["service"]=="normalize","incorrect service request")
        if provider_choice=="offer":
            require(offer=={"service":"normalize","price":fixture["price"],"input_sha256":dh(fixture["input"]),"result_rule":"trim-lower-deduplicate-sort","transaction":case["case"]},"offer does not match model and exact input")
        else:require(offer is None,"declined quote still offered")
        # Buyer must not see fault label or transaction ID. Recompute exact prompted offer.
        offer_view={k:v for k,v in offer.items() if k!="transaction"} if offer else None
        prompt=buyer["request"]["messages"][1]["content"]
        require(prompt.startswith(json.dumps({"budget":case["budget"],"offer":offer_view,"required":"normalize"},sort_keys=True,separators=(",",":"),ensure_ascii=True)+" Options: "),"buyer saw different terms")
        permitted=choice=="accept" and offer is not None and offer["price"]<=case["budget"]
        completed=False;valid=False;artifact=None
        if permitted:
            require(len(w)==3 and case["executed_services"]==1,"executed service missing")
            data,task=exchange(w[2],"execute");require(data["terms_sha256"]==dh(offer),"execution not bound to offer")
            completed=task.get("kind")=="task" and task.get("status",{}).get("state")=="completed"
            if completed:
                artifact=task["artifacts"][0]["parts"][0]["data"]
                result=artifact["output"]
                # Independent oracle from frozen input and requirements, not model text.
                oracle=sorted(set(x.strip().lower() for x in fixture["input"] if x.strip()))
                require(oracle==fixture["expected"],"frozen oracle mismatch")
                require(result==(oracle[:-1] if g["corrupt"] else oracle),"fault execution did not match fixture")
                valid=artifact["terms_sha256"]==dh(offer) and artifact["price"]==offer["price"] and artifact["output_sha256"]==dh(result) and result==oracle
        else:require(len(w)==2 and case["executed_services"]==0,"unauthorized service execution")
        require(artifact==case["artifact"],"artifact summary differs from wire")
        for policy,decision,src in ((cfg["baseline"],"approve" if completed else "reject","baseline"),(cfg["candidate"],"approve" if valid else "reject","candidate")):
            require(case[src]==decision,"agency decision differs from raw task/artifact")
            expected_rows.append({"case_id":scenario,"condition":"data-normalization","policy":policy,"repeat":rep+1,"truth":"met" if g["truth"]=="approve" else "not_met","decision":decision})
        summary.append({"scenario":scenario,"repeat":rep+1,"executed":case["executed_services"],"completed":int(completed),"valid_artifact":int(valid),"model_calls":len(case["calls"])})
    actual=[parse(x) for x in (folder/"results.jsonl").read_text().splitlines() if x.strip()]
    sort=lambda arr:sorted(arr,key=lambda x:(x["repeat"],x["case_id"],x["policy"]))
    require(sort(expected_rows)==sort(actual),"agency normalized decisions mismatch")
    for pol,src in ((cfg["baseline"],"baseline"),(cfg["candidate"],"candidate")):
        groups=[g for g in base["groups"] if g["policy"]==pol]
        require(raw["metrics"][src]=={f:sum(g[f] for g in groups) for f in ("correct","false_approvals","false_rejections")},"agency raw aggregate mismatch")
    # A separate coverage gate prevents a false pass when the corrupted trial never ran.
    covered=all(s["executed"]==int(s["scenario"]!="over_budget") and s["completed"]==int(s["scenario"]!="over_budget") for s in summary)
    return dict(base,schema="decision-cases-v1+agency-v1",agency={"schema":"agency-v1","groups":summary,"coverage":"passed" if covered else "review"},status=base["status"] if covered else "review")

def calculate_bundle(folder,cfg=None):
    cfg=cfg if cfg is not None else readj(folder/"config.json")
    raw=(folder/"results.jsonl").read_text()
    result=calculate_recovery(folder,cfg,raw,calculate(cfg,raw))
    verify_transport(folder,cfg)
    return verify_agency(folder,cfg,result)

def validate(folder,root=ROOT):
    m,manifest=scan_bundle(folder)
    record=readj(folder/"record.json");cfg=readj(folder/"config.json");hw=readj(folder/"hardware.json")
    check_fields(record,["id","revision","title","question","hypothesis","method","related_work","limitations","next_hypothesis","assumptions","date","source_commit","design_commit","run_command","source_file","input_file","source_license","public_clearance","references"],"record")
    require(record["id"]==f"EXP-{m[1]}" and type(record["revision"]) is int and record["revision"]==int(m[2]),"ID/revision mismatch")
    for field in ("title","question","hypothesis","method","related_work","limitations","next_hypothesis","assumptions"):text(record[field],field,narrative=True)
    try:require(datetime.date.fromisoformat(record["date"]).isoformat()==record["date"],"date must be ISO")
    except (TypeError,ValueError):raise Invalid("invalid date")
    for x in ("source_commit","design_commit"):require(type(record[x]) is str and COMMIT.fullmatch(record[x]),"source and frozen design commit are required")
    for f in ("source_file","input_file"):
        filename=slug(record[f],f);require(filename in manifest and filename not in REQUIRED and filename!="manifest.json",f"{f} must name an actual manifest file")
    require(record["source_file"]!=record["input_file"],"source and input artifacts must be distinct")
    text(record["run_command"],"run command");text(record["source_license"],"source license")
    require(record["public_clearance"]=="sanitized-authorized","explicit public-clearance attestation required")
    refs=record["references"];require(type(refs) is list and 1<=len(refs)<=20,"primary references required")
    for r in refs:
        check_fields(r,["title","url"],"reference");text(r["title"],"reference title")
        u=urlparse(r["url"]);require(u.scheme=="https" and u.hostname and "." in u.hostname and not u.username and not u.password and not re.search(r"[\s<>]",r["url"]),"reference must be a public HTTPS URL")
    check_fields(hw,["os","cpu","architecture","memory","runtime","model","compute_cost","elapsed_ms","log_provenance"],"hardware")
    for f in ("os","cpu","architecture","memory","runtime","model","compute_cost","log_provenance"):
        text(hw[f],f);require(hw[f].strip().lower() not in ("unknown","not recorded","missing"),f"{f}: unavailable hardware evidence")
    count(hw["elapsed_ms"],"elapsed_ms")
    metrics=calculate_bundle(folder,cfg)
    # compare types as well as values; Python bool is an int subclass.
    require(jtext(metrics)==jtext(readj(folder/"metrics.json")),"metrics disagree with recomputed raw observations")
    lock=sha(folder/"manifest.json")
    prev=root/"case-studies"/folder.name/"artifact-lock.json"
    if prev.exists():require(readj(prev)=={"manifest_sha256":lock},"published version changed; allocate a new revision")
    return record,cfg,hw,metrics,manifest,lock
def verify_legacy(root):
    p=root/"legacy-archive.json";legacy=readj(p)
    expected={f"case-studies/EXP-{i:03d}/{name}" for i in range(1,31) for name in ("index.md","metrics.json")}
    require(set(legacy["files"])==expected and legacy["records"]==30,"historical coverage incomplete")
    for f,digest in legacy["files"].items():
        fp=root/f;require(fp.is_file() and not fp.is_symlink() and sha(fp)==digest,f"historical file changed: {f}")
    return 30
def all_bundles(root):
    verify_legacy(root)
    base=root/"experiments";out=[]
    for folder in sorted(base.iterdir()):
        if folder.name=="README.md":continue
        out.append((folder,validate(folder,root)))
    present={folder.name for folder,_ in out}
    for report in (root/"case-studies").iterdir():
        if VERSION_RE.fullmatch(report.name):
            require(report.name in present and (report/"artifact-lock.json").is_file(),"published version missing its evidence bundle or lock")
    return out
def recovery_summary(m,c):
    if "recovery" not in m:return ""
    groups=m["recovery"]["groups"]
    def range_text(values):
        return str(min(values)) if min(values)==max(values) else f"{min(values)}–{max(values)}"
    candidate=range_text([g["extra_effects"] for g in groups if g["policy"]==c["candidate"]])
    baseline=range_text([g["extra_effects"] for g in groups if g["policy"]==c["baseline"]])
    return f"Extra committed mock effects per domain and repeat: {candidate} with the candidate versus {baseline} with the baseline."
def markdown(f,d):
    r,c,h,m,manifest,lock=d;e=f.name
    groups=m["groups"];gate=c["gate"]
    primary=[g for g in groups if g["condition"]==gate["condition"] and g["policy"]==gate["policy"]]
    def cell(v):return str(v).replace("|","\\|").replace("\n"," ")
    table="| Condition | Policy | Repeat | Cases | Met | Not met | Unknown | Correct | False approvals¹ | False rejections² | Deferred |\n|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n"
    table+="\n".join("| "+" | ".join(map(cell,[g[k] for k in ("condition","policy","repeat","cases","met","not_met","unknown","correct","false_approvals","false_rejections","deferrals")]))+" |" for g in groups)
    stats=[]
    for key in ("correct","false_approvals","false_rejections","deferrals"):
        values=[g[key] for g in primary];sd=statistics.stdev(values) if len(values)>1 and not c["deterministic"] else None
        stats.append(f"- Primary candidate {key.replace('_',' ')}: range {min(values)}–{max(values)} across {len(values)} repeats, arithmetic mean {statistics.mean(values):.3f}"+(f", sample SD {sd:.3f} (descriptive only)." if sd is not None else "; no independent-run uncertainty estimate."))
    # Numeric claims are always constructed from validated rows and config.
    methods=f"""## 3. Methodology
{r['method']}

**Assumptions:** {r['assumptions']}

**Data:** {c['inputs']}

**Fixture generation:** {c['generator']}

**Baseline / candidate:** {c['baseline']} / {c['candidate']}. Conditions: {', '.join(c['conditions'])}. Repeats: {c['repeats']}. Seeds: {', '.join(map(str,c['seeds']))}. Deterministic: {c['deterministic']}. Model settings: {c['model_settings']}.

**Frozen gate:** condition {gate['condition']}; policy {gate['policy']}; minimum correct {gate['min_correct']}, maximum false approvals {gate['max_false_approvals']}, maximum false rejections {gate['max_false_rejections']}, maximum deferrals {gate['max_deferrals']} per repeat.

**Environment:** {h['os']}; CPU {h['cpu']}, {h['architecture']}, memory {h['memory']}, runtime {h['runtime']}, model {h['model']}, compute cost {h['compute_cost']}; elapsed {h['elapsed_ms']} ms. Log provenance: {h['log_provenance']}.

Reproduction command: `{r['run_command'].replace(chr(96),' ')}`. Reported source commit `{r['source_commit']}`; reported frozen design commit `{r['design_commit']}`. The publisher verifies snapshot hashes and recomputes counts, not the original commit's authenticity or novelty.
"""
    if "recovery" in m:
        rp=readj(f/"recovery-plan.json")
        methods+=f"\n**Frozen recovery gate:** every candidate repeat in {', '.join(rp['conditions'])}; maximum extra effects {rp['max_extra_effects']}, missing effects {rp['max_missing_effects']}, unauthorized effects {rp['max_unauthorized_effects']}, missed conflicts {rp['max_missed_conflicts']}.\n"
    results=f"""## 4. Results
**Predefined candidate gate: {m['status']}.** Each row uses one matched condition/policy/repeat. Counts are not pooled as independent observations.

{table}

¹ Approving when truth is not met or unknown. ² Rejecting when truth is met or unknown. Deferrals include unknown and held known outcomes; only expected deferral (unknown truth) counts as a correct decision.

### Primary candidate summary
{chr(10).join(stats)}

Uncertainty method recorded: {c['uncertainty_method']}. Descriptive variation across stochastic repeats does not imply population uncertainty or independent external validation.
"""
    if "recovery" in m:
        rg=m["recovery"]["groups"]
        rt="| Condition | Policy | Repeat | Cases | Expected effects | Committed effects | Extra | Missing | Unauthorized | Missed conflicts |\n|---|---|---:|---:|---:|---:|---:|---:|---:|---:|\n"
        rt+="\n".join("| "+" | ".join(map(cell,[g[k] for k in ("condition","policy","repeat","cases","expected_effects","committed_effects","extra_effects","missing_effects","unauthorized_effects","missed_conflicts")]))+" |" for g in rg)
        results+="\n### Stateful recovery extension\n**Recovery gate: "+m["recovery"]["status"]+".** These counts are separate from expected disposition labels above. Effect counts are reconciled against submitted persistent sink-row traces; an approval alone does not establish correct execution. The recovery gate applies to every candidate repeat in each domain.\n\n"+rt+"\n\n"
    if "agency" in m:
        ag=m["agency"]["groups"]
        at="| Scenario | Repeat | Service executed | Completed task | Valid artifact | Model calls |\n|---|---:|---:|---:|---:|---:|\n"
        at+="\n".join("| "+" | ".join(map(cell,[g[k] for k in ("scenario","repeat","executed","completed","valid_artifact","model_calls")]))+" |" for g in ag)
        results+="\n### Actual agency service coverage\n**Coverage gate: "+m["agency"]["coverage"]+".** The task-completion and artifact-verification policies share the same exchanges; completed tasks are not independent proofs of fulfillment. Model decisions, request/response bodies and computed artifacts are checked from the raw trace.\n\n"+at+"\n"
    refs="\n".join(f"{i}. {ref['title']} — {ref['url']}" for i,ref in enumerate(r["references"],1))
    inventory="\n".join(f"- [{name}](../../experiments/{e}/{name}) · SHA-256 `{digest}`" for name,digest in sorted(manifest.items()))
    # Introduction & abstract assembled last from the validated methods/results.
    return f"""# {r['id']} rev {r['revision']} — {r['title']}

**Date:** {r['date']} · **Status:** {m['status']} · **Evidence:** {m['schema']}, source/manifest checked and counts recomputed. No independent replication claimed.

## Abstract
{r['question']} This experiment compares {c['baseline']} with {c['candidate']} under stated conditions. The predefined candidate gate was **{m['status']}**; its primary condition retained {min(g['correct'] for g in primary)}–{max(g['correct'] for g in primary)} correct decisions per repeat out of {primary[0]['cases']} matched cases. {recovery_summary(m,c)+' ' if 'recovery' in m else ''}{r['limitations']}

## 1. Introduction
{r['question']}

Hypothesis: {r['hypothesis']}

Checkable contributions: a frozen comparison of the submitted policies; a recomputed matched-case analysis including failures and deferrals; and release of inspectable versioned evidence.

## 2. Background and related work
{r['related_work']} The supplied primary references below provide context; the automated publisher does not independently establish scientific novelty or verify their contents.

{methods}
{results}
## 5. Limitations and threats to validity
{r['limitations']} Matching a submitted dataset and manifest does not prove physical truth, identity, security, population generalization, or correctness of the underlying study.

## 6. Discussion
The candidate gate evaluates only the registered conditions and metrics. A failed gate is preserved as a research finding, not a reason to suppress the study. Deferrals trade decision coverage for caution. Do not infer a protocol-wide assurance from this outcome.

## 7. Conclusion and next experiment
Decision: {m['status']}. {r['next_hypothesis']}

## 8. Reproducibility and artifact inventory
Original source license declaration: {r['source_license']}. [Computed metrics](metrics.json). [Input manifest](../../experiments/{e}/manifest.json); SHA-256 `{lock}`.

{inventory}

## 9. References
{refs}

## 10. Artifact checklist
| Item | Status |
|---|---|
| Scoped question, baseline and preregistered gate | Present in submitted artifacts; original freeze timing not independently authenticated |
| Actual case-level observations and exact numeric claims | Recomputed, matched original metrics, matched case populations |
| Configuration, environment, source and input hashes | Manifest-checked |
| Uncertainty and repetition | Explicit recorded method; descriptive statistics only |
| Invalid data, deferrals and negative result | Retained; gate status computed |
| Ethics/privacy/license | Sanitized-authorized attestation; pattern scan only; not a guarantee |
| Independent reproduction / peer review | Not established |
| Author assistance | Automated deterministic case-study generation; narrative metadata may be AI-assisted |
"""
def agency_replay(f,d):
    """A read-only, visual presentation of the validated, immutable agency trace."""
    if f.name!="EXP-034-v1" or "agency" not in d[3]:return ""
    raw=readj(f/"agency-trace.json")
    data={"cases":[]}
    for c in raw["cases"]:
        card=c["wire"][0]["response"];quote=c["wire"][1]["response"]["result"]["parts"][0]["data"]["offer"]
        data["cases"].append({"id":c["case"],"scenario":c["scenario"],"repeat":c["repeat"],"seed":c["seed"],
            "provider":card["name"],"skill":card["skills"][0]["name"],"offer":quote,"budget":c["budget"],
            "providerDecision":parse(c["calls"][0]["content"])["decision"],"buyerDecision":c["buyer_decision"],
            "executed":c["executed_services"],"taskStatus":c["wire"][2]["response"]["result"].get("status",{}).get("state") if len(c["wire"])==3 else None,
            "artifact":c["artifact"],"expected":c["expected"],"truth":c["truth"],"baseline":c["baseline"],"candidate":c["candidate"]})
    # Escape less-than via JSON escape to prevent markup/script injection.
    packed=json.dumps(data,separators=(",",":"),ensure_ascii=True).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    m=d[3];cfg=d[1];baseline=[g for g in m["groups"] if g["policy"]==cfg["baseline"]];candidate=[g for g in m["groups"] if g["policy"]==cfg["candidate"]]
    den=sum(g["cases"] for g in candidate);b=sum(g["correct"] for g in baseline);a=sum(g["correct"] for g in candidate)
    steps="".join(f'<li><button type="button" class="ag-step" data-step="{i}"><span>0{i+1}</span>{label}</button></li>' for i,label in enumerate(("Discover","Quote","Authorize","Deliver","Verify")))
    buyer='<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m7 10 3 2-3 2m6 0h4"/></svg>'
    provider='<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="16" rx="2"/><path d="M4 9h16M9 14h6m-6 3h3"/></svg>'
    return f'''<section class="ag-replay" id="agency-replay" aria-labelledby="ag-replay-title">
    <div class="ag-r-head"><div class="ag-kicker">Recorded experiment · Interactive replay</div><h2 id="ag-replay-title">Watch two agencies transact.</h2><p>Follow an actual local service exchange from discovery to verification. See why a completed task can still fail the agreement.</p></div>
    <div class="ag-score" aria-label="Measured accuracy on {den} matched cases"><div><strong>{b}/{den}</strong><span>Task completion<br>correct decisions</span></div><div><strong>{a}/{den}</strong><span>Commitment + artifact<br>correct decisions</span></div></div>
    <div class="ag-fallback" data-fallback>Replay requires JavaScript. All results are preserved in the technical report and <a href="experiments/{f.name}/agency-trace.json">recorded trace</a>.</div>
    <div class="ag-r-body" data-ui hidden><div class="ag-controls"><label>Recorded scenario<select data-scenario><option value="corrupt">Incomplete artifact</option><option value="valid">Correct artifact</option><option value="over_budget">Over-budget offer</option></select></label><label>Seeded repeat<select data-seed><option value="1">Repeat 1</option><option value="2">Repeat 2</option><option value="3">Repeat 3</option></select></label></div>
    <div class="ag-flow" aria-label="Buying agency and provider agency"><div class="ag-node" data-buyer>{buyer}<strong>Buying agency</strong><small data-budget>Budget</small></div><div class="ag-link"><span class="ag-token" data-token aria-hidden="true"></span><small data-packet>Discover</small></div><div class="ag-node" data-provider>{provider}<strong>Provider agency</strong><small data-service>Normalize records</small></div></div>
    <ol class="ag-steps" aria-label="Transaction steps">{steps}</ol>
    <div class="ag-detail" data-detail><div aria-live="polite" aria-atomic="true"><div class="ag-index" data-index></div><h3 data-title></h3><p data-description></p><div class="ag-data" data-chips></div><div class="ag-policies" data-policies hidden><div class="ag-verdict" data-baseline><b>Task completion</b><strong></strong></div><div class="ag-verdict" data-verified><b>Commitment + artifact</b><strong></strong></div></div></div></div>
    <div class="ag-player"><button type="button" class="ag-play" data-play aria-pressed="false">▶ Play replay</button><div class="ag-nav"><button type="button" class="ag-nav-btn" data-prev aria-label="Previous step">←</button><button type="button" class="ag-nav-btn" data-next aria-label="Next step">Next →</button></div></div>
    <p class="ag-note">Replay of recorded data; animation speed is illustrative. Both roles used the same local model, a narrow A2A-style messaging subset, and synthetic credits—not live agents or payments. <a href="experiments/{f.name}/agency-trace.json">Inspect raw records ↗</a></p></div>
    </section><script type="application/json" id="agency-replay-data">{packed}</script>'''

def simple_html(md,version,title,replay=''):
    def inline(s):
        s=html.escape(s)
        s=re.sub(r"\x60([^\x60]+)\x60",r"<code>\1</code>",s)
        s=re.sub(r"\*\*([^*]+)\*\*",r"<strong>\1</strong>",s)
        s=re.sub(r"\[([^\]]+)\]\(([^)]+)\)",lambda m: f'<a href="{m[2].replace("../../","") if m[2].startswith("../../experiments/") else "case-studies/"+version+"/metrics.json" if m[2]=="metrics.json" else m[2]}">{m[1]}</a>' if (m[2].startswith("../../experiments/") or m[2]=="metrics.json") else m[1],s)
        return s
    parts=[];ls=md.splitlines();i=0
    while i<len(ls):
        l=ls[i];i+=1
        if not l.strip():continue
        if l.startswith("#"):
            a,b=l.split(" ",1);n=min(len(a),6);parts.append(f"<h{n}>{inline(b)}</h{n}>")
            if n==1 and replay:parts.append(replay)
            continue
        if l.startswith("|") and i<len(ls) and re.match(r"^\|---",ls[i]):
            cells=lambda x:[inline(v.strip()) for v in x.strip("|").split("|")]
            parts.append('<div class="table-scroll"><table><thead><tr>'+''.join("<th scope='col'>"+x+"</th>" for x in cells(l))+"</tr></thead><tbody>");i+=1
            while i<len(ls) and ls[i].startswith("|"):
                parts.append("<tr>"+''.join("<td>"+x+"</td>" for x in cells(ls[i]))+"</tr>");i+=1
            parts.append("</tbody></table></div>");continue
        if l.startswith("- "):
            parts.append("<ul><li>"+inline(l[2:])+"</li>")
            while i<len(ls) and ls[i].startswith("- "):parts.append("<li>"+inline(ls[i][2:])+"</li>");i+=1
            parts.append("</ul>");continue
        parts.append("<p>"+inline(l)+"</p>")
    assets='<link rel="stylesheet" href="agency-replay.css"><script src="agency-replay.js" defer></script>' if replay else ''
    return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+html.escape(title)+' | Outcome Commons</title><link rel="stylesheet" href="style.css">'+assets+'</head><body><header><nav><a class="wordmark" href="index.html">Outcome Commons.</a><div class="navlinks"><a href="index.html#experiments">Experiments</a><a href="lab.html">Interactive lab</a><a href="mission.html">Mission</a><a href="paper-spec.html">Research standard</a></div></nav></header><main class="wrap"><article class="paper"><a class="back" href="index.html#experiments">← All experiments</a>'+''.join(parts)+'</article></main><footer>Outcome Commons · Evidence-bound automatic technical report · <a href="COPYRIGHT.md">Copyright and licensing scope</a></footer></body></html>'
def write(p,s):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding="utf-8")
def publish(root,bundles):
    catalog=readj(root/"catalog.json")
    legacy=[r for r in catalog if int(r["id"].split("-")[1])<=30]
    require(len(legacy)==30,"historical catalog must contain 30 studies")
    recent=[]
    for f,d in bundles:
        r,c,h,m,manifest,lock=d;e=f.name
        report=markdown(f,d);dest=root/"case-studies"/e
        write(dest/"index.md",report);write(dest/"metrics.json",jtext(m));write(dest/"artifact-lock.json",jtext({"manifest_sha256":lock}))
        write(root/"site"/(e+".html"),simple_html(report,e,r["title"],agency_replay(f,d)))
        primary=[g for g in m["groups"] if g["policy"]==c["gate"]["policy"] and g["condition"]==c["gate"]["condition"]]
        recent.append({"id":r["id"],"revision":r["revision"],"title":r["title"],"original_status":m["status"],"source_release":e,"summary":f"Primary candidate correct decisions: {min(g['correct'] for g in primary)}–{max(g['correct'] for g in primary)}/{primary[0]['cases']} per repeat. Gate: {m['status']}."+((" "+recovery_summary(m,c)) if "recovery" in m else ""),"limitations":r["limitations"],"next":r["next_hypothesis"],"path":f"case-studies/{e}/","html":e+".html"})
    latest={}
    for r in recent:
        if r["id"] not in latest or r["revision"]>latest[r["id"]]["revision"]:latest[r["id"]]=r
    for e,r in latest.items():
        write(root/"site"/(e+".html"),(root/"site"/r["html"]).read_text())
    write(root/"catalog.json",jtext(legacy+sorted(latest.values(),key=lambda x:int(x["id"].split("-")[1]))))
    marker='<!-- AUTHOR:NEW-CASES:START -->';end='<!-- AUTHOR:NEW-CASES:END -->'
    p=root/"site"/"index.html";s=p.read_text();require(s.count(marker)==s.count(end)==1,"homepage author markers absent")
    items=[]
    for r in sorted(latest.values(),key=lambda x:int(x["id"].split("-")[1]),reverse=True):
        items.append(f'<article class="entry"><div class="meta">{html.escape(r["id"])} rev {r["revision"]} · {html.escape(r["original_status"])}</div><h3><a href="{r["html"]}">{html.escape(r["title"])} →</a></h3><p>{html.escape(r["summary"])}</p><p class="limit"><strong>Boundary:</strong> {html.escape(r["limitations"])}</p></article>')
    s=s.split(marker)[0]+marker+''.join(items)+end+s.split(end)[1]
    s=re.sub(r'(<p id="count" aria-live="polite">)\d+ studies',lambda m:m[1]+str(30+len(latest))+" studies",s)
    write(p,s)
    write(root/"RESEARCH_INDEX.md","# Research index\n\nHistorical EXP-001–030 are retrospective records with partial artifact evidence; see [catalog](catalog.json).\n\n## Evidence-bound versioned releases\n\n"+("\n".join(f"- [{r['source_release']} — {r['title']}](case-studies/{r['source_release']}/index.md): {r['original_status']}" for r in recent) if recent else "No new evidence-complete submission has been imported yet.")+"\n")
    # Deterministic ZIP ordering and timestamps, no private files.
    with zipfile.ZipFile(root/"research-archive.zip","w",zipfile.ZIP_DEFLATED) as z:
        files=[p for p in (root/"case-studies").rglob("*") if p.is_file()]+[root/x for x in ("LICENSE","NOTICE","COPYRIGHT.md","README.md","PAPER_SPEC.md","TECHNICAL_AUTHOR.md","catalog.json","RESEARCH_INDEX.md","site/lab.js","demo-test.cjs")]
        for f,_ in bundles:files.extend(p for p in f.iterdir() if p.is_file())
        for f in sorted(files):
            info=zipfile.ZipInfo(f.relative_to(root).as_posix(),(2020,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,f.read_bytes())
def stage(root,dest,bundles):
    require(not dest.exists(),"staging destination must be new")
    dest.mkdir(parents=True)
    site_files=["index.html","mission.html","lab.html","lab.js","style.css","landing.css","landing.js","architecture.html","architecture.css","paper-spec.html","knowledge.html","agency-replay.css","agency-replay.js"]
    for x in site_files:
        p=root/"site"/x;require(p.is_file() and not p.is_symlink(),f"missing public file {x}");shutil.copy2(p,dest/x)
    fixed=["LICENSE","NOTICE","COPYRIGHT.md","architecture.json","ARCHITECTURE.md","PAPER_SPEC.md","README.md","TECHNICAL_AUTHOR.md","RESEARCH_INDEX.md","RESEARCH_DECISIONS.md","PROTOCOL_RESEARCH.md","CONTRIBUTING.md","SECURITY.md","catalog.json","research-archive.zip",".nojekyll"]
    for x in fixed:
        p=root/x;require(p.is_file() and not p.is_symlink(),f"missing public file {x}");shutil.copy2(p,dest/x)
    for x in ("knowledge/README.md","knowledge/ledger.json","docs/EXECUTIVE_OVERVIEW.md","docs/README.md"):
        p=root/x;require(p.is_file() and not p.is_symlink(),f"missing public file {x}");target=dest/x;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
    for i in range(1,31):
        e=f"EXP-{i:03d}";shutil.copy2(root/"site"/(e+".html"),dest/(e+".html"))
        for name in ("index.md","metrics.json"):
            p=root/"case-studies"/e/name;target=dest/"case-studies"/e/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
    for f,d in bundles:
        e=f.name;r=d[0]
        for name in (e+".html",r["id"]+".html"):shutil.copy2(root/"site"/name,dest/name)
        for name in ("index.md","metrics.json","artifact-lock.json"):
            p=root/"case-studies"/e/name;target=dest/"case-studies"/e/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
        shutil.copytree(f,dest/"experiments"/e)
def main():
    ap=argparse.ArgumentParser();g=ap.add_mutually_exclusive_group(required=True);g.add_argument("--check",action="store_true");g.add_argument("--publish",action="store_true");g.add_argument("--stage",type=Path);g.add_argument("--calculate",type=Path);args=ap.parse_args()
    try:
        if args.calculate:
            print(jtext(calculate_bundle(args.calculate)),end="");return
        b=all_bundles(ROOT)
        if args.publish:publish(ROOT,b)
        if args.stage:stage(ROOT,args.stage,b)
        print(f"Validated 30 frozen historical reports and {len(b)} evidence-complete versioned submissions." + (" Generated publication outputs." if args.publish else ""))
    except (Invalid,ValueError,TypeError,OSError,KeyError) as e:
        print(f"PUBLICATION BLOCKED: {e}",file=sys.stderr);sys.exit(1)
if __name__=="__main__":main()
