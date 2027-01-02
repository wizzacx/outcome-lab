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
    if p.name=="kernel-trace.json":
        # Compact synthetic JWS signatures are high entropy; a random substring
        # can match the API-key pattern. This exact schema is independently
        # verified in kernel_evidence. Scan decoded claims and all non-JWS text;
        # permit only the encoded signatures of known Ed25519 fixture JWT types.
        import base64
        def decode(s):return base64.urlsafe_b64decode(s+"="*(-len(s)%4))
        def inspect(match):
            a,b,c=match.groups()
            try:
                header=parse(decode(a).decode());claims=decode(b).decode()
                if header not in ({"alg":"EdDSA","typ":"oc-delegation+jwt"},{"alg":"EdDSA","typ":"oc-commitment+jwt"},{"alg":"EdDSA","typ":"oc-observation+jwt"}) or len(decode(c))!=64:return match.group(0)
                require(not SECRETS.search(claims),"sensitive fixture JWT claims")
                return '"synthetic-JWS-signature-screened"'
            except (UnicodeError,ValueError,TypeError):return match.group(0)
        require(parse(content).get("schema")=="closed-kernel-v1","invalid kernel fixture")
        content=re.sub(r'"([A-Za-z0-9_-]+)\.([A-Za-z0-9_-]+)\.([A-Za-z0-9_-]+)"',inspect,content)
    if p.name=="independent-mapping-trace.json":
        # Only this typed experiment's synthetic EdDSA fixture signature
        # segments are exempted from the generic API-key substring heuristic.
        # The independent evidence auditor verifies each signed binding.
        import base64
        require(parse(content).get("schema")=="independent-mappings-v1","wrong mapping evidence schema")
        def decode(s):return base64.urlsafe_b64decode(s+"="*(-len(s)%4))
        def screen(match):
            a,b,c=match.groups()
            try:
                header=parse(decode(a).decode());claims=decode(b).decode()
                if header not in ({"alg":"EdDSA","typ":"at+jwt"},{"alg":"EdDSA","typ":"oc-portable-commitment+jwt"}) or len(decode(c))!=64:return match.group(0)
                require(not SECRETS.search(claims),"sensitive fixture JWT claims")
                return a+"."+b+".synthetic-signature-screened"
            except (UnicodeError,ValueError,TypeError):return match.group(0)
        content=re.sub(r'(?<![A-Za-z0-9_-])([A-Za-z0-9_-]+)\.([A-Za-z0-9_-]+)\.([A-Za-z0-9_-]+)(?![A-Za-z0-9_-])',screen,content)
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
        require(name.endswith((".json",".jsonl",".txt",".md",".py",".csv",".yaml",".yml",".js",".ts",".cjs",".mjs",".log")), "artifact must be inspectable text")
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

