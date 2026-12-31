"""Ordinary Python client; independently implemented from the JavaScript client."""
import hashlib,hmac,json,sys,urllib.request,urllib.error,time
CAP="example.outcome.service";EXT="example.outcome.observation";VERSION="2026-08-25"
PRED="https://example.invalid/outcome/fulfillment/v1"
def encode(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()
def hashv(v):return hashlib.sha256(encode(v)).hexdigest()
def check(packet,role,tx,termhash,domain):
    try:
        body=packet["body"];mac=hmac.new(("public-demo-only-"+role).encode(),encode(body),hashlib.sha256).hexdigest()
        if not hmac.compare_digest(mac,packet["mac"]):return None
        if body["_type"]!="https://in-toto.io/Statement/v1" or body["predicateType"]!=PRED or body["subject"]!=[{"name":"commitment","digest":{"sha256":termhash}}]:return None
        p=body["predicate"]
        return p["status"] if p["tx"]==tx and p["domain"]==domain and p["status"] in ("met","not_met") else None
    except (KeyError,TypeError):return None
def run(args):
    events=[];m=args["merchant"];r=args["receiver"];tx=args["tx"];t=args["terms"];g=args["grant"]
    if not all(x.startswith("http://127.0.0.1:") for x in (m,r)):raise ValueError("loopback only")
    def req(origin,path,payload=None):
        b=None if payload is None else encode(payload);start=time.perf_counter_ns()
        q=urllib.request.Request(origin+path,data=b,headers={"Content-Type":"application/json"} if b else {})
        try:
            with urllib.request.urlopen(q,timeout=5) as res:status=res.status;raw=res.read()
        except urllib.error.HTTPError as res:status=res.code;raw=res.read()
        body=raw.decode() if path=="/" else json.loads(raw)
        events.append({"path":path,"status":status,"request_bytes":len(b or b""),"response_bytes":len(raw),"elapsed_us":(time.perf_counter_ns()-start)//1000,"body":body})
        return status,body
    def done(decision):
        return {"decision":decision,"events":events}
    status,html=req(m,"/")
    if status!=200 or 'href="/profile"' not in html:return done("defer")
    status,prof=req(m,"/profile")
    if status!=200 or prof["service"]!=args["domain"]:return done("defer")
    caps={CAP:[{"version":VERSION}],EXT:[{"version":VERSION,"extends":[CAP]}]}
    if args["mode"]=="orphan-extension":del caps[CAP]
    clientprof={"ucp":{"version":"2025-01-01" if args["mode"]=="unsupported-version" else VERSION,"capabilities":caps}}
    status,active=req(m,"/negotiate",{"profile":clientprof})
    if status!=200 or CAP not in active.get("capabilities",{}):return done("reject")
    if args["mode"]=="altered-terms":t={**t,"units":2}
    status,commit=req(m,"/commit",{"tx":tx,"terms":t,"grant":g,"client":args["client"],"profile":clientprof})
    if status!=200:return done("reject")
    fingerprint=hashv(t)
    if commit["terms"]!=fingerprint or commit["tx"]!=tx:return done("defer")
    execbody={"tx":tx,"terms":fingerprint,"grant":g,"lose_response":args["mode"]=="lost-response"}
    status,merchant=req(m,"/execute",execbody)
    if status==503:
        execbody["lose_response"]=False
        status,merchant=req(m,"/execute",execbody)
    if status!=200:return done("defer")
    mode_to_fault={"missing-observation":"missing","wrong-subject":"wrong-subject","bad-signature":"bad-signature","conflicting-observation":"conflict"}
    status,observed=req(r,"/observe",{"tx":tx,"fault":mode_to_fault.get(args["mode"],"none")})
    claim=check(merchant,"merchant",tx,fingerprint,args["domain"])
    if claim is None:return done("defer")
    if args["policy"]=="merchant-signed":return done("approve" if claim=="met" else "reject")
    obs=check(observed,"observer",tx,fingerprint,args["domain"]) if status==200 else None
    return done("defer" if obs is None or obs!=claim else ("approve" if obs=="met" else "reject"))
if __name__=="__main__":print(json.dumps(run(json.load(sys.stdin)),sort_keys=True,separators=(",",":")))
