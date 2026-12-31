"""Independent historical auditor. Re-evaluate data shape, mapping meaning,
cryptographic bindings, observed read and durable scheduler state, not live
token expiry or a prewritten fulfillment report. Test only synthetic state.
"""
import argparse,base64,collections,datetime,decimal,hashlib,json,re
from pathlib import Path
from rdflib import Graph,Namespace,RDF,URIRef
from pyshacl import validate
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.exceptions import InvalidSignature
import rfc8785
S=Namespace("urn:oc:seller:v1:")
NODE=URIRef("urn:oc:seller:offer")
MODES=("equivalent","adjacent","other-resource","retry","overlap","tentative","pickup-intent","unknown-profile","missing-field","duplicate-field","currency","minor-unit","resource","interval","naive-time","tampered-mapping","missing-merchant","wrong-receipt","over-budget","missing-observation","false-pickup","tampered-observation")
AMBIGUOUS={"tentative","pickup-intent","unknown-profile","missing-field","duplicate-field","currency","minor-unit","resource","interval","naive-time","tampered-mapping"}
POS={"equivalent","adjacent","other-resource","retry"}
BLOCK={"overlap","missing-merchant","wrong-receipt","over-budget"}
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(x):return sha(rfc8785.dumps(x))
def b64(x):return base64.urlsafe_b64decode(x+"="*(-len(x)%4))
def signed(t,key,typ):
 a,b,s=t.split(".");assert json.loads(b64(a))=={"alg":"EdDSA","typ":typ}
 Ed25519PublicKey.from_public_bytes(bytes.fromhex(key)).verify(b64(s),(a+"."+b).encode());return json.loads(b64(b))
def datetime_utc(s):
 if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(Z|[+-][0-9]{2}:[0-9]{2})",str(s)):raise ValueError()
 return datetime.datetime.fromisoformat(str(s).replace("Z","+00:00")).astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def meaning(b,rdf,shape,mh,rowhash):
 if mh!=rowhash:return None
 try:
    g=Graph().parse(data=rdf,format="nt")
    shape_graph=Graph().parse(data=shape,format="turtle")
    if set(g.subjects(RDF.type,S.ReservationOffer))!={NODE} or not validate(g,shacl_graph=shape_graph,inference="none",advanced=False)[0]:return None
    v=lambda p:next(g.objects(NODE,S[p]))
    if v("requestedAction")!=S.ConfirmReservation or str(v("profileVersion"))!="seller-rdf-v1":return None
    x=(str(v("txId")),int(v("assetId")),str(v("customer")),datetime_utc(v("beginsAt")),datetime_utc(v("endsBefore")),decimal.Decimal(str(v("quotedAmount")))*100,str(v("quotedCurrency")))
    y=(b["tx"],b["equipment"],b["customer"],datetime_utc(b["from"]),datetime_utc(b["until"]),b["fee_cents"],b["currency"])
    if x!=y or y[3]>=y[4] or b["intent"]!="reserve" or b["version"]!="buyer-json-v1":return None
    return {"version":"oc-portable-v1","service":"equipment-reservation","mapping_sha256":mh,"buyer_profile":"buyer-json-v1","seller_profile":"seller-rdf-v1",**dict(zip(("transaction","resource","buyer","start","end","price_minor","currency"),y)),"action":"reserve"}
 except (ValueError,TypeError,KeyError,StopIteration):return None
def verify_proof(c,g,r,roles,budget=True):
    a=signed(g,roles["authority"],"at+jwt")
    assert a["iss"]=="https://authority.example.invalid" and a["aud"]=="https://merchant.example.invalid" and a["sub"]==c["buyer"]
    d=a["authorization_details"][0];assert d["terms_sha256"]==digest(c) and d["identifier"]==c["transaction"] and d["actions"]==["commit","execute"] and d["currency"]==c["currency"] and (d["max_minor"]>=c["price_minor"])==budget
    if r:
        p=signed(r,roles["merchant"],"oc-portable-commitment+jwt")
        assert p["contract_sha256"]==digest(c) and p["grant_sha256"]==sha(g.encode()) and p["transaction"]==c["transaction"] and p["sub"]==c["buyer"]
def assess(c,r,proof,roles):
    if proof is None:return ("hold","not-established")
    try:Ed25519PublicKey.from_public_bytes(bytes.fromhex(roles["scheduler"])).verify(bytes.fromhex(proof["signature"]),rfc8785.dumps(proof["body"]))
    except (InvalidSignature,ValueError):return ("block","not-established")
    expected={"kind":"reservation-confirmed","transaction":c["transaction"],"contract_sha256":digest(c),"receipt_sha256":sha(r.encode()),"resource":c["resource"],"start":c["start"],"end":c["end"],"active":True}
    return ("approve","verified-met") if proof["body"]==expected else ("block","not-established")