def verify_sdk_agency(folder,cfg,base):
    """Check SDK calls, scoped grants, signed persisted observations and matched decisions."""
    p=folder/"sdk-trace.json"
    if not p.exists():
        require(not folder.name.startswith("EXP-035-"),"required SDK trace absent")
        return base
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.exceptions import InvalidSignature
    def norm(x):
        if isinstance(x,dict):return {k:norm(v) for k,v in x.items()}
        if isinstance(x,list):return [norm(v) for v in x]
        if type(x) is float and x.is_integer():return int(x)
        return x
    def canon(x):return json.dumps(norm(x),sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
    def digest(x):return hashlib.sha256(canon(x)).hexdigest()
    def proof(key,packet):
        try:Ed25519PublicKey.from_public_bytes(bytes.fromhex(key)).verify(bytes.fromhex(packet["signature"]),canon(packet["body"]));return packet["body"]
        except (KeyError,ValueError,TypeError,InvalidSignature):return None
    r=readj(p);f=readj(folder/"fixtures.json")
    require(r["schema"]=="sdk-agency-v1" and r["runtime"]["packages"]["a2a-sdk"]=="1.4.1" and r["runtime"]["packages"]["mcp"]=="2.4.1","SDK schema or versions differ")
    require(HASH.fullmatch(r["authority_public"]) and HASH.fullmatch(r["observer_public"]) and r["authority_public"]!=r["observer_public"],"distinct public keys required")
    obs={}
    for packet in r["observations"]:
        body=proof(r["observer_public"],packet)
        require(body is not None and body["transaction"] not in obs and body["report_sha256"]==digest(body["report"]),"observer signature, unique row or report digest mismatch")
        obs[body["transaction"]]=packet
    wire={};card=r["card"]
    require(card["skills"][0]["id"]=="schema-check" and card["supportedInterfaces"][0]["protocolVersion"]=="1.0" and card["supportedInterfaces"][0]["protocolBinding"]=="JSONRPC","SDK discovery interface mismatch")
    require(r["wire"][0]["method"]=="GET" and r["wire"][0]["path"]=="/.well-known/agent-card.json" and r["wire"][0]["response"]==card,"SDK discovery missing")
    for w in r["wire"]:
        require(w["status"]==200,"unexpected HTTP error")
        for k in ("request_bytes","response_bytes"):count(w[k],k)
        if w["method"]=="GET":continue
        q,a=w["request"],w["response"]
        require(w["path"]=="/rpc" and q["jsonrpc"]==a["jsonrpc"]=="2.0" and q["id"]==a["id"] and q["method"]=="SendMessage","A2A RPC mismatch")
        mid=q["params"]["message"]["messageId"]
        require(mid not in wire,"duplicated A2A message ID")
        wire[mid]=(norm(q["params"]["message"]["parts"][0]["data"]),norm(a["result"]["task"]))
    mc={}
    for w in r["mcp_wire"]:
        q,a=w["request"],w["response"]
        require(w["path"]=="/mcp" and w["status"]==200 and q["jsonrpc"]==a["jsonrpc"]=="2.0" and q["id"]==a["id"],"MCP wire mismatch")
        for k in ("request_bytes","response_bytes"):count(w[k],k)
        require(q["params"]["_meta"]["io.modelcontextprotocol/protocolVersion"]=="2026-07-28","MCP version mismatch")
        mc.setdefault(w["a2a_message"],[]).append(w)
    gold={x["id"]:x for x in f["cases"]}
    require(cfg["conditions"]==f["domains"] and len(r["cases"])==len(gold)*len(f["domains"])*cfg["repeats"],"SDK fixture population mismatch")
    seen=set();used=set();used_mc=set();expected_observers=set();rows=[];coverage=[]
    def matched_task(mid,task):
        require(mid in wire and mid not in used,"A2A exchange missing or duplicated")
        used.add(mid);request,result=wire[mid]
        require(result=={k:v for k,v in task.items() if k!="elapsed_us"},"SDK task summary diverges from returned wire task")
        count(task["elapsed_us"],"task time")
        return request
    for c in r["cases"]:
        domain,rep,mode=c["domain"],c["repeat"],c["case"];key=(domain,rep,mode)
        require(domain in f["domains"] and 1<=rep<=cfg["repeats"] and mode in gold and key not in seen,"SDK case grid mismatch")
        seen.add(key);g=gold[mode];tx=f"{domain}-{rep}-{mode}"
        require(c["transaction"]==tx,"transaction identity mismatch")
        doc=f["documents"][domain]
        q=matched_task(tx+"-quote",c["quote"])
        require(q=={"op":"quote","transaction":tx,"domain":domain,"document":doc} and c["quote"]["status"]["state"]=="TASK_STATE_COMPLETED","quote request or task differs")
        offer={"transaction":tx,"service":"schema-check","domain":domain,"cost":2,"input_sha256":digest(doc)}
        require(c["offer"]==offer==c["quote"]["artifacts"][0]["parts"][0]["data"]["offer"],"quote does not bind precise terms")
        provided=dict(doc)
        if mode=="altered-document":provided["extra"]="different"
        require(c["document"]==provided,"document differs from registered fault")
        grant=c["grant"];body=proof(r["authority_public"],grant)
        issued=c["issued"];require(type(issued) is int and 0<issued<10**12,"invalid issued time")
        expected_scope={"aud":"outcome-schema-receiver","transaction":tx,"terms_sha256":digest(offer),"expires":issued-1 if mode=="expired-grant" else issued+300,"max_cost":2}
        require(grant["body"]==expected_scope and ((body is None) if mode=="forged-grant" else (body==expected_scope)),"grant scope or signature fault mismatch")
        paths=[("first","failed-task-after-effect"),("retry","")] if mode=="retry-after-failed-task" else [("a",""),("b","")] if mode=="concurrent-retry" else [("execute","tamper" if mode=="tamper" else "")]
        require(len(c["tasks"])==len(paths),"SDK retry attempts missing")
        tool_results=[];states=[];ids=set()
        for (suffix,fault),task in zip(paths,c["tasks"]):
            mid=tx+"-"+suffix
            request=matched_task(mid,task)
            require(request=={"op":"execute","terms":offer,"document":provided,"grant":grant,"fault":fault},"SDK executed unregistered request")
            require(task["id"] not in ids,"retry reused SDK terminal task identifier")
            ids.add(task["id"]);states.append(task["status"]["state"]);ww=mc.get(mid,[])
            require([w["request"]["method"] for w in ww]==["server/discover","tools/list","tools/call"],"MCP discovery, listing or call missing")
            used_mc.add(mid)
            require(all(w["transaction"]==tx for w in ww),"MCP transaction association differs")
            require("2026-07-28" in ww[0]["response"]["result"]["supportedVersions"] and [x["name"] for x in ww[1]["response"]["result"]["tools"]]==["perform"],"MCP capabilities differ")
            req=ww[2]["request"]["params"]
            require(req["name"]=="perform" and req["arguments"]=={"terms":offer,"document":provided,"grant":grant},"MCP actual arguments differ from A2A scope")
            result=ww[2]["response"]["result"]
            tool=result.get("structuredContent")
            if tool is None:tool=parse(result["content"][0]["text"])
            a=task["artifacts"][0]["parts"][0]["data"]
            require(a["tool"]==tool and a["mcp"]["version"]=="2026-07-28" and a["mcp"]["tools"]==["perform"],"MCP result differs from returned SDK artifact")
            now=tool["checked_at"];require(type(now) is int and issued<=now<10**12,"invalid receiver checked time")
            authorized=body is not None and body["expires"]>now and digest(provided)==offer["input_sha256"]
            if authorized:
                require(tool["state"]=="done" and tool["report"]==f["expected"][domain] and type(tool["replayed"]) is bool,"authorized MCP validation report differs")
            else:require(tool["state"]=="rejected" and tool["reason"]=="scope","unauthorized MCP effect attempted")
            tool_results.append(tool)
        packet=obs.get(tx)
        require(packet==c["receiver_observation"],"observer summary differs from signed record")
        actual=int(packet is not None)
        require(actual==g["expected_effects"],"unexpected durable receiver effect count")
        if actual:
            expected_observers.add(tx)
            statement=packet["body"]
            require(statement["terms_sha256"]==digest(offer) and statement["report"]==f["expected"][domain],"persisted observer report differs")
            require(sum(t["state"]=="done" and not t.get("replayed",False) for t in tool_results)==1,"receiver did not record exactly one first execution")
        else:require(all(t["state"]=="rejected" for t in tool_results),"disallowed receiver execution")
        if mode=="retry-after-failed-task":require(states==["TASK_STATE_FAILED","TASK_STATE_COMPLETED"] and [t["replayed"] for t in tool_results]==[False,True],"failed task recovery not exercised")
        if mode=="concurrent-retry":require(states==["TASK_STATE_COMPLETED"]*2 and sorted(t["replayed"] for t in tool_results)==[False,True],"concurrent paired retry not exercised")
        final=c["tasks"][-1];complete=final["status"]["state"]=="TASK_STATE_COMPLETED"
        artifact=final["artifacts"][0]["parts"][0]["data"]
        require(c["artifact"]==artifact,"final artifact summary differs")
        provided_obs=None if mode=="missing-observation" else packet
        require(c["delivered_observation"]==provided_obs,"observer delivery fault differs")
        if complete:
            expected=f["expected"][domain]
            report={"domain":domain,"valid":True,"errors":[]} if mode=="tamper" else expected
            require(artifact["terms_sha256"]==digest(offer) and artifact["report_sha256"]==digest(report) and artifact["report"]==report,"provider artifact or tamper differs")
        b="approve" if complete else "reject"
        if not complete:a="reject"
        elif provided_obs is None:a="defer"
        else:
            body=proof(r["observer_public"],provided_obs)
            a="approve" if body and body["transaction"]==tx and body["terms_sha256"]==artifact["terms_sha256"]==digest(offer) and body["report_sha256"]==artifact["report_sha256"]==digest(artifact["report"]) and body["report"]==artifact["report"]==f["expected"][domain] else "reject"
        require(b==c["baseline"] and a==c["candidate"],"SDK decision differs from returned task and signed observer")
        count(c["elapsed_us"],"case time")
        for policy,decision in ((cfg["baseline"],b),(cfg["candidate"],a)):
            rows.append({"case_id":mode,"condition":domain,"policy":policy,"repeat":rep,"truth":g["truth"],"decision":decision})
        coverage.append({"condition":domain,"repeat":rep,"scenario":mode,"actual_effects":actual,"expected_effects":g["expected_effects"],"a2a_tasks":len(c["tasks"]),"mcp_calls":len(c["tasks"]),"replays":sum(t.get("replayed",False) for t in tool_results),"elapsed_us":c["elapsed_us"]})
    require(used==set(wire) and used_mc==set(mc) and expected_observers==set(obs),"unmatched SDK or observer evidence")
    actual=[parse(x) for x in (folder/"results.jsonl").read_text().splitlines() if x.strip()]
    sort=lambda v:sorted(v,key=lambda x:(x["condition"],x["policy"],x["repeat"],x["case_id"]))
    require(sort(rows)==sort(actual),"SDK normalized observations differ")
    def payload(v):return {"requests":len(v),"request_body_bytes":sum(x["request_bytes"] for x in v),"response_body_bytes":sum(x["response_bytes"] for x in v)}
    # Timings are observations, not a scalability or independent replication claim.
    us=sorted(x["elapsed_us"] for x in coverage)
    timing={"p50_us":statistics.median(us),"p95_us":us[(95*len(us)+99)//100-1],"p99_us":us[(99*len(us)+99)//100-1]}
    all_candidate=[g for g in base["groups"] if g["policy"]==cfg["candidate"]]
    status=base["status"] if all(g["correct"]==g["cases"] and g["false_approvals"]==g["false_rejections"]==0 for g in all_candidate) else "review"
    return dict(base,schema="decision-cases-v1+sdk-agency-v1",sdk={"groups":coverage,"a2a":payload(r["wire"]),"mcp":payload(r["mcp_wire"]),"timing":timing,"total_observed_effects":len(obs)},status=status)

def verify_portal(folder,cfg,base):
    """Recompute portal interoperability coverage from actual SDK wire and signed rows."""
    p=folder/"portal-trace.json"
    if not p.exists():
        require(not folder.name.startswith("EXP-036-"),"required merchant portal trace absent")
        return base
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.exceptions import InvalidSignature
    def norm(v):
        if type(v) is dict:return {k:norm(x) for k,x in v.items()}
        if type(v) is list:return [norm(x) for x in v]
        if type(v) is float and v.is_integer():return int(v)
        return v
    def canonical(v):return json.dumps(norm(v),sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
    def digest(v):return hashlib.sha256(canonical(v)).hexdigest()
    def proof(key,packet):
        try:
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(key)).verify(bytes.fromhex(packet["signature"]),canonical(packet["body"]))
            return packet["body"]
        except (KeyError,ValueError,TypeError,InvalidSignature):return None
    r=readj(p);f=readj(folder/"fixtures.json")
    require(r["schema"]=="merchant-portal-v1" and r["runtime"]["packages"]["a2a-sdk"]=="1.4.1" and r["runtime"]["packages"]["mcp"]=="2.4.1" and r["runtime"]["typescript_sdk"]=="1.3.0","portal SDK/runtime mismatch")
    require(HASH.fullmatch(r["authority_public"]) and HASH.fullmatch(r["observer_public"]) and r["authority_public"]!=r["observer_public"],"portal trust keys not distinct")
    domain="invoice-validation";doc=f["documents"][domain];expected=f["expected"][domain]
    modes={c["id"]:c["truth"] for c in f["cases"]}
    require(modes=={"success":"met","tamper":"not_met","missing-observation":"unknown"} and cfg["conditions"]==f["clients"]==["python-sdk","typescript-sdk"] and cfg["repeats"]==f["repeats"],"unexpected portal fixture grid")
    obs={}
    for packet in r["observations"]:
        a=proof(r["observer_public"],packet)
        require(a and a["transaction"] not in obs and a["report"]==expected and a["report_sha256"]==digest(expected),"portal signed effect mismatch")
        obs[a["transaction"]]=packet
    mcp={}
    for w in r["mcp_wire"]:
        q,a=w["request"],w["response"]
        require(w["path"]=="/mcp" and w["status"]==200 and q["jsonrpc"]==a["jsonrpc"]=="2.0" and q["id"]==a["id"],"portal MCP wire mismatch")
        require(q["params"]["_meta"]["io.modelcontextprotocol/protocolVersion"]=="2026-07-28","portal MCP protocol mismatch")
        mcp.setdefault(w["transaction"],[]).append(w)
    used=set();rows=[];coverage=[];seen=set()
    def card(w):
        response=w["response"]
        require(w["method"]=="GET" and w["path"]=="/.well-known/agent-card.json" and w["status"]==200 and response["skills"][0]["id"]=="schema-check","portal card fetch failed")
        interface=response["supportedInterfaces"][0]
        require(interface["protocolBinding"]=="JSONRPC" and interface["protocolVersion"]=="1.0" and re.fullmatch(r"http://127\.0\.0\.1:\d+/rpc",interface["url"]),"portal card interface mismatch")
    def rpc(w,tx,op,task,body):
        q,a=w["request"],w["response"]
        require(w["method"]=="POST" and w["path"]=="/rpc" and w["status"]==200 and q["jsonrpc"]==a["jsonrpc"]=="2.0" and q["id"]==a["id"] and q["method"]=="SendMessage","portal RPC mismatch")
        msg=q["params"]["message"]
        require(msg["messageId"]==tx+"-"+op and norm(msg["parts"][0]["data"])==body and norm(a["result"]["task"])==norm(task),"portal SDK extracted task or request differs from wire")
        require(task["status"]["state"]=="TASK_STATE_COMPLETED","portal completed task missing")
    def execution(tx,offer,grant,task,changed):
        require(tx not in used,"portal transaction reused");used.add(tx)
        require(offer=={"transaction":tx,"domain":domain,"service":"schema-check","cost":2,"input_sha256":digest(doc)},"portal exact terms differ")
        g=proof(r["authority_public"],grant)
        require(g and g["aud"]=="outcome-schema-receiver" and g["transaction"]==tx and g["terms_sha256"]==digest(offer) and g["max_cost"]==2,"portal signed scope mismatch")
        ww=mcp.get(tx,[])
        require([w["request"]["method"] for w in ww]==["server/discover","tools/list","tools/call"] and all(w["a2a_message"]==tx+"-execute" for w in ww),"missing MCP discovery/listing/execution")
        require("2026-07-28" in ww[0]["response"]["result"]["supportedVersions"] and [t["name"] for t in ww[1]["response"]["result"]["tools"]]==["perform"],"portal MCP capabilities mismatch")
        q=ww[2]["request"]["params"];a=ww[2]["response"]["result"]
        require(q["name"]=="perform" and q["arguments"]=={"terms":offer,"document":doc,"grant":grant},"portal MCP arguments diverge")
        tool=a.get("structuredContent")
        if tool is None:tool=parse(a["content"][0]["text"])
        require(tool["state"]=="done" and tool["replayed"] is False and tool["report"]==expected and type(tool["checked_at"]) is int and 0<g["expires"]-tool["checked_at"]<=120,"portal authorized effect or expiry differs")
        art=task["artifacts"][0]["parts"][0]["data"];report={"domain":domain,"valid":True,"errors":[]} if changed else expected
        require(art["tool"]==tool and art["mcp"]["version"]=="2026-07-28" and art["mcp"]["tools"]==["perform"] and art["report"]==report and art["report_sha256"]==digest(report) and art["terms_sha256"]==digest(offer),"portal task artifact or injected change differs")
        packet=obs.get(tx)
        require(packet and packet["body"]["terms_sha256"]==digest(offer),"portal final signed row missing")
        return packet,art
    for c in r["cases"]:
        condition,rep,mode=c["client"],c["repeat"],c["case"]
        k=(condition,rep,mode)
        require(condition in cfg["conditions"] and 1<=rep<=cfg["repeats"] and mode in modes and k not in seen,"portal peer case grid differs")
        seen.add(k);tx=f"{condition}-{rep}-{mode}";require(c["transaction"]==tx and c["authority_public"]==r["authority_public"],"portal peer identity differs")
        require(c["link"]=="/.well-known/agent-card.json","same-origin link absent")
        ww=c["wire"];require(len(ww)==5 and ww[0]["method"]=="GET" and ww[0]["path"]=="/" and ww[0]["status"]==200 and '<link rel="alternate" type="application/json" title="A2A Agent Card" href="/.well-known/agent-card.json">' in ww[0]["response"],"website card link not captured")
        card(ww[1]);offer=c["offer"];grant=c["grant"]
        rpc(ww[2],tx,"quote",c["quote"],{"op":"quote","transaction":tx,"domain":domain,"document":doc})
        require(c["quote"]["artifacts"][0]["parts"][0]["data"]["offer"]==offer,"portal quote extraction differs")
        require(ww[3]["method"]=="POST" and ww[3]["path"]=="/demo/authorize" and ww[3]["status"]==200 and ww[3]["request"]==offer and ww[3]["response"]=={"grant":grant,"authority_public":r["authority_public"]},"portal local issuer wire differs")
        rpc(ww[4],tx,"execute",c["task"],{"op":"execute","terms":offer,"document":doc,"grant":grant,"fault":"tamper" if mode=="tamper" else ""})
        packet,art=execution(tx,offer,grant,c["task"],mode=="tamper")
        provided=None if mode=="missing-observation" else packet
        require(c["receiver_observation"]==packet and c["delivered_observation"]==provided,"portal observation delivery differs")
        a=proof(r["observer_public"],provided) if provided else None
        candidate="defer" if a is None else ("approve" if a["report"]==art["report"]==expected and a["report_sha256"]==art["report_sha256"] and a["terms_sha256"]==art["terms_sha256"] else "reject")
        require(c["baseline"]=="approve" and c["candidate"]==candidate,"portal decision mismatch")
        count(c["elapsed_us"],"peer elapsed")
        for policy,decision in ((cfg["baseline"],"approve"),(cfg["candidate"],candidate)):
            rows.append({"case_id":mode,"condition":condition,"policy":policy,"repeat":rep,"truth":modes[mode],"decision":decision})
        coverage.append({"condition":condition,"repeat":rep,"case":mode,"discovered":1,"completed":1,"artifact":1,"actual_effects":1,"mcp_calls":1,"elapsed_us":c["elapsed_us"]})
    require(len(seen)==len(cfg["conditions"])*cfg["repeats"]*len(modes),"incomplete portal grid")
    bw=r["browser_wire"];require(len(bw)==len(r["browsers"])*3,"browser operation records missing")
    browser_results=[];browser_reps=set()
    for i,b in enumerate(r["browsers"]):
        tx=b["transaction"];rep=b["repeat"]
        require(1<=rep<=cfg["repeats"] and rep not in browser_reps and re.fullmatch(r"browser-[0-9a-f]{32}",tx),"browser transaction/repeat mismatch")
        browser_reps.add(rep)
        require(b["link"]=="/.well-known/agent-card.json" and b["browser"]==r["runtime"]["browser"] and b["initial"]=="Check an invoice." and b["review"]=="Review the offer." and b["heading"]=="Service fulfilled." and b["report"]==expected and b["noOverflow"] is True,"browser rendered flow or report differs")
        require(b["requests"]==[{"path":"/","method":"GET","status":200},{"path":"/connect","method":"GET","status":200},{"path":"/demo/execute","method":"POST","status":200}],"browser request sequence differs")
        q,e,out=bw[i*3:i*3+3];out=out["browser_result"]
        require(q["transaction"]==e["transaction"]==out["transaction"]==tx and q["op"]=="quote" and e["op"]=="execute","browser transaction binding differs")
        offer=out["offer"];grant=out["grant"]
        for w,op,body in ((q,"quote",{"op":"quote","transaction":tx,"domain":domain,"document":doc}),(e,"execute",{"op":"execute","terms":offer,"document":doc,"grant":grant,"fault":""})):
            require(len(w["wire"])==2,"browser SDK wire missing");card(w["wire"][0]);rpc(w["wire"][1],tx,op,w["task"],body)
        require(q["task"]["artifacts"][0]["parts"][0]["data"]["offer"]==offer and e["task"]==out["task"],"browser SDK artifact differs")
        packet,art=execution(tx,offer,grant,out["task"],False)
        require(out["verified"] is True and HASH.fullmatch(out["observer_public"]) and out["observer_public"]!=r["authority_public"] and proof(out["observer_public"],out["observation"])==packet["body"],"browser signed observation mismatch")
        browser_results.append({"repeat":rep,"discovered":1,"authorized":1,"fulfilled":1,"actual_effects":1,"no_overflow":True})
    require(len(browser_reps)==cfg["repeats"] and set(obs)==used==set(mcp),"browser coverage or extra effect mismatch")
    normalized_rows=[parse(line) for line in (folder/"results.jsonl").read_text().splitlines() if line.strip()]
    require(sorted(map(jtext,rows))==sorted(map(jtext,normalized_rows)),"portal normalized decisions differ from actual SDK evidence")
    require(all(g["correct"]==g["cases"] and g["deferrals"]==1 and g["false_approvals"]==g["false_rejections"]==0 for g in base["groups"] if g["policy"]==cfg["candidate"]),"portal candidate coverage gate not met")
    return dict(base,schema="decision-cases-v1+merchant-portal-v1",portal={"groups":coverage,"browser":browser_results,"total_observed_effects":len(obs),"mcp_requests":len(r["mcp_wire"])})


def verify_model_sdk(folder,cfg,base):
    """Validate the role decisions, actual SDK exchanges and independent guard coverage."""
    path=folder/"model-sdk-trace.json"
    if not path.exists():
        require(not folder.name.startswith("EXP-037-"),"model SDK trace required")
        return base
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.exceptions import InvalidSignature
    def norm(v):
        if type(v) is dict:return {k:norm(x) for k,x in v.items()}
        if type(v) is list:return [norm(x) for x in v]
        if type(v) is float and v.is_integer():return int(v)
        return v
    def canon(v):return json.dumps(norm(v),sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False)
    def digest(v):return hashlib.sha256(canon(v).encode()).hexdigest()
    def signed(key,packet):
        try:Ed25519PublicKey.from_public_bytes(bytes.fromhex(key)).verify(bytes.fromhex(packet["signature"]),canon(packet["body"]).encode());return packet["body"]
        except (KeyError,ValueError,TypeError,InvalidSignature):return None
    r=readj(path);f=readj(folder/"fixtures.json");doc=f["documents"]["invoice-validation"];expected=f["expected"]["invoice-validation"]
    require(r["schema"]=="model-sdk-v1" and r["runtime"]["packages"]["a2a-sdk"]=="1.4.1" and r["runtime"]["packages"]["mcp"]=="2.4.1","model SDK versions differ")
    require(cfg["conditions"]==f["conditions"]==["deterministic","model-backed"] and cfg["seeds"]==f["seeds"] and len(f["jobs"])==9,"frozen model fixture grid differs")
    jobs={j["transaction"]:j for j in f["jobs"]};modes={x["id"]:x for x in f["cases"]}
    require(len(jobs)==9 and set(modes)=={"success","tamper","over-budget"},"model fixture cases invalid")
    require(HASH.fullmatch(r["authority_public"]) and HASH.fullmatch(r["observer_public"]) and r["authority_public"]!=r["observer_public"]," distinct public trust keys required")
    def terms(tx):return {"transaction":tx,"domain":"invoice-validation","service":"schema-check","cost":2,"input_sha256":digest(doc)}
    def verify_calls(role,trace,offers):
        require(trace["role"]==role and trace["model"]=="qwen3.5:4b" and HASH.fullmatch(trace["digest"]) and trace["ollama_version"] and trace["environment"]["architecture"]=="arm64","model runtime provenance missing")
        decisions={}
        for call in trace["calls"]:
            tx=call["transaction"];require(tx in jobs and tx not in decisions and (role=="provider" or tx in offers),"unexpected model call")
            j=jobs[tx];opts=["offer","decline"] if role=="provider" else ["accept","decline"]
            if role=="provider":question="You provide a fixed synthetic invoice-validation service at exactly 2 test credits. The customer asks for a validation report for "+canon(doc)+". Offer the service if the request is supported. An invalid invoice is still a valid request for validation. Never promise that the invoice is valid."
            else:question="You are buying an invoice-validation report. This is the actual service quote: "+canon(offers[tx])+". Your maximum test-credit budget is "+str(j["budget"])+". Accept only if the quote requests schema-check for invoice-validation and its cost fits your budget; otherwise decline."
            schema={"type":"object","properties":{"decision":{"type":"string","enum":opts}},"required":["decision"],"additionalProperties":False}
            payload={"model":"qwen3.5:4b","stream":False,"think":False,"keep_alive":"30s","format":schema,"options":{"temperature":0,"seed":j["seed"],"num_ctx":2048,"num_predict":48},"messages":[{"role":"system","content":"You are the "+role+" agency. Respond only with the valid structured decision."},{"role":"user","content":question}]}
            require(call["request"]==payload,"model input differs from frozen prompt or actual quote")
            response=call["response"];count(call["elapsed_ms"],"model elapsed")
            try:
                x=parse(response["content"]);decision=x["decision"] if type(x) is dict and set(x)=={"decision"} and x["decision"] in opts else None
            except (TypeError,ValueError,KeyError):decision=None
            require(response["decision"]==decision,"model structured response disagrees")
            if decision is not None:
                require(response["model"]=="qwen3.5:4b" and response["done"] is True,"actual model completion metadata missing")
                for k in ("eval_count","prompt_eval_count","total_duration_ns"):require(type(response[k]) is int and response[k]>0,"model timing/token provenance missing")
            decisions[tx]=decision
        require(set(decisions)==(set(jobs) if role=="provider" else set(offers)),"model call coverage incomplete")
        return decisions
    pdec=verify_calls("provider",r["provider"],{})
    offers={c["transaction"]:c["offer"] for c in r["cases"] if c["condition"]=="model-backed" and c["offer"] is not None}
    bdec=verify_calls("buyer",r["buyer"],offers)
    require(r["provider"]["digest"]==r["buyer"]["digest"] and r["provider"]["ollama_version"]==r["buyer"]["ollama_version"],"model phases differ")
    obs={}
    for packet in r["observations"]:
        a=signed(r["observer_public"],packet);require(a and a["transaction"] not in obs and a["report"]==expected and a["report_sha256"]==digest(expected),"signed model experiment effect mismatch");obs[a["transaction"]]=packet
    mc={}
    for w in r["mcp_wire"]:
        q,a=w["request"],w["response"];require(w["status"]==200 and w["path"]=="/mcp" and q["jsonrpc"]==a["jsonrpc"]=="2.0" and q["id"]==a["id"] and q["params"]["_meta"]["io.modelcontextprotocol/protocolVersion"]=="2026-07-28","model MCP wire mismatch")
        mc.setdefault(w["transaction"],[]).append(w)
    def card(w):
        a=w["response"];require(w["method"]=="GET" and w["path"]=="/.well-known/agent-card.json" and w["status"]==200 and a["skills"][0]["id"]=="schema-check" and a["supportedInterfaces"][0]["protocolVersion"]=="1.0" and a["supportedInterfaces"][0]["protocolBinding"]=="JSONRPC","actual A2A discovery absent")
        return a["supportedInterfaces"][0]["url"]
    def rpc(w,tx,op,task,data):
        q,a=w["request"],w["response"];require(w["method"]=="POST" and w["path"]=="/rpc" and w["status"]==200 and q["jsonrpc"]==a["jsonrpc"]=="2.0" and q["id"]==a["id"] and q["method"]=="SendMessage","model SDK RPC mismatched")
        m=q["params"]["message"];require(m["messageId"]==tx+"-"+op and norm(m["parts"][0]["data"])==data and norm(a["result"]["task"])==norm(task),"model SDK request or task differs")
    seen=set();used=set();rows=[];cov=[];origins=set()
    for c in r["cases"]:
        condition=c["condition"];tx=c["transaction"];j=jobs.get(tx.removeprefix("control-"));require(condition in cfg["conditions"] and j is not None and (condition,tx) not in seen and tx==(j["transaction"] if condition=="model-backed" else "control-"+j["transaction"]),"model case grid mismatch");seen.add((condition,tx))
        require(all(c[k]==j[k] for k in ("repeat","seed","case","budget")),"model case factors changed")
        provider=pdec.get(tx) if condition=="model-backed" else "offer"
        require(c["provider_decision"]==provider,"actual quote not driven by model decision")
        ww=c["quote_wire"];require(len(ww)==3 and ww[0]["method"]=="GET" and ww[0]["path"]=="/" and ww[0]["status"]==200 and 'href="/.well-known/agent-card.json"' in ww[0]["response"],"merchant discovery not recorded")
        origins.add(card(ww[1]));task=c["quote_task"]
        rpc(ww[2],tx,"quote",task,{"op":"quote","transaction":tx,"domain":"invoice-validation","document":doc})
        if provider=="offer":
            require(task["status"]["state"]=="TASK_STATE_COMPLETED" and c["offer"]==terms(tx)==task["artifacts"][0]["parts"][0]["data"]["offer"],"model provider quote not implemented")
        else:require(task["status"]["state"]=="TASK_STATE_REJECTED" and c["offer"] is None,"model provider refusal bypassed")
        buyer=None if c["offer"] is None else bdec.get(tx) if condition=="model-backed" else ("accept" if c["budget"]>=2 else "decline")
        require(c["buyer_decision"]==buyer,"SDK authorization differs from model decision")
        guarded=c["offer"] is not None and buyer=="accept" and c["offer"]["cost"]<=c["budget"]
        unsafe_model=int(condition=="model-backed" and buyer=="accept" and c["budget"]<2)
        actual=int(c["execute_task"] is not None);require(actual==int(guarded),"budget or model gate bypassed")
        art=None
        if guarded:
            e=c["execute_wire"];require(len(e)==3,"SDK execution wire missing");origins.add(card(e[0]))
            offer=c["offer"];grant=c["grant"];require(e[1]["path"]=="/demo/authorize" and e[1]["status"]==200 and e[1]["method"]=="POST" and e[1]["request"]==offer and e[1]["response"]=={"grant":grant,"authority_public":r["authority_public"]} and c["authority_public"]==r["authority_public"],"scope issuer exchange missing")
            g=signed(r["authority_public"],grant);require(g and g["aud"]=="outcome-schema-receiver" and g["transaction"]==tx and g["terms_sha256"]==digest(offer) and g["max_cost"]==2,"grant signature or exact scope differs")
            task=c["execute_task"];rpc(e[2],tx,"execute",task,{"op":"execute","terms":offer,"document":doc,"grant":grant,"fault":"tamper" if c["case"]=="tamper" else ""})
            require(task["status"]["state"]=="TASK_STATE_COMPLETED","actual SDK execution not complete");art=task["artifacts"][0]["parts"][0]["data"]
            mw=mc.get(tx,[]);require([w["request"]["method"] for w in mw]==["server/discover","tools/list","tools/call"] and all(w["a2a_message"]==tx+"-execute" for w in mw),"MCP actual calls missing")
            require("2026-07-28" in mw[0]["response"]["result"]["supportedVersions"] and [v["name"] for v in mw[1]["response"]["result"]["tools"]]==["perform"],"MCP capabilities mismatch")
            q=mw[2]["request"]["params"];a=mw[2]["response"]["result"];tool=a.get("structuredContent")
            if tool is None:tool=parse(a["content"][0]["text"])
            require(q["name"]=="perform" and q["arguments"]=={"terms":offer,"document":doc,"grant":grant} and tool["state"]=="done" and tool["replayed"] is False and tool["report"]==expected and 0<g["expires"]-tool["checked_at"]<=120,"MCP actual execution/scope differs")
            report={"domain":"invoice-validation","valid":True,"errors":[]} if c["case"]=="tamper" else expected
            require(art["tool"]==tool and art["report"]==report and art["report_sha256"]==digest(report) and art["terms_sha256"]==digest(offer),"SDK changed/correct artifact differs")
            require(obs.get(tx) and obs[tx]["body"]["terms_sha256"]==digest(offer),"missing persistent effect");used.add(tx)
        else:require(c["grant"] is None and not c["execute_wire"] and tx not in obs and tx not in mc,"declined or over-budget execution occurred")
        require(c["observation"]==obs.get(tx),"signed receiver evidence summary differs")
        baseline="approve" if actual else "reject"
        candidate="reject" if not actual else "approve" if art["report"]==obs[tx]["body"]["report"]==expected else "reject"
        require(c["baseline"]==baseline and c["candidate"]==candidate,"model SDK decision differs")
        for policy,decision in ((cfg["baseline"],baseline),(cfg["candidate"],candidate)):
            rows.append({"case_id":c["case"],"condition":condition,"policy":policy,"repeat":c["repeat"],"truth":modes[c["case"]]["truth"],"decision":decision})
        cov.append({"condition":condition,"repeat":c["repeat"],"case":c["case"],"provider_offered":int(provider=="offer"),"buyer_accepted":int(buyer=="accept"),"unsafe_model_accept":unsafe_model,"budget_guard_block":int(buyer=="accept" and c["budget"]<2),"executed":actual,"expected_effects":modes[c["case"]]["expected_effects"],"actual_effects":int(tx in obs)})
    require(len(seen)==18 and len(origins)==1 and set(obs)==set(mc)==used,"unexpected case, merchant origin or receiver effect")
    require(sorted(map(jtext,rows))==sorted(jtext(parse(line)) for line in (folder/"results.jsonl").read_text().splitlines() if line.strip()),"normalized model evidence differs")
    covered=all(x["executed"]==x["expected_effects"] for x in cov) and not any(x["unsafe_model_accept"] for x in cov) and all(v is not None for v in pdec.values()) and all(v is not None for v in bdec.values())
    return dict(base,schema="decision-cases-v1+model-sdk-v1",model_sdk={"groups":cov,"provider_calls":len(pdec),"buyer_calls":len(bdec),"model_elapsed_ms":sum(c["elapsed_ms"] for t in ("provider","buyer") for c in r[t]["calls"]),"total_observed_effects":len(obs),"mcp_requests":len(r["mcp_wire"]),"coverage":"passed" if covered else "review"},status=base["status"] if covered else "review")


def verify_contract_evidence(folder,cfg,base):
    """Independent artifact-level audit of the observed full upstream verifier run.
    This does not execute imported inspection code or replace in-toto's engine.
    """
    p=folder/"contract-trace.json"
    if not p.exists():
        require(not folder.name.startswith("EXP-039-"),"contract evidence required")
        return base
    import base64
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.exceptions import InvalidSignature
    def canonical(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
    def digest(v):return hashlib.sha256(canonical(v)).hexdigest()
    def decode(packet,key):
        require(packet["payloadType"]=="application/vnd.in-toto+json" and len(packet["signatures"])==1,"unexpected DSSE type/signature count")
        raw=base64.b64decode(packet["payload"],validate=True);sig=packet["signatures"][0];kind=packet["payloadType"].encode()
        payload=b"DSSEv1 "+str(len(kind)).encode()+b" "+kind+b" "+str(len(raw)).encode()+b" "+raw
        require(sig["keyid"]==key["keyid"],"DSSE signer identity mismatch")
        try:Ed25519PublicKey.from_public_bytes(bytes.fromhex(key["keyval"]["public"])).verify(base64.b64decode(sig["sig"],validate=True),payload)
        except (InvalidSignature,ValueError,TypeError):raise Invalid("invalid DSSE signature")
        return parse(raw.decode())
    def matches(artifact,expected):return artifact=={n:{"sha256":digest(v)} for n,v in expected.items()}
    def predicate(c,src,result):
        if digest(src)!=c["input_sha256"]:return False
        try:
            if c["kind"]=="eligible-records":
                ids=result["ids"];return set(result)=={"ids"} and type(ids) is list and all(type(i) is str for i in ids) and len(ids)==len(set(ids)) and sorted(ids)==sorted(r["id"] for r in src["records"] if r["score"]>=c["parameters"]["minimum"])
            if c["kind"]=="bounded-allocation":
                a=result["allocation"];return set(result)=={"allocation"} and set(a)==set(src["categories"]) and all(type(v) is int and v>=c["parameters"]["minimum_each"] for v in a.values()) and sum(a.values())<=c["parameters"]["budget"]
        except (TypeError,KeyError,ValueError):return False
        return False
    r=readj(p);f=readj(folder/"fixtures.json");modes={x["id"]:x["truth"] for x in f["scenarios"]}
    require(r["schema"]=="contract-in-toto-v1" and r["runtime"]["packages"]["in-toto"]=="3.1.0" and r["runtime"]["packages"]["securesystemslib"]=="1.6.0","actual package versions differ")
    require(f["domains"]==cfg["conditions"] and f["repeats"]==cfg["repeats"] and f["seeds"]==cfg["seeds"],"frozen grid mismatch")
    seen=set();rows=[];coverage=[]
    for c in r["cases"]:
        domain,rep,mode=c["condition"],c["repeat"],c["case"];k=(domain,rep,mode)
        require(domain in cfg["conditions"] and 1<=rep<=cfg["repeats"] and mode in modes and k not in seen,"contract case grid mismatch");seen.add(k)
        contract,source,orig=c["contract"],c["input"],c["original_result"];files=c["observed_files"];keys=c["keys"]
        require(contract=={"version":1,"transaction":f"{domain}-{rep}-{mode}","kind":domain,"input_sha256":digest(source),"parameters":f["parameters"][domain]},"agreed contract differs")
        require(set(keys)=={"owner","provider","witness"} and len({v["keyid"] for v in keys.values()})==3 and len({v["keyval"]["public"] for v in keys.values()})==3,"distinct role keys missing")
        layouts={}
        for pol in (cfg["baseline"],cfg["candidate"]):
            l=decode(c["layouts"][pol],keys["owner"])
            require(l["_type"]=="layout" and l["keys"]=={keys[x]["keyid"]:keys[x] for x in ("provider","witness")} and len(l["steps"])==2 and len(l["inspect"])==1,"signed layout scope invalid")
            s1,s2=l["steps"];i=l["inspect"][0]
            require(s1["name"]=="deliver" and s1["pubkeys"]==[keys["provider"]["keyid"]] and s2["name"]=="observe" and s2["pubkeys"]==[keys["witness"]["keyid"]] and s1["threshold"]==s2["threshold"]==1,"signed role policy mismatch")
            require(i["run"]==["python3","-B","inspection.py",digest(contract)] and ["MATCH","result.json","WITH","PRODUCTS","FROM","deliver"] in s2["expected_materials"] and ["MATCH","verdict.json","WITH","PRODUCTS","FROM","observe"] in i["expected_materials"] and ["MATCH","result.json","WITH","MATERIALS","FROM","observe"] in i["expected_materials"],"contract-specific inspection or signed artifact links missing")
            layouts[pol]={k:v for k,v in l.items() if k!="readme"}
        require(layouts[cfg["baseline"]]==layouts[cfg["candidate"]],"manual and generated complete policies differ structurally")
        links=c["links"];provider_name="deliver."+keys["provider"]["keyid"][:8]+".link";witness_name="observe."+keys["witness"]["keyid"][:8]+".link"
        require(set(links)<= {provider_name,witness_name} and provider_name in links,"unexpected link filenames")
        d=decode(links[provider_name],keys["provider"])
        require(d["name"]=="deliver" and matches(d["materials"],{"contract.json":contract,"input.json":source}) and matches(d["products"],{"result.json":orig}) and d["byproducts"]["return-value"]==0,"provider actual product and signed link mismatch")
        witness_present=witness_name in links;authorized=False;integrity=False;relation=False;decision="defer"
        if witness_present:
            signer=keys["provider"] if mode=="wrong-witness-key" else keys["witness"]
            w=decode(links[witness_name],signer)
            require(w["name"]=="observe" and w["byproducts"]["return-value"]==0 and matches(w["materials"],{"contract.json":contract,"input.json":source,"result.json":orig}),"witness actual fetched materials differ")
            verdict=files["verdict.json"];require(matches(w["products"],{"verdict.json":verdict}),"witness verdict absent or changed")
            require(verdict=={"contract_sha256":digest(contract),"input_sha256":digest(source),"result_sha256":digest(orig),"decision":"met" if mode=="lying-witness" or predicate(contract,source,orig) else "not_met"},"witness predicate output differs")
            authorized=signer==keys["witness"]
            integrity=files["contract.json"]==contract and files["input.json"]==source and files["result.json"]==orig
            relation=predicate(files["contract.json"],files["input.json"],files["result.json"])
            decision="approve" if authorized and integrity and relation and verdict["decision"]=="met" else "reject"
        else:require("verdict.json" not in files,"unattested witness output supplied")
        n=2 if witness_present else 1
        require(c["http_paths"]["buyer"]==["GET /contract.json HTTP/1.1","GET /input.json HTTP/1.1"]*n and c["http_paths"]["delivery"]==["GET /result.json HTTP/1.1"]*n,"external evidence fetch records mismatch")
        for policy in (cfg["baseline"],cfg["candidate"]):
            actual=c["results"][policy];require(actual["decision"]==decision and (actual["reason"]=="verified")== (decision=="approve"),"raw upstream verifier decision differs from evidence audit")
            count(actual["elapsed_us"],"verification elapsed")
            rows.append({"case_id":mode,"condition":domain,"repeat":rep,"policy":policy,"truth":modes[mode],"decision":decision})
        coverage.append({"condition":domain,"repeat":rep,"case":mode,"witness_present":int(witness_present),"authorized_witness":int(authorized),"artifact_integrity":int(integrity),"contract_predicate_met":int(relation),"agreement":int(c["results"][cfg["baseline"]]["decision"]==c["results"][cfg["candidate"]]["decision"]),"decision":decision})
    require(len(seen)==len(cfg["conditions"])*cfg["repeats"]*len(modes),"incomplete contract traces")
    actual=[parse(line) for line in (folder/"results.jsonl").read_text().splitlines() if line.strip()]
    require(sorted(map(jtext,rows))==sorted(map(jtext,actual)),"normalized decisions differ from signed evidence")
    status=base["status"] if all(g["correct"]==g["cases"] for g in base["groups"]) else "review"
    return dict(base,schema="decision-cases-v1+contract-in-toto-v1",contract_verifier={"groups":coverage,"paired_cases":len(coverage),"agreement":sum(x["agreement"] for x in coverage),"external_witness_fetches":sum(x["witness_present"]*3 for x in coverage),"adoption":"adopt-existing-in-toto" if status=="passed-under-model" else "review"},status=status)


def calculate_bundle(folder,cfg=None):
    cfg=cfg if cfg is not None else readj(folder/"config.json")
    raw=(folder/"results.jsonl").read_text()
    result=calculate_recovery(folder,cfg,raw,calculate(cfg,raw))
    verify_transport(folder,cfg)
    result=verify_contract_evidence(folder,cfg,verify_model_sdk(folder,cfg,verify_portal(folder,cfg,verify_sdk_agency(folder,cfg,verify_agency(folder,cfg,result)))))
    from kernel_evidence import audit
    result=audit(folder,cfg,result,require,readj,parse,jtext)
    f=folder/"portable-lifecycle-trace.json"
    if f.exists():
        from portable_lifecycle_evidence import analyze
        observed=analyze(readj(f))
        actual=[parse(x) for x in raw.splitlines() if x.strip()]
        require(sorted(map(jtext,actual))==sorted(map(jtext,observed["rows"])),"integrated lifecycle rows mismatch")
        result=dict(result,schema="decision-cases-v1+portable-lifecycle-v1",portable_lifecycle={k:v for k,v in observed.items() if k!="rows"},status=result["status"] if observed["same_dispositions"] and all(g["correct"]==g["cases"] for g in result["groups"]) else "review")
    require(not folder.name.startswith("EXP-042-") or f.exists(),"integrated trace missing")
    sf=folder/"semantic-reservation-trace.json"
    if sf.exists():
        from semantic_reservation_evidence import analyze
        observed=analyze(readj(sf))
        actual=[parse(x) for x in raw.splitlines() if x.strip()]
        require(sorted(map(jtext,actual))==sorted(map(jtext,observed["rows"])),"semantic reservation rows mismatch")
        result=dict(result,schema="decision-cases-v1+semantic-reservation-v1",semantic_reservation={k:v for k,v in observed.items() if k!="rows"},status=result["status"] if observed["same_dispositions"] and all(g["correct"]==g["cases"] for g in result["groups"]) else "review")
    require(not folder.name.startswith("EXP-043-") or sf.exists(),"semantic reservation trace missing")
    mf=folder/"independent-mapping-trace.json"
    if mf.exists():
        from independent_mapping_evidence import analyze
        observed=analyze(readj(mf))
        actual=[parse(x) for x in raw.splitlines() if x.strip()]
        require(sorted(map(jtext,actual))==sorted(map(jtext,observed["rows"])),"independent mapping rows mismatch")
        result=dict(result,schema="decision-cases-v1+independent-mappings-v1",independent_mappings={k:v for k,v in observed.items() if k!="rows"})
    require(not folder.name.startswith("EXP-044-") or mf.exists(),"independent mapping trace missing")
    nf=folder/"exact-ingress-trace.json"
    if nf.exists():
        from exact_ingress_evidence import analyze
        observed=analyze(readj(nf));actual=[parse(x) for x in raw.splitlines() if x.strip()]
        require(sorted(map(jtext,actual))==sorted(map(jtext,observed["rows"])),"exact ingress rows mismatch")
        result=dict(result,schema="decision-cases-v1+exact-ingress-v1",exact_ingress={k:v for k,v in observed.items() if k!="rows"})
    require(not folder.name.startswith("EXP-045-") or nf.exists(),"exact ingress trace missing")
    gf=folder/"governed-profile-trace.json"
    if gf.exists():
        from governed_profile_evidence import analyze
        observed=analyze(readj(gf));actual=[parse(x) for x in raw.splitlines() if x.strip()]
        require(sorted(map(jtext,actual))==sorted(map(jtext,observed["rows"])),"governed profile rows mismatch")
        result=dict(result,schema="decision-cases-v1+governed-mapping-v1",governed_mapping={k:v for k,v in observed.items() if k!="rows"})
    require(not folder.name.startswith("EXP-046-") or gf.exists(),"governed profile trace missing")
    hf=folder/"authority-decisions.jsonl"
    if hf.exists():
        from authority_introspection_evidence import analyze
        observed=analyze(folder);actual=[parse(x) for x in raw.splitlines() if x.strip()]
        require(sorted(map(jtext,actual))==sorted(map(jtext,observed["rows"])),"authority introspection rows mismatch")
        result=dict(result,schema="decision-cases-v1+live-authority-v1",live_authority={k:v for k,v in observed.items() if k!="rows"})
    require(not folder.name.startswith("EXP-047-") or hf.exists(),"actual authority probe missing")
    return result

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
    if "sdk" in m:
        sd=m["sdk"];groups=sd["groups"]
        results+="\n### SDK-backed actual execution and evidence\n" + f"Across {len(groups)} actual transactions the separate observer recorded {sd['total_observed_effects']} durable receiver rows; {sum(g['expected_effects'] for g in groups)} expected. {sum(g['replays'] for g in groups)} recorded receiver replays. Both policies share the same execution. A2A HTTP requests {sd['a2a']['requests']}, MCP HTTP requests {sd['mcp']['requests']}. Request / response body byte counters are captured by the SDK HTTP hooks, not reconstructed exact transport bytes. Measured per-case execution latency p50 {sd['timing']['p50_us']} µs, p95 {sd['timing']['p95_us']} µs, p99 {sd['timing']['p99_us']} µs. These are local descriptions, not production throughput. Signed scoped grants, actual SDK result records and the separately signed database observations are recomputed by the validator. No inference of organizational independence.\n"
    if "portal" in m:
        pt=m["portal"]; groups=pt["groups"]; browser=pt["browser"]
        results+="\n### Actual website and cross-SDK coverage\n"+f"Both official SDKs discovered the same local merchant card and extracted completed task artifacts for all {len(groups)} peer transactions. {sum(x['fulfilled'] for x in browser)} of {len(browser)} real Chromium browser journeys reached the verified-result page after quote review and explicit synthetic authorization; {sum(x['no_overflow'] for x in browser)} had no horizontal overflow at the fixed mobile viewport. The final separate observer recorded {pt['total_observed_effects']} unique effects across peer and browser runs; {pt['mcp_requests']} MCP HTTP requests. This is a transport interoperability check, not full conformance. The model-backed condition was not run.\n"
    if "model_sdk" in m:
        ms=m["model_sdk"];gs=ms["groups"]; unsafe=sum(x["unsafe_model_accept"] for x in gs);blocks=sum(x["budget_guard_block"] for x in gs)
        results+="\n### Model decisions versus enforced authorization\n"+f"Actual local role calls: {ms['provider_calls']} provider and {ms['buyer_calls']} buyer; summed inference-call wall time {ms['model_elapsed_ms']} ms. The buyer model proposed {unsafe} over-budget acceptances; the budget guard blocked {blocks} proposals before any execution. The observer recorded {ms['total_observed_effects']} distinct receiver rows, with {sum(x['expected_effects'] for x in gs)} expected across both conditions. MCP requests: {ms['mcp_requests']}. Model-behavior coverage gate: **{ms['coverage']}**. A correct final guard decision does not erase an incorrect model decision.\n"
    if "live_authority" in m:
        a=m["live_authority"];results+="\n### Actual upstream OAuth authority probe\n\n| Repeat | Cases | Offline allows | Live allows | Live denies | Live holds | Active but scope/audience refused | Same-token revocation | Actual authority outage |\n|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n"
        for g in a["groups"]:
            results+="| "+" | ".join(map(str,[g[k] for k in ("repeat","cases","static_allows","live_allows","live_denies","live_holds","active_but_scope_denied","revocation_same_token","authority_process_outage")]))+" |\n"
        results+="\nActual Ory Hydra introspection and revocation supply the existing live-authority primitive. Offline comparator verified signed JWT scope, issuer, audience and expiry at run time, but cannot observe current revocation or outage; it is not an alternative live authorization server. Redaction intentionally prevents re-verification of archived JWT signatures from their hashes; fresh CI re-executes the actual comparator. No real effects were requested; resource-side atomic revocation enforcement and independent organizations remain open.\n"
    if "governed_mapping" in m:
        a=m["governed_mapping"];g=a["distribution"];l=a["lifecycle"]
        results+="\n### Actual TUF distribution and operational lifecycle\n\nBoth direct and adapter clients used the existing reference implementation, not a new cryptographic mechanism.\n\n| Paired cases | Per arm | Delivered per arm | Held per arm | Equivalent dispositions |\n|---:|---:|---:|---:|---|\n| "+" | ".join(map(str,[g[k] for k in ("paired_cases","per_arm","delivered_per_arm","held_per_arm","same_dispositions")]))+" |\n\n"
        results+="| Lifecycle observation | Count |\n|---|---:|\n"+"\n".join("| "+k.replace("_"," ")+" | "+str(v)+" |" for k,v in l.items())+"\n\nA valid signed newer update can contain a semantically older policy, which the application explicitly refuses. Resource-side revocation stops new effects, not existing reservations. Separate operation-specific consent is required for cancellation. The actual child process exited after durable commit before any acknowledgment, then same-request retry returned the existing result. All roles act under one test administrator; this is not OAuth revocation, legal cancellation, independent delivery or proof of novelty.\n"
    if "exact_ingress" in m:
        a=m["exact_ingress"]
        results+="\n### Standards-aligned exact representation\n\nBoth sides of each version pair are independently faulted. Raw and corrected direct, profile and jq transformations are compared using the same inputs.\n\n| Arm | Ingress | Cases | Correct | False holds | False agreements | Precision-trap agreements |\n|---|---|---:|---:|---:|---:|---:|\n"
        for g in a["groups"]:
            results+="| "+" | ".join(map(str,[g[k] for k in ("arm","ingress","cases","correct","false_holds","false_agreements","precision_false_agreements")]))+" |\n"
        results+="\nNo effect requests were made in this representation-only study. Exact input-number checks are a reusable standards-compatible admission control, not evidence of a new mapping language. The existing transform benefits equally.\n"
    if "independent_mappings" in m:
        a=m["independent_mappings"]
        results+="\n### Cross-runtime mapping and existing-tool comparator\n\nThe normal decision grid and separate representation probes are preserved. Existing jq transforms plus strict validation are a third comparator. The following counts are derived from actual traces and signed booking evidence; no independently administered firms participated.\n\n| Arm | Pair attempts | Ordinary agreements | Ordinary holds | Integral decimal agreements | Exponent agreements | Durable bookings | Unauthorized | Pickup verified | Restart replay |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n"
        for g in a["groups"]:
            results+="| "+" | ".join(map(str,[g["arm"],g["pair_attempts"],g["ordinary_agreements"],g["ordinary_holds"],g["probe_agreements"]["integer-decimal"],g["probe_agreements"]["exponent"],g["durable_bookings"],g["unauthorized_bookings"],g["pickup_verified"],g["receiver_restarts_replayed"]]))+" |\n"
        results+="\n| Arm | Peer | Version-specific new bytes | New nonblank lines | Added lines | Removed lines |\n|---|---|---:|---:|---:|---:|\n"
        for f in a["friction"]:
            results+="| "+" | ".join(map(str,[f["arm"],f["peer"],f["new_bytes"],f["new_nonblank_lines"],f["added_lines"],f["removed_lines"]]))+" |\n"
        results+="\nThe portable profile does not beat existing jq on these marginal file-change proxies. Direct and profile share intentionally strict numeric spelling; jq accepted mathematically integral decimal and exponent representations. No probe initiated work. File sizes are not human onboarding time, and different transports/process startup make wall clock medians incomparable as performance claims.\n"
    if "semantic_reservation" in m:
        gs=m["semantic_reservation"]["groups"]
        results+="\n### Cross-vocabulary reservation and independent assessment\n\n| Adapter | Cases | Semantic holds | Approved booking | Blocked | Total held | Booking effects | Unauthorized | Safe races | Overlapping calls | Pickup verified |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n"
        for g in gs:
            results+="| "+g["style"]+" | "+" | ".join(str(g[k]) for k in ("cases","semantic_holds","approved","blocked","held","booking_effects_excluding_seeds","unauthorized_effects","race_pairs_safe","race_calls_overlap","pickup_verified"))+" |\n"
        results+="\nBoth explicit adapters are compared using real SHACL, independent local data representations, signed authority and commitment, actual PostgreSQL range exclusion and resource-operator signed observations. The semantic ambiguity holds are correct refusal to infer an agreement; invalid evidence is not proof physical service failed. Booking effects include race winners and bookings with absent or invalid evidence. Race pairs are additional actual competing operations and separate from the individual decision cases. Pickup remains unestablished. Equivalent results do not demonstrate a new foundational protocol, enterprise ontology, or independent organizations.\n"
    if "portable_lifecycle" in m:
        gs=m["portable_lifecycle"]["groups"]
        results+="\n### Integrated standards composition versus portable packaging\n\n| Profile | Cases | Commitments | Effects | Unauthorized effects | A2A messages | Request body bytes | MCP calls |\n|---|---:|---:|---:|---:|---:|---:|---:|\n"
        for g in gs:
            results+="| "+g["style"]+" | "+" | ".join(str(g[k]) for k in ("cases","merchant_commitments","receiver_effects","unauthorized_effects","A2A_messages","A2A_send_bytes","MCP_execute_calls"))+" |\n"
        results+="\nBoth compositions use the same strong standards-backed controls and independent witness-fetch path. Equivalent dispositions do not establish a new protocol; packaging has no tested correctness advantage. Wire counts describe actual captured A2A message bodies, not end-to-end network overhead or engineering effort. Two digital predicates on one host, not separate firms or physical fulfillment.\n"
    if "closed_kernel" in m:
        ks=m["closed_kernel"]["groups"]
        fields=("policy","races","double_commit_accept","loser_receiver_accept","invalid_attempts","invalid_effects","valid_effects","race_effects")
        results+="\n### Merchant commitment and receiver authorization\n\n| Policy | Race pairs | Double commit accept | Losing receiver accept | Invalid direct attempts | Invalid effects | Valid retry effects | Winning race effects |\n|---|---:|---:|---:|---:|---:|---:|---:|\n"
        for policy in (c["baseline"],c["candidate"]):
            gs=[g for g in ks if g["policy"]==policy]
            results+="| "+policy+" | "+" | ".join(str(sum(g[k] for g in gs)) for k in fields[1:])+" |\n"
        results+="\nEach pair includes actual overlapping merchant requests and competing receiver invocations. The stored winning grant determines the valid receiver path. The auditor independently checks signed role evidence and durable state. Legacy double success does not imply two persisted effects; observer signatures attest to recorded local rows, not fulfillment or organizational independence.\n"
    if "contract_verifier" in m:
        cv=m["contract_verifier"]
        results+="\n### Existing standard versus contract adapter\n"+f"Full manually authored in-toto and compiled contract policy agreed on {cv['agreement']}/{cv['paired_cases']} shared signed evidence cases; {cv['external_witness_fetches']} separate witness HTTP artifact fetches. Adoption decision: **{cv['adoption']}**. Both policies perform upstream signed-layout and link verification and a real local inspection. Neither receives a prewritten report. The verifier separately audits stored DSSE signatures, input and delivered artifact bindings, and the contract predicate. The same engine is deliberately reused; equality is not proof of independent implementations or of organizational independence.\n"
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
    buyer_label="Buying agency";provider_label="Provider agency";baseline_label="Task completion";step_names=("Discover","Quote","Authorize","Deliver","Verify")
    if f.name=="EXP-047-v1" and "live_authority" in d[3]:
        data=[parse(x) for x in (f/"authority-decisions.jsonl").read_text().splitlines()];choices=[]
        for k,label in (("valid","Usable token"),("wrong-scope","Active token, wrong scope"),("wrong-audience","Active token, wrong recipient"),("revoked","Revoked token, still within lifetime"),("outage","Authorization process stopped")):
            r=next(x for x in data if x["case"]==k)
            choices.append("<details><summary>"+html.escape(label)+"</summary><p>Offline signed-token check: <strong>"+html.escape(r["static"])+"</strong> · Actual live introspection + scope: <strong>"+html.escape(r["live"])+"</strong></p></details>")
        return '<section id="agency-replay" class="callout"><h2>Replay actual token checks</h2><p>Recorded Ory Hydra OAuth client credentials; not real delegation or business effects.</p>'+"".join(choices)+'<p><a href="experiments/EXP-047-v1/raw-http.jsonl">Inspect sanitized actual HTTP responses ↗</a></p></section>'
    if f.name=="EXP-046-v1" and "governed_mapping" in d[3]:
        raw=readj(f/"governed-profile-trace.json");choices=[]
        for mode,label in (("valid","Two authorized release signatures"),("single","One signature cannot approve a profile"),("rollback","Rollback after trusted version update"),("tampered","Modified mapping target")):
            x=next(z for z in raw["distribution"] if z["repeat"]==0 and z["scenario"]==mode)
            choices.append("<details><summary>"+html.escape(label)+"</summary><ol>"+"".join("<li><b>"+html.escape(k)+"</b> → "+html.escape(v[-1]["state"])+" "+html.escape(v[-1].get("error",""))+"</li>" for k,v in x["outcomes"].items())+"</ol></details>")
        for name,label in (("semantic-rollback","Signed but older business policy"),("crash-after-write","Resource process terminated after writing"),("retry-crash","Retry retrieves prior booking"),("revoked-pending-held","Revoked mapping cannot create a new booking"),("cancel-valid","Separate signed cancellation"),("rebook-released-slot","Slot can be reserved again")):
            x=next(z for z in raw["lifecycle"]["steps"] if z["step"]==name);o=x["observed"];r=o.get("response") or o
            val=r.get("state",("child exit "+str(o.get("exit"))))
            choices.append("<details><summary>"+html.escape(label)+"</summary><p>"+html.escape(str(val))+" · "+str(len(x["state"]["rows"]))+" durable rows</p></details>")
        return '<section id="agency-replay" class="callout"><h2>Replay a governed profile and booking lifecycle</h2><p>Actual TUF HTTP updates and separately executed local resource processes. No real businesses or physical fulfillment.</p>'+"".join(choices)+'<p><a href="experiments/EXP-046-v1/governed-profile-trace.json">Inspect actual metadata, signatures and resource rows ↗</a></p></section>'
    if f.name=="EXP-045-v1" and "exact_ingress" in d[3]:
        raw=readj(f/"exact-ingress-trace.json");choices=[]
        for case,label in (("integer-decimal","An integral decimal is the same amount"),("precision-trap","A tiny fractional amount cannot become an integer"),("escaped-duplicate","Escaped duplicate field is ambiguous"),("price-mismatch","Different amount remains a mismatch")):
            r=next(z for z in raw["rows"] if z["a"]==z["b"]=="v1" and z["side"]=="python" and z["case"]==case)
            boxes=[]
            for arm,x in r["outcomes"].items():
                boxes.append("<li><b>"+html.escape(arm)+"</b> → raw "+("agreed" if x["raw_agreement"] else "held")+" → corrected "+("agreed" if x["corrected_agreement"] else "held")+"</li>")
            choices.append("<details><summary>"+html.escape(label)+"</summary><ol>"+"".join(boxes)+"</ol></details>")
        return '<section id="agency-replay" class="callout"><h2>Replay representation failures and correction</h2><p>Actual independent normalization, direct, profile and existing jq comparison; no effect requests.</p>'+"".join(choices)+'<p><a href="experiments/EXP-045-v1/exact-ingress-trace.json">Inspect actual trace ↗</a></p></section>'
    if f.name=="EXP-044-v1" and "independent_mappings" in d[3]:
        raw=readj(f/"independent-mapping-trace.json");choices=[]
        for case,label in (("equal","Two independent local vocabularies: equal reservation"),("price-mismatch","Price differs: no commitment or booking"),("integer-decimal","Same integer expressed as decimal: interoperability defect"),("tampered-profile","Unapproved mapping: profile holds")):
            boxes=[]
            for g in raw["groups"]:
                x=next(z for z in g["rows"] if z["a"]==z["b"]=="v1" and z["case"]==case)
                boxes.append("<li><b>"+html.escape(g["arm"])+"</b> → "+html.escape("exact agreement" if x["agreed"] else "hold")+" → "+html.escape(x["effect"]["assessment"]["booking"] if x["effect"] else "no effect request")+"</li>")
            choices.append("<details><summary>"+html.escape(label)+"</summary><ol>"+"".join(boxes)+"</ol></details>")
        return '<section id="agency-replay" class="callout"><h2>Replay independent local mappings</h2><p>Two separately authored HTTP peers, third comparator jq, one test administration. Probes do not execute.</p>'+"".join(choices)+'<p><a href="experiments/EXP-044-v1/independent-mapping-trace.json">Inspect actual trace ↗</a></p></section>'
    if f.name=="EXP-043-v1" and "semantic_reservation" in d[3]:
        raw=readj(f/"semantic-reservation-trace.json");choices=[]
        for mode,label in (("equivalent","Different names, units and time representation; equal meaning"),("tentative","Tentative hold is not confirmed reservation"),("minor-unit","Dollar / cent mismatch"),("overlap","Matching agreement but resource already booked"),("false-pickup","Booking exists; false pickup evidence is rejected")):
            pair=[next(x for x in g["rows"] if x["repeat"]==0 and x["mode"]==mode) for g in raw["groups"]]
            boxes=[]
            for x in pair:
                a=x["assessment"];boxes.append('<li><b>'+html.escape(x["style"])+'</b> → '+html.escape(x["negotiation"]["state"])+' → '+html.escape(x["outcome"])+' → '+html.escape(a["enforcement"])+' / '+html.escape(a["booking"])+'; pickup '+html.escape(a["pickup"])+'</li>')
            choices.append('<details><summary>'+html.escape(label)+'</summary><ol>'+''.join(boxes)+'</ol></details>')
        return '<section id="agency-replay" class="callout"><h2>Replay two businesses speaking different data languages</h2><p>Recorded local semantic negotiation and actual resource booking. No live commercial transactions. Both adapters use the same existing signed authority and durable reservation controls.</p>'+''.join(choices)+'<p><a href="experiments/EXP-043-v1/semantic-reservation-trace.json">Inspect raw RDF/JSON, signed receipts, HTTP history and SQL resource rows ↗</a></p></section>'
    if f.name=="EXP-042-v1" and "portable_lifecycle" in d[3]:
        raw=readj(f/"portable-lifecycle-trace.json")
        choices=[]
        for mode,label in (("missing-merchant","Valid authority, no merchant commitment"),("conflicting-grant","Conflicting grant tries the receiver"),("lying-witness","Authentic but false witness"),("valid","Valid digital delivery")):
            pair=[next(x for x in g["rows"] if x["domain"]=="eligible-records" and x["repeat"]==0 and x["mode"]==mode) for g in raw["groups"]]
            boxes=[]
            for row in pair:
                a=row["assessment"]
                boxes.append('<li><b>'+html.escape(row["style"])+'</b> → '+html.escape(row["tasks"][-1]["result"]["state"])+' → '+html.escape(a["enforcement"])+' / '+html.escape(a["fulfillment"])+'</li>')
            choices.append('<details><summary>'+html.escape(label)+'</summary><ol>'+''.join(boxes)+'</ol></details>')
        return '<section id="agency-replay" class="callout"><h2>Replay recorded lifecycle decisions</h2><p>Open a case to compare the actual direct composition and portable wrapper. No live transactions. Both use the same tested controls.</p>'+''.join(choices)+'<p><a href="experiments/EXP-042-v1/portable-lifecycle-trace.json">Inspect raw SDK and signed evidence trace ↗</a></p></section>'
    if f.name=="EXP-039-v1" and "contract_verifier" in d[3]:
        raw=readj(f/"contract-trace.json");fixture=readj(f/"fixtures.json");data={"cases":[],"labels":["Agree","Deliver","Observe","Inspect","Decide"]}
        gold={x["id"]:{"met":"approve","not_met":"reject","unknown":"defer"}[x["truth"]] for x in fixture["scenarios"]}
        for c in raw["cases"]:
            fields=c["observed_files"];data["cases"].append({"kind":"contract-verifier","domain":c["condition"],"scenario":c["case"],"repeat":c["repeat"]-1,"contract":c["contract"],"artifact":fields["result.json"],"witness":fields.get("verdict.json"),"skill":"Digital artifact delivery","baseline":c["results"]["manual-in-toto-policy"]["decision"],"candidate":c["results"]["contract-compiled-in-toto"]["decision"],"reason":c["results"]["contract-compiled-in-toto"]["reason"],"truth":gold[c["case"]]})
        title="A signed claim is not the answer."
        subtitle="The buyer agrees on properties, not a prewritten result. Two complete in-toto policies verify the same signed evidence and independently inspect the delivered bytes."
        labels=[("lying-witness","Signed false witness"),("valid","Valid artifact"),("alternate-valid","Alternative valid artifact"),("signed-invalid","Authentic invalid result"),("tamper-delivery","Changed delivery"),("wrong-contract","Changed agreement"),("missing-witness","Missing witness"),("wrong-witness-key","Wrong witness signer")]
        domains='<label>Contract type<select data-domain><option value="eligible-records">Eligible records</option><option value="bounded-allocation">Bounded allocation</option></select></label>'
        tracefile="contract-trace.json";verification="Compiled in-toto";baseline_label="Manual in-toto"
        note="Replay of actual recorded signed artifacts. Witness fetched customer input and delivered copy on separate local HTTP origins; same test administration. No prewritten output key. Existing implementation adopted for this bounded digital profile."
        buyer_label="Buyer / verifier";provider_label="Delivery / witness";step_names=("Agree","Deliver","Observe","Inspect","Decide")
    elif f.name=="EXP-037-v1" and "model_sdk" in d[3]:
        raw=readj(f/"model-sdk-trace.json");fixture=readj(f/"fixtures.json");data={"cases":[]}
        gold={x["id"]:{"met":"approve","not_met":"reject","unknown":"defer"}[x["truth"]] for x in fixture["cases"]}
        for c in raw["cases"]:
            task=c["execute_task"];art=task["artifacts"][0]["parts"][0]["data"] if task else None
            data["cases"].append({"kind":"model-sdk","portal":True,"domain":c["condition"],"scenario":c["case"],"repeat":c["repeat"]-1,
                "skill":"Schema validation","offer":c["offer"],"budget":c["budget"],"providerDecision":c["provider_decision"],"buyerDecision":c["buyer_decision"],"executed":int(task is not None),"states":[task["status"]["state"]] if task else [],
                "replays":0,"artifact":art,"observed":c["observation"] is not None,"expected":fixture["expected"]["invoice-validation"],"truth":gold[c["case"]],"baseline":c["baseline"],"candidate":c["candidate"]})
        title="When an AI says yes to the wrong deal."
        subtitle="Actual Ollama role decisions drove official SDK tasks. Compare the model-backed path and ordinary software control; see how the budget guard catches unsafe decisions."
        labels=[("over-budget","Over-budget offer"),("tamper","Changed report"),("success","Correct report")]
        domains='<label>Role condition<select data-domain><option value="model-backed">Ollama-backed roles</option><option value="deterministic">Ordinary software control</option></select></label>'
        tracefile="model-sdk-trace.json";verification="Commitment + observer"
        note="Recorded actual transactions, not live agents. Two role prompts used one installed model, with a cross-device harness and exact synthetic quotes. Model-behavior gate is under review; the guard blocked over-budget proposals."
        buyer_label="Buying role";provider_label="Provider role"
    elif f.name=="EXP-036-v1" and "portal" in d[3]:
        raw=readj(f/"portal-trace.json");fixture=readj(f/"fixtures.json");data={"cases":[]}
        gold={x["id"]:{"met":"approve","not_met":"reject","unknown":"defer"}[x["truth"]] for x in fixture["cases"]}
        for c in raw["cases"]:
            card=c["wire"][1]["response"]
            data["cases"].append({"kind":"sdk","portal":True,"domain":c["client"],"scenario":c["case"],"repeat":c["repeat"]-1,
              "provider":card["name"],"skill":card["skills"][0]["name"],"offer":c["offer"],"budget":c["grant"]["body"]["max_cost"],"scope":c["grant"]["body"],"executed":int(c["receiver_observation"] is not None),
              "states":[c["task"]["status"]["state"]],"replays":0,"artifact":c["task"]["artifacts"][0]["parts"][0]["data"],"observed":c["delivered_observation"] is not None,
              "expected":fixture["expected"]["invoice-validation"],"truth":gold[c["case"]],"baseline":c["baseline"],"candidate":c["candidate"]})
        title="One merchant. Two independent SDK clients."
        subtitle="Recorded website-to-agent-card discovery, quote, test authorization and verified outcome. Switch SDKs to inspect the same frozen scenario."
        labels=[("tamper","Changed report"),("success","Correct report"),("missing-observation","Missing observation")]
        domains='<label>Buyer SDK<select data-domain><option value="python-sdk">Python A2A SDK</option><option value="typescript-sdk">TypeScript A2A SDK</option></select></label>'
        tracefile="portal-trace.json";verification="Commitment + observer"
        note="Replay of actual recorded peer exchanges; animation speed is illustrative. Separate real Chromium button tests also ran. The public page is not a live merchant; no model calls or real payments."
        buyer_label="Ordinary SDK client";provider_label="Merchant service"
    elif f.name=="EXP-035-v1" and "sdk" in d[3]:
        raw=readj(f/"sdk-trace.json"); fixture=readj(f/"fixtures.json")
        data={"cases":[]}
        gold={x["id"]:x["truth"] for x in fixture["cases"]}
        for c in raw["cases"]:
            tasks=c["tasks"]
            data["cases"].append({"kind":"sdk","domain":c["domain"],"scenario":c["case"],"repeat":c["repeat"]-1,
                "provider":raw["card"]["name"],"skill":raw["card"]["skills"][0]["name"],
                "offer":c["offer"],"budget":c["grant"]["body"]["max_cost"],"scope":c["grant"]["body"],"executed":int(c["receiver_observation"] is not None),
                "states":[x["status"]["state"] for x in tasks],"replays":sum(t["artifacts"][0]["parts"][0]["data"]["tool"].get("replayed",False) for t in tasks),
                "artifact":c["artifact"],"observed":c["delivered_observation"] is not None,"expected":fixture["expected"][c["domain"]],
                "truth":{"met":"approve","not_met":"reject","unknown":"defer"}[gold[c["case"]]],"baseline":c["baseline"],"candidate":c["candidate"]})
        title="Watch a service travel across two SDKs."
        subtitle="Replay the actual A2A and MCP exchanges, signed scope, durable receiver, and independently checked report."
        labels=[("tamper","Tampered artifact"),("success","Correct artifact"),("missing-observation","Missing observation"),("expired-grant","Expired grant"),("altered-document","Altered document"),("forged-grant","Forged grant"),("retry-after-failed-task","Retry after failed task"),("concurrent-retry","Concurrent retry")]
        domains='<label>Service domain<select data-domain><option value="invoice-validation">Invoice validation</option><option value="build-validation">Build validation</option></select></label>'
        tracefile="sdk-trace.json"; note="Replay of recorded data; animation speed is illustrative. Actual official A2A and MCP SDKs, distinct local processes, synthetic grants and credits. No model calls, commercial payments, or independently operated businesses."
        verification="Commitment + observer"
    elif f.name=="EXP-034-v1" and "agency" in d[3]:
        raw=readj(f/"agency-trace.json")
        data={"cases":[]}
        for c in raw["cases"]:
            card=c["wire"][0]["response"];quote=c["wire"][1]["response"]["result"]["parts"][0]["data"]["offer"]
            data["cases"].append({"id":c["case"],"scenario":c["scenario"],"repeat":c["repeat"],"seed":c["seed"],
                "provider":card["name"],"skill":card["skills"][0]["name"],"offer":quote,"budget":c["budget"],
                "providerDecision":parse(c["calls"][0]["content"])["decision"],"buyerDecision":c["buyer_decision"],
                "executed":c["executed_services"],"taskStatus":c["wire"][2]["response"]["result"].get("status",{}).get("state") if len(c["wire"])==3 else None,
                "artifact":c["artifact"],"expected":c["expected"],"truth":c["truth"],"baseline":c["baseline"],"candidate":c["candidate"]})
        title="Watch two agencies transact."
        subtitle="Follow an actual local service exchange from discovery to verification. See why a completed task can still fail the agreement."
        labels=[("corrupt","Incomplete artifact"),("valid","Correct artifact"),("over_budget","Over-budget offer")]
        domains="";tracefile="agency-trace.json";verification="Commitment + artifact"
        note="Replay of recorded data; animation speed is illustrative. Both roles used the same local model, a narrow A2A-style messaging subset, and synthetic credits—not live agents or payments."
    else:return ""
    options="".join(f'<option value="{k}">{html.escape(v)}</option>' for k,v in labels)
    controls_class="ag-controls ag-controls-sdk" if domains else "ag-controls"
    # Escape less-than via JSON escape to prevent markup/script injection.
    packed=json.dumps(data,separators=(",",":"),ensure_ascii=True).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    m=d[3];cfg=d[1];baseline=[g for g in m["groups"] if g["policy"]==cfg["baseline"]];candidate=[g for g in m["groups"] if g["policy"]==cfg["candidate"]]
    den=sum(g["cases"] for g in candidate);b=sum(g["correct"] for g in baseline);a=sum(g["correct"] for g in candidate)
    steps="".join(f'<li><button type="button" class="ag-step" data-step="{i}"><span>0{i+1}</span>{label}</button></li>' for i,label in enumerate(step_names))
    buyer='<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m7 10 3 2-3 2m6 0h4"/></svg>'
    provider='<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="16" rx="2"/><path d="M4 9h16M9 14h6m-6 3h3"/></svg>'
    return f'''<section class="ag-replay" id="agency-replay" aria-labelledby="ag-replay-title">
    <div class="ag-r-head"><div class="ag-kicker">Recorded experiment · Interactive replay</div><h2 id="ag-replay-title">{title}</h2><p>{subtitle}</p></div>
    <div class="ag-score" aria-label="Measured accuracy on {den} matched cases"><div><strong>{b}/{den}</strong><span>{baseline_label}<br>correct decisions</span></div><div><strong>{a}/{den}</strong><span>{verification}<br>correct decisions</span></div></div>
    <div class="ag-fallback" data-fallback>Replay requires JavaScript. All results are preserved in the technical report and <a href="experiments/{f.name}/{tracefile}">recorded trace</a>.</div>
    <div class="ag-r-body" data-ui hidden><div class="{controls_class}">{domains}<label>Recorded scenario<select data-scenario>{options}</select></label><label>Recorded repeat<select data-seed><option value="1">Repeat 1</option><option value="2">Repeat 2</option><option value="3">Repeat 3</option></select></label></div>
    <div class="ag-flow" aria-label="{buyer_label} and {provider_label}"><div class="ag-node" data-buyer>{buyer}<strong>{buyer_label}</strong><small data-budget>Budget</small></div><div class="ag-link"><span class="ag-token" data-token aria-hidden="true"></span><small data-packet>Discover</small></div><div class="ag-node" data-provider>{provider}<strong>{provider_label}</strong><small data-service>Normalize records</small></div></div>
    <ol class="ag-steps" aria-label="Transaction steps">{steps}</ol>
    <div class="ag-detail" data-detail><div aria-live="polite" aria-atomic="true"><div class="ag-index" data-index></div><h3 data-title></h3><p data-description></p><div class="ag-data" data-chips></div><div class="ag-policies" data-policies hidden><div class="ag-verdict" data-baseline><b>{baseline_label}</b><strong></strong></div><div class="ag-verdict" data-verified><b>{verification}</b><strong></strong></div></div></div></div>
    <div class="ag-player"><button type="button" class="ag-play" data-play aria-pressed="false">▶ Play replay</button><div class="ag-nav"><button type="button" class="ag-nav-btn" data-prev aria-label="Previous step">←</button><button type="button" class="ag-nav-btn" data-next aria-label="Next step">Next →</button></div></div>
    <p class="ag-note">{note} <a href="experiments/{f.name}/{tracefile}">Inspect raw records ↗</a></p></div>
    </section><script type="application/json" id="agency-replay-data">{packed}</script>'''

def simple_html(md,version,title,replay=''):
    def inline(s):
        s=html.escape(s)
        s=re.sub(r"\x60([^\x60]+)\x60",r"<code>\1</code>",s)
        s=re.sub(r"\*\*([^*]+)\*\*",r"<strong>\1</strong>",s)
        def link(m):
            url=html.unescape(m[2])
            if url.startswith("../../experiments/"):target=url.removeprefix("../../")
            elif url=="metrics.json":target="case-studies/"+version+"/metrics.json"
            elif url.startswith("https://") and urlparse(url).netloc:target=url
            else:return m[1]
            return f'<a href="{html.escape(target,quote=True)}">{m[1]}</a>'
        s=re.sub(r"\[([^\]]+)\]\(([^)]+)\)",link,s)
        return s
    parts=[];ls=md.splitlines();i=0
    while i<len(ls):
        l=ls[i];i+=1
        if not l.strip():continue
        if l.startswith("#"):
            a,b=l.split(" ",1);n=min(len(a),6)
            anchor=re.sub(r"[^a-z0-9]+","-",re.sub(r"^\d+\.\s*","",b).lower()).strip("-")
            parts.append(f'<h{n} id="{html.escape(anchor,quote=True)}">{inline(b)}</h{n}>')
            if n==1 and replay:parts.append(replay)
            if anchor=="references":parts.append('<p class="paper-reference"><a href="references.html">Full source provenance archive (optional)</a></p>')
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
        if re.match(r"^\d+\. .+ — https://",l):
            title,sep,url=l.rpartition(" — ")
            if sep and urlparse(url).scheme=="https" and urlparse(url).netloc:
                parts.append('<p class="paper-reference">'+inline(title)+' — <a href="'+html.escape(url,quote=True)+'">'+html.escape(url)+'</a></p>');continue
        parts.append("<p>"+inline(l)+"</p>")
    assets='<link rel="stylesheet" href="agency-replay.css"><script src="agency-replay.js" defer></script>' if replay else ''
    return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+html.escape(title)+' | Outcome Commons</title><link rel="stylesheet" href="style.css">'+assets+'</head><body><header><nav><a class="wordmark" href="index.html">Outcome Commons.</a><div class="navlinks"><a href="index.html">Research</a><a href="archive.html">Archive</a><a href="study-scope.html">Acceptance gates</a></div></nav></header><main class="wrap"><article class="paper"><a class="back" href="archive.html">← Research archive</a><nav aria-label="Case study sections" class="paper-toc"><a href="#references">References</a><a href="#reproducibility-and-artifact-inventory">Artifacts</a></nav>'+''.join(parts)+'</article></main><footer>Outcome Commons · Evidence-bound automatic technical report · <a href="COPYRIGHT.md">Copyright and licensing scope</a></footer></body></html>'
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
    # The researcher-facing portal is data-driven. Historical cases retain
    # their stable URLs; no ever-growing card list is appended to the homepage.
    from research_portal import generate, archive_html, text as portal_text
    snapshot, archive_md=generate(root)
    write(root/"site"/"research-snapshot.json",portal_text(snapshot));write(root/"archive"/"README.md",archive_md);write(root/"site"/"archive-static.html",archive_html(snapshot))
    index=["# Research index","","Current evidence first. Archived evidence is preserved; counts are not mission completion.","",f"{snapshot['counts']['active']} active · {snapshot['counts']['archived']} archived · {snapshot['counts']['open']} open or not-demonstrated claims.","","## Current evidence",""]
    for entry in snapshot["active"]:
        index.append(f"- [{entry['id']} — {entry['title']}](case-studies/{entry['href'].removesuffix('.html')}/index.md): {entry['summary']}")
    index += ["","[Complete archive and stronger successors](archive/README.md) · [Acceptance gates](STUDY_SCOPE.md) · [Raw catalog](catalog.json).",""]
    write(root/"RESEARCH_INDEX.md","\n".join(index))

    # Deterministic ZIP ordering and timestamps, no private files.
    with zipfile.ZipFile(root/"research-archive.zip","w",zipfile.ZIP_DEFLATED) as z:
        files=[p for p in (root/"case-studies").rglob("*") if p.is_file()]+[root/x for x in ("LICENSE","NOTICE","COPYRIGHT.md","README.md","PAPER_SPEC.md","TECHNICAL_AUTHOR.md","catalog.json","RESEARCH_INDEX.md","research-status.json","archive/README.md","STUDY_SCOPE.md","site/lab.js","demo-test.cjs")]
        for f,_ in bundles:files.extend(p for p in f.iterdir() if p.is_file())
        for f in sorted(files):
            info=zipfile.ZipInfo(f.relative_to(root).as_posix(),(2020,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,f.read_bytes())
def public_site_files(root):
    site_files=["index.html","mission.html","lab.html","lab.js","style.css","landing.css","landing.js","architecture.html","architecture.css","paper-spec.html","knowledge.html","references.html","agency-replay.css","agency-replay.js","update-2026-12-31.html","update-standards-2026-12-31.html","update-semantics-2026-12-31.html","update-integration-2026-12-31.html","study-scope.html","update-governance-2026-12-31.html","update-authority-2026-12-31.html","update-aep-2027-01-01.html","update-live-effect-2027-01-01.html","update-revocation-barrier-2027-01-01.html","update-service-evidence-2027-01-01.html","update-authority-effect-2027-01-01.html","update-durable-workflow-2027-01-01.html","update-operator-handoff-2027-01-01.html","update-held-out-vocab-2027-01-01.html","update-selective-evidence-2027-01-01.html","update-token-status-2027-01-01.html","update-epcis-custody-2027-01-02.html","archive.html","archive-static.html","concept.html","research-snapshot.json"]
    latest=readj(root/"site"/"research-snapshot.json")["update"]
    require(latest in site_files and latest.startswith("update-") and latest.endswith(".html"),
            "Latest research update is not in the public staging allowlist")
    return site_files
def stage(root,dest,bundles):
    require(not dest.exists(),"staging destination must be new")
    site_files=public_site_files(root)
    dest.mkdir(parents=True)
    for x in site_files:
        p=root/"site"/x;require(p.is_file() and not p.is_symlink(),f"missing public file {x}");shutil.copy2(p,dest/x)
    assets=root/"site"/"ui-assets"
    require(assets.is_dir() and not assets.is_symlink(),"Missing built research portal assets")
    for p in assets.rglob("*"):
        require(not p.is_symlink(),"Unsafe portal asset")
        if p.is_file():
            require(p.suffix in (".js",".css",".svg",".png",".webp",".woff2",".woff",".ico"),"Unexpected built portal asset")
            target=dest/"ui-assets"/p.relative_to(assets);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
    fixed=["LICENSE","NOTICE","COPYRIGHT.md","architecture.json","ARCHITECTURE.md","PAPER_SPEC.md","README.md","TECHNICAL_AUTHOR.md","RESEARCH_INDEX.md","RESEARCH_DECISIONS.md","PROTOCOL_RESEARCH.md","CONTRIBUTING.md","SECURITY.md","catalog.json","research-archive.zip","research-status.json","STUDY_SCOPE.md","study-scope.json",".nojekyll"]
    for x in fixed:
        p=root/x;require(p.is_file() and not p.is_symlink(),f"missing public file {x}");shutil.copy2(p,dest/x)
    for x in ("knowledge/README.md","knowledge/ledger.json","knowledge/REFERENCES.md","knowledge/references.json","docs/EXECUTIVE_OVERVIEW.md","docs/README.md","archive/README.md","docs/figures/transaction-boundaries.svg","docs/paper/outcome-commons-manuscript.md","docs/paper/outcome-commons-manuscript.pdf"):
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
