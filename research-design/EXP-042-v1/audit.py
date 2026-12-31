"""Independent audit of archived actual SDK traces, signatures and predicate.
No live-clock reinterpretation of expired historical tokens. Fresh CI run
uses runtime verification; this auditor recomputes recorded property checks.
"""
import argparse,base64,collections,hashlib,json,sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
import rfc8785
def canon(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(v):return sha(rfc8785.dumps(v))
def b64(x):return base64.urlsafe_b64decode(x+"="*(-len(x)%4))
def jws(t,k,typ):
    a,b,s=t.split(".");assert json.loads(b64(a))=={"alg":"EdDSA","typ":typ}
    Ed25519PublicKey.from_public_bytes(bytes.fromhex(k)).verify(b64(s),(a+"."+b).encode());return json.loads(b64(b))
def dsse(e,k):
    p=base64.b64decode(e["payload"]);typ=e["payloadType"].encode();assert typ==b"application/vnd.in-toto+json"
    assert len(e["signatures"])==1 and e["signatures"][0]["keyid"]==k["keyid"]
    data=b"DSSEv1 "+str(len(typ)).encode()+b" "+typ+b" "+str(len(p)).encode()+b" "+p
    Ed25519PublicKey.from_public_bytes(bytes.fromhex(k["keyval"]["public"])).verify(base64.b64decode(e["signatures"][0]["sig"]),data)
    return json.loads(p)
def norm(v):
    if type(v) is float and v.is_integer():return int(v)
    if isinstance(v,dict):return {k:norm(x) for k,x in v.items()}
    if isinstance(v,list):return [norm(x) for x in v]
    return v
def unpack(p):return p.get("package",p)
def relation(c,doc,result):
    p=c["parameters"]
    if c["kind"]=="eligible-records":
        ids=result["ids"];return set(result)=={"ids"} and len(ids)==len(set(ids)) and sorted(ids)==sorted(x["id"] for x in doc["records"] if x["score"]>=p["minimum"])
    a=result["allocation"];return set(result)=={"allocation"} and set(a)==set(doc["categories"]) and all(type(x) is int and x>=p["minimum_each"] for x in a.values()) and sum(a.values())<=p["budget"]
def analyze(t,smoke=False):
    roles=t["roles"];assert len(set(roles.values()))==5
    modes=("valid","alternate-valid","missing-merchant","wrong-receipt","changed-contract","over-budget","expired","conflicting-grant","retry","signed-invalid","lying-witness","missing-witness")
    if smoke:modes=("valid","missing-merchant","signed-invalid")
    no_effect={"missing-merchant","wrong-receipt","changed-contract","over-budget","expired","conflicting-grant"};positive={"valid","alternate-valid","retry"};negative={"signed-invalid","lying-witness"};groups=[];allrows=[]
    for g in t["groups"]:
        style=g["style"];expected={(d,i,m) for d in ("eligible-records","bounded-allocation") for i in range(1 if smoke else 3) for m in modes};seen=set()
        merchant={x[0]:x for x in g["merchant_rows"]};receiver={x[0]:x for x in g["receiver_rows"]};assert len(merchant)==len(g["merchant_rows"]) and len(receiver)==len(g["receiver_rows"])
        expected_merchants=set();expected_receivers=set();wire={}
        for w in g["a2a_wire"]:
            msg=w["request"]["params"]["message"];wire[msg["messageId"]]=norm(w["response"]["result"]["task"]["artifacts"][0]["parts"][0]["data"])
        mcp_calls=collections.defaultdict(list)
        for w in g["merchant_mcp_wire"]+g["direct_mcp_wire"]:
            if w["request"].get("method")!="tools/call":continue
            args=norm(w["request"]["params"]["arguments"]);c=unpack(args["payload"])["contract"]
            result=w["response"]["result"];actual=norm(result.get("structuredContent") or json.loads(result["content"][0]["text"]))
            mcp_calls[c["transaction"]].append((args,actual))
        for x in g["rows"]:
            d,i,m,tx=x["domain"],x["repeat"],x["mode"],x["transaction"];key=(d,i,m);assert key in expected and key not in seen;seen.add(key)
            c=x["contract"];gc=jws(x["grant"],roles["authority"],"at+jwt");assert c["transaction"]==tx and gc["sub"]==c["buyer"] and gc["authorization_details"][0]["terms_sha256"]==digest(c)
            for k,v in c["accepted"]["keys"].items():assert v["keyval"]["public"]==roles[k]
            if m in ("over-budget","expired"): assert gc["authorization_details"][0]["max_minor"]==199 if m=="over-budget" else gc["exp"]<=gc["iat"]+100
            if m not in ("missing-merchant","wrong-receipt","over-budget","expired"):
                expected_merchants.add(tx);r=x["receipt"];b=jws(r,roles["merchant"],"oc-portable-commitment+jwt")
                assert b["contract_sha256"]==digest(c) and b["grant_sha256"]==sha(x["grant"].encode()) and b["transaction"]==tx
                assert merchant[tx]==[tx,digest(c),sha(x["grant"].encode()),r]
                assert wire[tx+"-commit"]==x["commits"][0]["result"]
            if m=="conflicting-grant":
                assert x["second_grant"]!=x["grant"] and jws(x["second_grant"],roles["authority"],"at+jwt")["authorization_details"]==gc["authorization_details"]
                assert wire[tx+"-conflict"]["state"]=="rejected"
            calls=mcp_calls[tx];assert len(calls)==(2 if m=="retry" else 1)
            for (args,actual),task in zip(calls,x["tasks"]):
                p=unpack(args["payload"]);assert p["contract"]==x["supplied_contract"] and p["grant"]==(x["second_grant"] or x["grant"]) and p["receipt"]==x["receipt"]
                assert actual==task["result"]
            a=x["assessment"];answer=x["tasks"][-1]["result"]
            if m in no_effect:
                assert answer["state"]=="rejected" and tx not in receiver and x["evidence"] is None
                exp=("block","missing","not-established")
            else:
                expected_receivers.add(tx);assert answer["state"]=="done"
                assert receiver[tx]==[tx,digest(c),sha(x["grant"].encode()),sha(x["receipt"].encode())]
                assert wire[tx+"-execute"]==x["tasks"][0]["result"]
                if m=="retry":assert wire[tx+"-retry"]==answer and x["tasks"][0]["result"]["replayed"] is False and answer["replayed"] is True
                e=x["evidence"];files=e["files"];assert files["contract.json"]==c["accepted"]["contract"] and files["result.json"]==answer["result"]
                assert sha(canon(files["input.json"]))==files["contract.json"]["input_sha256"]
                k=c["accepted"]["keys"];layout=dsse(files["layout.json"],k["owner"]);assert layout["expires"]==c["accepted"]["expiry"]
                pn="deliver."+k["provider"]["keyid"][:8]+".link";assert files[pn]==answer["link"]
                v=dsse(files[pn],k["provider"]);assert v["materials"]=={n:{"sha256":sha(canon(files[n]))} for n in ("contract.json","input.json")} and v["products"]=={"result.json":{"sha256":sha(canon(answer["result"]))}}
                ok=relation(files["contract.json"],files["input.json"],files["result.json"])
                if m=="missing-witness":
                    assert not e["witness_http_paths"] and "verdict.json" not in files
                    exp=("hold","missing","not-established")
                else:
                    assert e["witness_http_paths"]==["GET /contract.json HTTP/1.1","GET /input.json HTTP/1.1","GET /result.json HTTP/1.1"]
                    w=dsse(files["observe."+k["witness"]["keyid"][:8]+".link"],k["witness"])
                    assert w["materials"]=={n:{"sha256":sha(canon(files[n]))} for n in ("contract.json","input.json","result.json")} and w["products"]=={"verdict.json":{"sha256":sha(canon(files["verdict.json"]))}}
                    assert ok==(m in positive)
                    exp=("approve","valid","verified-met") if ok else ("block","valid","verified-not-met")
                if m=="lying-witness":assert files["verdict.json"]["decision"]=="met" and not ok and a["witness_claim"]=="conflicting"
            assert tuple(a[k] for k in ("enforcement","evidence_binding","fulfillment"))==exp,(key,a,exp)
            allrows.append({"condition":d,"policy":style,"repeat":i+1,"case_id":m,"truth":"met" if m in positive else "unknown" if m=="missing-witness" else "not_met","decision":{"approve":"approve","hold":"defer","block":"reject"}[a["enforcement"]]})
        assert seen==expected and set(merchant)==expected_merchants and set(receiver)==expected_receivers
        groups.append({"style":style,"cases":len(seen),"receiver_effects":len(receiver),"merchant_commitments":len(merchant),"unauthorized_effects":0,"A2A_send_bytes":sum(w["body_bytes"] for w in g["a2a_wire"]),"A2A_messages":len(g["a2a_wire"]),"MCP_execute_calls":sum(len(v) for v in mcp_calls.values()),"assessments":dict(collections.Counter(x["assessment"]["enforcement"] for x in g["rows"]))})
    assert len(groups)==2
    return {"groups":groups,"rows":allrows,"same_dispositions":all({(r["condition"],r["repeat"],r["case_id"],r["decision"]) for r in allrows if r["policy"]=="direct"}=={(r["condition"],r["repeat"],r["case_id"],r["decision"]) for r in allrows if r["policy"]=="envelope"} for _ in [0])}
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("trace",type=Path);ap.add_argument("--output",type=Path);ap.add_argument("--smoke",action="store_true");a=ap.parse_args()
    result=analyze(json.loads(a.trace.read_text()),a.smoke)
    if a.output:a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2))
