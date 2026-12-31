"""Recompute EXP-044 observations, signed booking binding and mapping change proxies."""
import collections,difflib,hashlib,importlib.util,json,statistics
from pathlib import Path
from semantic_reservation_evidence import signed,verify_proof,assess,durable,digest,sha
ROOT=Path(__file__).resolve().parents[1];HERE=ROOT/"research-design/EXP-044-v1"
spec=importlib.util.spec_from_file_location("exp44_fixture",HERE/"fixture.py")
fixture=importlib.util.module_from_spec(spec);spec.loader.exec_module(fixture)
ARMS=("direct","profile","jq");PEERS=("python","node");VERSIONS=("v1","v2")
FAULTS=("no-merchant","over-budget","wrong-map-pin","retry-after-restart","missing-observation")
def src(arm,peer,v):
    if arm=="jq":return HERE/"standards"/f"{peer}-{v}.jq"
    if peer=="python":return HERE/peer/(f"direct_{v}.py" if arm=="direct" else f"profile_{v}.json")
    return HERE/peer/(f"direct-{v}.mjs" if arm=="direct" else f"profile-{v}.json")
def pin(arm,a,b):
    return digest({"arm":arm,"buyer_profile":"buyer-python-"+a,"seller_profile":"seller-node-"+b,"artifacts":[sha(src(arm,"python",a).read_bytes()),sha(src(arm,"node",b).read_bytes())]})
def proxy(arm,peer):
    a,b=(src(arm,peer,v) for v in VERSIONS);x,y=(p.read_text().splitlines() for p in (a,b));ed=list(difflib.ndiff(x,y))
    return {"arm":arm,"peer":peer,"old_path":str(a.relative_to(HERE)),"new_path":str(b.relative_to(HERE)),"old_bytes":a.stat().st_size,"new_bytes":b.stat().st_size,"old_nonblank_lines":sum(bool(i.strip()) for i in x),"new_nonblank_lines":sum(bool(i.strip()) for i in y),"added_lines":sum(i.startswith("+ ") for i in ed),"removed_lines":sum(i.startswith("- ") for i in ed),"old_sha256":sha(a.read_bytes()),"new_sha256":sha(b.read_bytes())}
def expected_terms(i):
    return {"resource":str(10000+i),"action":"reserve","currency":"CAD","minor":2000,"start":"2030-01-01T10:00:00Z","end":"2030-01-01T11:00:00Z"}
def check_effect(e,arm,a,b,i,kind,roles,db,seen):
    assert e["kind"]==kind
    c=e["contract"];tx=("pair-"+str(i)) if kind=="ordinary" else "fault-"+str(FAULTS.index(kind))
    t=expected_terms(i);expected={"version":"oc-portable-v1","service":"equipment-reservation","mapping_sha256":"0"*64 if kind=="wrong-map-pin" else pin(arm,a,b),"buyer_profile":"buyer-python-"+a,"seller_profile":"seller-node-"+b,"transaction":tx,"resource":int(t["resource"]),"buyer":"buyer-a","start":t["start"],"end":t["end"],"price_minor":t["minor"],"currency":"CAD","action":"reserve"}
    assert c==expected and tx not in seen
    g,r=e["grant"],e["receipt"]
    verify_proof(c,g,r or None,roles,kind!="over-budget")
    assert json.loads(e["write"]["request"])=={"contract":c,"grant":g,"receipt":r} and e["write"]["path"]=="/reserve"
    if kind in ("no-merchant","over-budget","wrong-map-pin"):
        assert e["write"]["response"]["state"]=="blocked" and tx not in db and e["proof"] is None and e["assessment"]["enforcement"]=="block"
        if kind=="no-merchant":assert r=="" and e["commitment"] is None
        if kind in ("over-budget","wrong-map-pin"):assert e["commitment"]["state"]=="blocked"
        if kind=="wrong-map-pin":assert r and c["mapping_sha256"]!="".join([pin(arm,a,b)])
        return "block"
    assert e["commitment"]["state"]=="committed" and e["commitment"]["receipt"]==r and e["write"]["response"]=={"state":"reserved","replayed":False}
    assert db[tx]==durable(c,g,r);seen.add(tx)
    if kind=="retry-after-restart":assert e["retry"]["request"]==e["write"]["request"] and e["retry"]["response"]=={"state":"reserved","replayed":True}
    p=e["proof"]
    if kind=="missing-observation":assert p is None;v=("hold","not-established")
    else:
        assert p["path"]=="/booking/"+tx and p["status"]==200
        v=assess(c,r,p["response"],roles)
        assert v==("approve","verified-met")
    assert e["assessment"]["enforcement"]==v[0] and e["assessment"]["booking"]==v[1] and e["assessment"]["pickup"]=="not-established"
    return v[0]
