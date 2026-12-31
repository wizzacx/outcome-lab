"""Audit actual sanitized Hydra responses; static JWT observed decisions rerun, not re-verifiable from redacted tokens."""
import collections,json,re,sys
from pathlib import Path
CASES=("valid","unknown","tampered","wrong-scope","wrong-audience","revoked","expired","outage")
CLIENT="lab-machine-client";AUD="urn:outcome-lab:resource";BINARY="d34aa4c8f89ca0cf70d29a37506041c542c8351e5852e5a2dcc206134ddac127";RELEASE="9a05dca5076427d18f6a57bc58542c75989a0e37a605c85962ffc8a7cc3ba707"
def loadjsonl(p):return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
def body(r):return json.loads(r["body_sanitized"]) if r["body_sanitized"].strip() else {}
def token_marker(r):
    x=body(r)["access_token"];assert re.fullmatch(r"<redacted:sha256:[0-9a-f]{64}>",x)
    return x.split(":")[-1][:-1]
def evaluate(raw,decisions,runtime,metrics,rep):
    assert runtime["binary_sha256"]==BINARY and runtime["release_sha256"]==RELEASE and "ee8c339ddada3a42529c0416897abc32bad03bbb" in runtime["hydra"]
    cfg=runtime["config"];assert cfg["DSN"]=="memory" and cfg["STRATEGIES_ACCESS_TOKEN"]=="jwt" and cfg["SERVE_PUBLIC_HOST"]==cfg["SERVE_ADMIN_HOST"]=="127.0.0.1"
    issuer=cfg["URLS_SELF_ISSUER"];assert re.fullmatch(r"http://127\.0\.0\.1:\d+/",issuer)
    q={x["name"]:x for x in raw};assert len(q)==len(raw)==16
    assert q["register-client"]["http_status"]==201 and body(q["register-client"])["client_id"]==CLIENT
    assert q["issuer-public-jwks"]["http_status"]==200
    jwks=body(q["issuer-public-jwks"])["keys"];assert jwks and all(k["kty"]=="RSA" and k["alg"]=="RS256" and "n" in k and not any(x in k for x in ("d","p","q","dp","dq","qi")) for k in jwks)
    for name in ("issue-valid","issue-wrong-scope","issue-wrong-audience","issue-expiry","issue-outage-fresh"):assert q[name]["http_status"]==200;token_marker(q[name])
    issues={"valid":"issue-valid","revoked":"issue-valid","wrong-scope":"issue-wrong-scope","wrong-audience":"issue-wrong-audience","expired":"issue-expiry","outage":"issue-outage-fresh"}
    assert q["revoke-valid"]["http_status"]==200 and q["revoke-valid"]["token_sha256"]==token_marker(q["issue-valid"])
    assert [d["case"] for d in decisions]==list(CASES)
    rows=[];c=collections.Counter()
    for row in decisions:
        k=row["case"];r=q["inspect-"+k];assert r["token_sha256"]==row["token_sha256"] and re.fullmatch("[0-9a-f]{64}",row["token_sha256"])
        if k in issues:assert row["token_sha256"]==token_marker(q[issues[k]])
        else:assert row["token_sha256"]!=token_marker(q["issue-valid"])
        if r["http_status"]!=200:
            assert k=="outage" and r["http_status"] is None and r["transport_error"] and not r["body_sanitized"];live="hold"
        else:
            b=body(r);active=b.get("active") is True
            live="allow" if active and b.get("client_id")==CLIENT and b.get("sub")==CLIENT and b.get("iss")==issuer and AUD in b.get("aud",[]) and "reserve" in b.get("scope","").split() and b.get("token_use")=="access_token" else "deny"
            if k in ("wrong-scope","wrong-audience"):assert active;c["active_but_scope_denied"]+=int(live=="deny")
            if k in ("revoked","expired","unknown","tampered"):assert not active
        assert live==row["live"];static=row["static"];assert static in ("allow","deny")
        # Scored observed static JWT output (exact token redacted). Fresh CI
        # re-executes signed token verification; archived digests alone cannot.
        assert row["expected"]==[static,live] and row["match"] is True
        c["live_"+live]+=1;c["static_"+static]+=1
        truth="met" if k=="valid" else "unknown" if k=="outage" else "not_met"
        d={"allow":"approve","deny":"reject","hold":"defer"}
        for policy,result in (("static",static),("live",live)):rows.append({"condition":"authority","policy":policy,"repeat":rep,"case_id":k,"truth":truth,"decision":d[result]})
    assert metrics=={"cases":8,"expected_pairs":8,"static_allows":c["static_allow"],"live_allows":c["live_allow"],"live_holds":c["live_hold"],"live_denies":c["live_deny"],"raw_responses":len(raw)}
    return rows,{"repeat":rep,"cases":8,"live_allows":c["live_allow"],"live_denies":c["live_deny"],"live_holds":c["live_hold"],"static_allows":c["static_allow"],"active_but_scope_denied":c["active_but_scope_denied"],"revocation_same_token":1,"authority_process_outage":1,"real_effect_requests":0}
def analyze(f):
    rows=[];groups=[]
    for rep,prefix in ((1,""),(2,"repeat-")):
        rs,g=evaluate(loadjsonl(f/(prefix+"raw-http.jsonl")),loadjsonl(f/(prefix+"authority-decisions.jsonl")),json.loads((f/(prefix+"runtime.json")).read_text()),json.loads((f/(prefix+"upstream-metrics.json")).read_text()),rep)
        rows+=rs;groups.append(g)
    return {"rows":rows,"groups":groups,"static_token_replayable_from_saved_artifacts":False,"independent_organizations":"not-established","business_effects_requested":0}
if __name__=="__main__":
    f=Path(sys.argv[1])
    if (f/"decisions.jsonl").is_file():
        rs,g=evaluate(loadjsonl(f/"raw-http.jsonl"),loadjsonl(f/"decisions.jsonl"),json.loads((f/"runtime.json").read_text()),json.loads((f/"metrics.json").read_text()),1);print(json.dumps(g))
    else:print(json.dumps({k:v for k,v in analyze(f).items() if k!="rows"}))
