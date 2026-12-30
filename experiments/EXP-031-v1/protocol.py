"""EXP-031 toy wire contract. Test-only fixed MAC keys, not real security."""
import hashlib,hmac,json
FIXTURE_KEYS={r:("public-fixture-"+r).encode() for r in ("buyer","merchant","observer-a","observer-b")}
ROLES={"observer-a","observer-b"}
def canonical(obj):return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()
def digest(obj):return hashlib.sha256(canonical(obj)).hexdigest()
def sign(role,body):return {"issuer":role,"body":body,"tag":hmac.new(FIXTURE_KEYS[role],canonical(body),hashlib.sha256).hexdigest()}
def valid(o,role):
    if not isinstance(o,dict) or set(o)!={"issuer","body","tag"} or o["issuer"]!=role or role not in FIXTURE_KEYS or not isinstance(o["body"],dict) or not isinstance(o["tag"],str):return False
    return hmac.compare_digest(o["tag"],sign(role,o["body"])["tag"])
def receipt_only(x):
    r=x.get("receipt")
    if not isinstance(r,dict):return "defer"
    return {"complete":"approve","failed":"reject"}.get(r.get("body",{}).get("status"),"defer")
def bound_evidence(x):
    # Time and requester identity are fixture-provided; not authenticated network identity.
    try:
        profile=x["profile"]
        if profile["origin"]!=x["expected_origin"] or profile["service"]!=x["expected_service"] or not profile["opt_in"]:return "reject"
        a,c,r=x["authorization"],x["commitment"],x["receipt"]
        if not (valid(a,"buyer") and valid(c,"merchant") and valid(r,"merchant")):return "reject"
        auth,commit,receipt=a["body"],c["body"],r["body"]
        terms=commit["terms"]
        if terms["origin"]!=profile["origin"] or terms["service"]!=profile["service"] or terms["artifact"]!=profile["artifact"]:return "reject"
        if auth["scope"]!="perform-synthetic-service" or auth["terms_hash"]!=digest(terms) or commit["authorization_hash"]!=digest(a):return "reject"
        if not auth["not_before"]<=commit["accepted_tick"]<auth["not_after"] or not commit["accepted_tick"]<=receipt["event_tick"]<=x["clock"]:return "reject"
        if receipt["transaction"]!=commit["transaction"] or receipt["commitment_hash"]!=digest(c):return "reject"
        if receipt["status"] not in {"complete","failed","partial"}:return "reject"
        seen=set();independent=[]
        for att in x["evidence"]:
            role=att.get("issuer")
            if role not in ROLES or not valid(att,role):return "reject"
            key=digest(att)
            if key in seen:continue
            seen.add(key)
            e=att["body"]
            if e["transaction"]!=commit["transaction"] or e["commitment_hash"]!=digest(c) or e["artifact"]!=terms["artifact"]:return "reject"
            if not receipt["event_tick"]<=e["event_tick"]<=x["clock"]:return "reject"
            if e["status"] not in {"complete","failed","partial"}:return "reject"
            # Only self-declared source lineage; hidden dependencies remain unobservable.
            if e["source"]==receipt["source"]:continue
            independent.append(e["status"])
        if not independent or len(set(independent))!=1 or independent[0]!=receipt["status"]:return "defer"
        return {"complete":"approve","failed":"reject","partial":"defer"}[independent[0]]
    except (KeyError,TypeError,ValueError,AttributeError):return "reject"