def analyze(t):
    assert t["schema"]=="independent-mappings-v1" and len(set(t["roles"].values()))==3
    assert t["friction"]==[proxy(a,p) for a in ARMS for p in PEERS]
    assert [g["arm"] for g in t["groups"]]==list(ARMS)
    out=[];normalized=[]
    for g in t["groups"]:
        arm=g["arm"];assert g["registry"]=={"buyer-python-"+a+"|seller-node-"+b:[pin(arm,a,b)] for a in VERSIONS for b in VERSIONS}
        db={r[0]:r for r in g["resource_rows"]};assert len(db)==len(g["resource_rows"]);effects=set();ordinary=collections.Counter();probe=collections.Counter();seen=set();times=[];wire_counts={p:collections.Counter() for p in PEERS}
        for x in g["rows"]:
            a,b,case=x["a"],x["b"],x["case"];ai=VERSIONS.index(a);bi=VERSIONS.index(b);idx=(ai*2+bi)*len(fixture.CASES)+fixture.CASES.index(case);assert (a,b,case) not in seen;seen.add((a,b,case))
            records=fixture.pair(a,b,case,idx);answers=[]
            for peer,req,w in zip(PEERS,records,x["wire"]):
                assert w["request"]==fixture.raw(req,arm,case,peer) and w["status"]==200 and type(w["elapsed_us"]) is int and w["elapsed_us"]>=0
                ans=w["response"];assert ans["status"] in ("mapped","hold");wire_counts[peer][ans["status"]]+=1;times.append(w["elapsed_us"])
                if ans["status"]=="hold":assert ans=={"status":"hold"}
                else:assert set(ans)=={"status","terms"} and set(ans["terms"])==set(expected_terms(idx))
                answers.append(ans)
            assert len(answers)==2
            agreed=answers[0]["status"]==answers[1]["status"]=="mapped" and answers[0]["terms"]==answers[1]["terms"];assert x["agreed"]==agreed
            if case in fixture.PROBES:
                probe[case]+=int(agreed);assert x["effect"] is None
                # The observed baseline accepts lawful integral representations;
                # only the profile accepts a submitted mapping, so tampering is
                # meaningful in that arm. No probe executes a booking.
                assert agreed==(case in ("integer-decimal","exponent") and arm=="jq" or case=="tampered-profile" and arm!="profile")
            else:
                assert agreed==(case=="equal")
                if agreed:
                    assert answers[0]["terms"]==expected_terms(idx)
                    assert check_effect(x["effect"],arm,a,b,idx,"ordinary",t["roles"],db,effects)=="approve"
                    ordinary["mapped"]+=1
                else:assert x["effect"] is None;ordinary["held"]+=1
                if arm!="jq":
                    normalized.append({"case_id":case,"condition":a+"-"+b,"repeat":1,"policy":arm,"truth":"met" if case=="equal" else "unknown","decision":"approve" if agreed else "defer"})
        assert len(seen)==4*len(fixture.CASES)
        fs=collections.Counter()
        assert [x["kind"] for x in g["faults"]]==list(FAULTS)
        for i,f in enumerate(g["faults"]):
            for peer,req,w in zip(PEERS,fixture.pair("v2","v2","equal",1000+i),f["wire"]):
                assert w["request"]==fixture.raw(req,arm,"equal",peer) and w["response"]=={"status":"mapped","terms":expected_terms(1000+i)}
                wire_counts[peer]["mapped"]+=1
            fs[check_effect(f["effect"],arm,"v2","v2",1000+i,f["kind"],t["roles"],db,effects)]+=1
        assert set(db)==effects and fs=={"block":3,"approve":1,"hold":1}
        if arm=="jq":assert g["peer_events"]=={}
        else:
            assert set(g["peer_events"])==set(PEERS)
            for peer,e in g["peer_events"].items():
                count=wire_counts[peer];assert e["before"]==e["after"]=={"hold":count["hold"],"mapped":count["mapped"],"total":sum(count.values())} and e["health_before"]==e["health_after"]
        out.append({"arm":arm,"pair_attempts":len(seen),"ordinary_cases":sum(ordinary.values()),"ordinary_agreements":ordinary["mapped"],"ordinary_holds":ordinary["held"],"probe_agreements":dict(probe),"fault_cases":sum(fs.values()),"fault_blocks":fs["block"],"fault_holds":fs["hold"],"durable_bookings":len(effects),"unauthorized_bookings":0,"pickup_verified":0,"receiver_restarts_replayed":1,"peer_restarts_persisted":len(g["peer_events"]),"mapping_median_us":int(statistics.median(times))})
    return {"groups":out,"friction":t["friction"],"rows":normalized,"gap":"not-established","novelty":"not-established","operator_independence":"not-established"}
if __name__=="__main__":
    import sys
    m=analyze(json.load(open(sys.argv[1])));print(json.dumps({k:v for k,v in m.items() if k!="rows"},indent=2))
