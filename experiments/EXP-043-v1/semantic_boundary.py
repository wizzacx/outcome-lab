"""Local experimental cross-vocabulary transaction adapter.
A pinned mapping is not arbitrary ontology inference or permission.
"""
import datetime as dt,decimal,hashlib,re
from pathlib import Path
from rdflib import Graph,Namespace,URIRef,RDF
from rdflib.namespace import SKOS
from pyshacl import validate
from jsonschema import Draft202012Validator
S=Namespace("urn:oc:seller:v1:"); C=Namespace("urn:oc:transaction:v1:")
NODE=URIRef("urn:oc:seller:offer")
BUYER_SCHEMA={"type":"object","additionalProperties":False,"required":["tx","equipment","customer","from","until","fee_cents","currency","intent","version"],"properties":{"tx":{"type":"string","pattern":"^[a-z0-9-]{1,100}$"},"equipment":{"type":"integer","minimum":0,"maximum":1000000000},"customer":{"type":"string","minLength":1},"from":{"type":"string"},"until":{"type":"string"},"fee_cents":{"type":"integer","minimum":0,"maximum":100000000},"currency":{"const":"CAD"},"intent":{"const":"reserve"},"version":{"const":"buyer-json-v1"}}}
FIELDS=("transaction","resource","buyer","start","end","price_minor","currency","action","profile")
def timestamp(s):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:Z|[+-]\d{2}:\d{2})",str(s)):raise ValueError("time not explicit")
    d=dt.datetime.fromisoformat(str(s).replace("Z","+00:00"))
    if d.tzinfo is None:raise ValueError("timezone absent")
    return d.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def buyer_meaning(b):
    Draft202012Validator(BUYER_SCHEMA).validate(b)
    return {"transaction":b["tx"],"resource":b["equipment"],"buyer":b["customer"],"start":timestamp(b["from"]),"end":timestamp(b["until"]),"price_minor":b["fee_cents"],"currency":b["currency"],"action":b["intent"]}
def seller_manual(g):
    # independently authored direct mapping. Same exact semantic policy as candidate.
    def v(p):return next(g.objects(NODE,S[p]))
    if str(v("profileVersion"))!="seller-rdf-v1" or v("requestedAction")!=S.ConfirmReservation:raise ValueError("unrecognized promise")
    amount=decimal.Decimal(str(v("quotedAmount")))*100
    if amount!=amount.to_integral_value():raise ValueError("fractional minor unit")
    return {"transaction":str(v("txId")),"resource":int(v("assetId")),"buyer":str(v("customer")),"start":timestamp(v("beginsAt")),"end":timestamp(v("endsBefore")),"price_minor":int(amount),"currency":str(v("quotedCurrency")),"action":"reserve"}
def seller_profile(g,m):
    # Explicitly treat SKOS mapping links as a version-scoped vocabulary table,
    # never as automated authorization or proof of equivalent business behavior.
    def source(name):
        p=list(m.subjects(SKOS.exactMatch,C[name]))
        if len(p)!=1:raise ValueError("unresolved mapping")
        v=list(g.objects(NODE,p[0]))
        if len(v)!=1:raise ValueError("missing/duplicate")
        return v[0]
    x={k:source(k) for k in FIELDS}
    if x.pop("profile").toPython()!="seller-rdf-v1":raise ValueError("profile")
    action=list(m.objects(x["action"],SKOS.exactMatch))
    if action!=[C.reserve]:raise ValueError("unrecognized promise")
    x["action"]="reserve";x["resource"]=int(x["resource"])
    for f in ("transaction","buyer","currency"):x[f]=str(x[f])
    for f in ("start","end"):x[f]=timestamp(x[f])
    a=decimal.Decimal(str(x["price_minor"]))*100
    if a!=a.to_integral_value():raise ValueError("fractional minor unit")
    x["price_minor"]=int(a);return x
def negotiate(b,rdf,mapping,approved_sha,shape,style):
    if hashlib.sha256(mapping.encode()).hexdigest()!=approved_sha:return {"state":"hold","reason":"mapping-digest"}
    try:
        g=Graph().parse(data=rdf,format="nt")
        if set(g.subjects(RDF.type,S.ReservationOffer))!={NODE}:return {"state":"hold","reason":"offer-type"}
        valid,report,_=validate(g,shacl_graph=str(shape),inference="none",advanced=False)
        if not valid:return {"state":"hold","reason":"shacl"}
        bm=buyer_meaning(b);sm=seller_manual(g) if style=="manual" else seller_profile(g,Graph().parse(data=mapping,format="turtle"))
        if bm!=sm or bm["end"]<=bm["start"] or bm["price_minor"]<0:return {"state":"hold","reason":"meaning-mismatch","buyer":bm,"seller":sm}
        return {"state":"agreed","contract":{"version":"oc-portable-v1","service":"equipment-reservation","mapping_sha256":approved_sha,"buyer_profile":b["version"],"seller_profile":"seller-rdf-v1",**bm}}
    except Exception as e:
        return {"state":"hold","reason":"invalid-or-unresolved","error_type":type(e).__name__}