def durable(c,g,r):return [c["transaction"],c["resource"],digest(c),sha(g.encode()),sha(r.encode()),c["start"],c["end"],True]
def analyze(t):
    roles=t["roles"];assert t["schema"]=="semantic-reservation-v1" and len(set(roles.values()))==3
    mh=sha(t["mapping"].encode());assert mh==t["mapping_sha256"];summ=[];rows=[];profiles=set()
    for group in t["groups"]:
        style=group["style"];assert style in ("manual","profile") and style not in profiles;profiles.add(style)
        db={r[0]:r for r in group["scheduler_rows"]};assert len(db)==len(group["scheduler_rows"]);effects=set();seeds=set();seen=set();counters=collections.Counter()
        for row in group["rows"]:
            rep,mode,tx=row["repeat"],row["mode"],row["tx"];assert mode in MODES and rep in range(3) and (rep,mode) not in seen;seen.add((rep,mode))
            h=row["mapping_sha256"];assert h==(sha(t["mapping"].replace("skos:exactMatch c:reserve","skos:closeMatch c:reserve").encode()) if mode=="tampered-mapping" else mh)
            c=meaning(row["buyer"],row["seller_rdf"],t["shape"],mh,h)
            assert row["buyer"]["tx"]==tx
            if mode in ("adjacent","overlap","other-resource"):seeds.add("seed-"+tx);assert "seed-"+tx in db
            if c is None:
                assert mode in AMBIGUOUS and row["negotiation"]["state"]=="hold" and row["wire"]==[] and row["grant"] is None and tx not in db
                observed=("hold","not-established");counters["semantic_holds"]+=1
            else:
                assert mode not in AMBIGUOUS and row["negotiation"]["contract"]==c
                g,r=row["grant"],row["receipt"];wire=row["wire"];assert wire[0]["request"]=={"contract":c,"grant":g,"receipt":r} and wire[0]["path"]=="/reserve"
                if mode=="wrong-receipt":
                    verify_proof(c,g,None,roles);p=signed(r,roles["authority"],"oc-portable-commitment+jwt");assert p["contract_sha256"]==digest(c)
                else:verify_proof(c,g,r,roles,mode!="over-budget")
                if mode=="missing-merchant":assert r==""
                if mode=="over-budget":assert row["commitment"]["state"]=="blocked"
                if mode in BLOCK:
                    assert wire[0]["response"]["state"]=="blocked" and tx not in db
                    if mode=="overlap":assert wire[0]["response"]["sqlstate"]=="23P01";counters["overlap_refused"]+=1
                    else:assert wire[0]["response"]["reason"]=="authority-or-commitment"
                    observed=("block","not-established")
                else:
                    assert wire[0]["response"]=={"state":"reserved","replayed":False} and db[tx]==durable(c,g,r);effects.add(tx)
                    if mode=="retry":assert wire[1]["request"]==wire[0]["request"] and wire[1]["response"]=={"state":"reserved","replayed":True};counters["idempotent_retries"]+=1
                    if mode=="missing-observation":assert row["delivered_proof"] is None and len(wire)==1
                    else:
                        assert wire[-1]["path"]=="/booking/"+tx and wire[-1]["status"]==200 and assess(c,r,wire[-1]["response"],roles)==("approve","verified-met")
                        if mode in POS:assert row["delivered_proof"]==wire[-1]["response"]
                    observed=assess(c,r,row["delivered_proof"],roles)
                    if mode=="false-pickup":assert row["delivered_proof"]["body"]["kind"]=="pickup-confirmed"
                    if mode in ("false-pickup","tampered-observation"):assert observed==("block","not-established");counters["invalid_evidence_blocks"]+=1
            assert row["assessment"]["enforcement"]==observed[0] and row["assessment"]["booking"]==observed[1] and row["assessment"]["pickup"]=="not-established"
            gold="met" if mode in POS else "unknown" if mode in AMBIGUOUS or mode=="missing-observation" else "not_met"
            decision={"approve":"approve","hold":"defer","block":"reject"}[observed[0]]
            counters[observed[0]]+=1;rows.append({"condition":"reservation","policy":style,"repeat":rep+1,"case_id":mode,"truth":gold,"decision":decision})
        assert len(seen)==3*len(MODES) and len(group["race_pairs"])==3
        for pair in group["race_pairs"]:
            assert len(pair["wire"])==len(pair["requests"])==2
            results=[]
            for req,w in zip(pair["requests"],pair["wire"]):
                c,g,r=req["contract"],req["grant"],req["receipt"];verify_proof(c,g,r,roles);assert w["request"]==req
                tx=c["transaction"]
                if w["response"]["state"]=="reserved":assert db[tx]==durable(c,g,r);effects.add(tx)
                else:assert w["response"]["sqlstate"]=="23P01" and tx not in db
                results.append(w["response"]["state"])
            assert sorted(results)==["blocked","reserved"]
            counters["race_pairs_safe"]+=1
            counters["race_calls_overlap"]+=int(max(w["invoke_ns"] for w in pair["wire"])<=min(w["return_ns"] for w in pair["wire"]))
        assert set(db)==effects|seeds
        summ.append({"style":style,"cases":len(seen),"semantic_holds":counters["semantic_holds"],"approved":counters["approve"],"blocked":counters["block"],"held":counters["hold"],"booking_effects_excluding_seeds":len(effects),"seed_rows":len(seeds),"unauthorized_effects":0,"overlap_refused":counters["overlap_refused"],"race_pairs_safe":counters["race_pairs_safe"],"race_calls_overlap":counters["race_calls_overlap"],"idempotent_retries":counters["idempotent_retries"],"invalid_evidence_blocks":counters["invalid_evidence_blocks"],"pickup_verified":0})
    assert profiles=={"manual","profile"}
    return {"groups":summ,"rows":rows,"same_dispositions":{(r["repeat"],r["case_id"],r["decision"]) for r in rows if r["policy"]=="manual"}=={(r["repeat"],r["case_id"],r["decision"]) for r in rows if r["policy"]=="profile"}}
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("trace",type=Path);p.add_argument("--output",type=Path);a=p.parse_args();r=analyze(json.loads(a.trace.read_text()))
 if a.output:a.output.write_text(json.dumps(r,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:v for k,v in r.items() if k!="rows"},indent=2))
