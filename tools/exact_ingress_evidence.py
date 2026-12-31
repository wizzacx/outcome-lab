"""Independently audit exact numeric representation and matched pair outcomes."""
import collections,decimal,importlib.util,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];HERE=ROOT/"research-design/EXP-045-v1"
s=importlib.util.spec_from_file_location("exp45_scenario",HERE/"scenario.py")
S=importlib.util.module_from_spec(s);s.loader.exec_module(S)
ARMS=("direct","profile","jq")
def pairs(p):
    d={}
    for k,v in p:
        if k in d:raise ValueError("duplicate")
        d[k]=v
    return d
def reject(s):raise ValueError(s)
def exact(raw):
    # Independent oracle for the frozen bounded inputs; do not call either peer.
    def norm(x):
        if isinstance(x,decimal.Decimal):
            if not x.is_finite() or x!=x.to_integral_value() or abs(x)>9007199254740991:raise ValueError("number")
            return int(x)
        if isinstance(x,dict):return {k:norm(v) for k,v in x.items()}
        if isinstance(x,list):return [norm(v) for v in x]
        return x
    try:return norm(json.loads(raw,parse_float=decimal.Decimal,parse_int=decimal.Decimal,object_pairs_hook=pairs,parse_constant=reject))
    except (ValueError,decimal.InvalidOperation):return None
def terms(i):return {"action":"reserve","resource":str(10000+i),"start":"2030-01-01T10:00:00Z","end":"2030-01-01T11:00:00Z","minor":2000,"currency":"CAD"}
def analyze(t):
    assert t["schema"]=="exact-ingress-v1";seen=set();rows=[];stats={(a,p):collections.Counter() for a in ARMS for p in ("raw","corrected")}
    for i,r in enumerate(t["rows"]):
        a,b,side,case=r["a"],r["b"],r["side"],r["case"]
        assert a in S.VERSIONS and b in S.VERSIONS and side in S.PEERS and case in S.CASES and r["index"]==i and (a,b,side,case) not in seen;seen.add((a,b,side,case))
        assert r["input"]==S.requests(a,b,side,case,i)
        assert r["normalized"]==[exact(x) for x in r["input"]]
        assert set(r["outcomes"])==set(ARMS);good=case in S.VALID
        for arm,obs in r["outcomes"].items():
            for p in ("raw","corrected"):
                x=obs[p];assert len(x)==2 and all(v["status"] in ("mapped","hold") for v in x)
                agreed=x[0]["status"]==x[1]["status"]=="mapped" and x[0]["terms"]==x[1]["terms"]
                assert obs[p+"_agreement"]==agreed
                if agreed:assert x[0]["terms"]==terms(i) # even rounded false agreement looks valid
                if p=="corrected":assert agreed==good
                n=stats[(arm,p)];n["cases"]+=1;n["correct"]+=int(agreed==good);n["false_holds"]+=int(good and not agreed);n["false_agreements"]+=int(not good and agreed)
                if not good and agreed:n["precision_false_agreements"]+=int(case=="precision-trap")
                if arm=="direct":rows.append({"condition":a+"-"+b+"-"+side,"policy":"raw" if p=="raw" else "corrected","repeat":1,"case_id":case,"truth":"met" if good else "unknown","decision":"approve" if agreed else "defer"})
    assert len(seen)==len(S.VERSIONS)**2*len(S.PEERS)*len(S.CASES)
    return {"groups":[{"arm":a,"ingress":p,**{k:stats[(a,p)][k] for k in ("cases","correct","false_holds","false_agreements","precision_false_agreements")}} for a in ARMS for p in ("raw","corrected")],"rows":rows,"independent_operators":"not-established","effects_requested":0}
if __name__=="__main__":
    m=analyze(json.load(open(sys.argv[1])));print(json.dumps({k:v for k,v in m.items() if k!="rows"},indent=2))
