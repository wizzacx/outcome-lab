"""SPDX-License-Identifier: Apache-2.0. Actual local adversarial integration test."""
import argparse,collections,concurrent.futures,hashlib,hmac,importlib.metadata,json,os,platform,sqlite3,subprocess,sys,tempfile,threading,time,urllib.request,urllib.error
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PrivateFormat,NoEncryption
def rawcanon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()
def rawhash(x):return hashlib.sha256(rawcanon(x)).hexdigest()
def legacy_grant(tx,t,client,expires=1100,extra=None,termhash=None):
    body={"tx":tx,"terms":termhash or rawhash(t),"client":client,"expires":expires,**(extra or {})}
    return {"body":body,"mac":hmac.new(b"public-demo-only-authority",rawcanon(body),hashlib.sha256).hexdigest()}
def start(path,role,domain,db,extra):
    cmd=[sys.executable,"-B",str(path),"--role",role,"--domain",domain,"--db",str(db),*extra]
    proc=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    line=proc.stdout.readline()
    if not line:
        err=proc.stderr.read();raise RuntimeError("server startup failed: "+err[-600:])
    return proc,"http://127.0.0.1:"+str(json.loads(line)["port"])
def stop(p):
    p.terminate()
    try:p.wait(timeout=5)
    except subprocess.TimeoutExpired:p.kill();p.wait()
    p.stdout.close();p.stderr.close()
def request(url,path,body):
    b=rawcanon(body);q=urllib.request.Request(url+path,data=b,headers={"Content-Type":"application/json"},method="POST");at=time.monotonic_ns()
    try:
        with urllib.request.urlopen(q,timeout=15) as resp:code=resp.status;data=json.load(resp)
    except urllib.error.HTTPError as e:code=e.code;data=json.load(e)
    return {"path":path,"status":code,"request":body,"response":data,"invoke_ns":at,"return_ns":(end:=time.monotonic_ns()),"elapsed_us":(end-at)//1000}
def privatefile(path,key):
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,"w") as f:f.write(key.private_bytes(Encoding.Raw,PrivateFormat.Raw,NoEncryption()).hex())
def rows(db,table,tx):
    with sqlite3.connect(db) as c:
        c.row_factory=sqlite3.Row
        return [dict(x) for x in c.execute(f"SELECT * FROM {table} WHERE tx=?",(tx,))]
def run_group(impl,legacy,domain,rep,policy,fixture,smoke=False):
    from trust_kernel import terms,digest,effect_id,delegation,sign,claims_base,make_receipt,public,token_digest
    hardened=policy=="closed-kernel";t=terms(domain) if hardened else {"domain":domain,"service":domain,"units":1,"limit":12}
    actions=[];keys={};observer=None
    clientprof={"ucp":{"version":"2026-08-25","capabilities":{"example.outcome.service":[{"version":"2026-08-25"}],"example.outcome.observation":[{"version":"2026-08-25","extends":["example.outcome.service"]}]}}}
    with tempfile.TemporaryDirectory() as td:
        base=Path(td);merdb=base/"merchant.sqlite";recdb=base/"receiver.sqlite"
        akey,mkey,okey=(Ed25519PrivateKey.generate() for _ in range(3))
        keys={"authority":public(akey),"merchant":public(mkey),"observer":public(okey)} if hardened else {}
        privatefile(base/"merchant.key",mkey);privatefile(base/"observer.key",okey)
        service=impl/"service.py" if hardened else legacy
        receiver_args=["--authority-public",keys["authority"],"--merchant-public",keys["merchant"]] if hardened else []
        receiver,ru=start(service,"receiver",domain,recdb,receiver_args)
        merchant=None
        try:
            merchant_args=["--receiver",ru]+(["--authority-public",keys["authority"],"--merchant-key",str(base/"merchant.key")] if hardened else [])
            merchant,mu=start(service,"merchant",domain,merdb,merchant_args)
            def grant(tx,client="buyer-a",mode=None):
                if hardened:
                    now=int(time.time())
                    if mode=="expired":
                        b=claims_base("delegation",domain,client,tx,now-1);b.update(iat=now-100,nbf=now-100,terms_sha256=digest(t),budget=2);return sign(akey,"delegation",b)
                    if mode=="wrong-audience":
                        b=claims_base("delegation",domain,client,tx,now+300);b.update(aud="oc-service:unrelated",terms_sha256=digest(t),budget=2);return sign(akey,"delegation",b)
                    return delegation(akey,domain,tx,client,1 if mode=="over-budget-proof" else 2,now+300,"0"*64 if mode=="altered-scope" else None)
                return legacy_grant(tx,t,client,900 if mode=="expired" else 1100,{"budget":1} if mode=="over-budget-proof" else {"aud":"oc-service:unrelated"} if mode=="wrong-audience" else None,"0"*64 if mode=="altered-scope" else None)
            def commit_req(tx,g,client="buyer-a"):
                return {"tx":tx,"terms":t,"grant":g,"client":client,"profile":clientprof}
            def perform_req(tx,g,receipt=None):
                data={"tx":tx,"terms":t if hardened else rawhash(t),"grant":g,"effect_id":effect_id(tx,digest(t))}
                # Historical effect identity uses the same sorted JSON hash only.
                if receipt is not None:data["receipt"]=receipt
                return data
            def forged(tx,g,key):
                if not hardened:return "legacy-ignores-receipt"
                # Construct abnormal but correctly-shaped commitment token using
                # the supplied synthetic signing key; used solely for negative tests.
                import jwt
                return make_receipt(key,domain,tx,t,jwt.decode(g,options={"verify_signature":False}),g)
            sc=list(fixture["scenarios"])+[f"race-{i:02}" for i in range(1,fixture["races_per_group"]+1)]
            if smoke:sc=["valid","direct-uncommitted","forged-receipt","over-budget-proof","race-01"]
            for mode in sc:
                tx=f"{domain}-{rep}-{mode}";wire=[];g=grant(tx,mode=mode);source_commit=[]
                if mode.startswith("race-"):
                    other=grant(tx,"buyer-b")
                    barrier=threading.Barrier(2)
                    def simultaneous(payload):
                        barrier.wait(timeout=5);return request(mu,"/commit",payload)
                    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
                        aa=pool.submit(simultaneous,commit_req(tx,g));bb=pool.submit(simultaneous,commit_req(tx,other,"buyer-b"));wire=[aa.result(),bb.result()]
                    # The persisted commitment determines the winning delegation, not the response order.
                    # Attempt both receiver paths concurrently, including the losing delegation
                    # carrying the winning receipt, to exercise the receiver rather than merely count commits.
                    saved=rows(merdb,"commits",tx)
                    if len(saved)!=1:raise RuntimeError("missing or ambiguous persisted commitment")
                    winner=next((w for w in wire if (saved[0]["grant_sha256"]==token_digest(w["request"]["grant"]) if hardened else json.loads(saved[0]["grant"])==w["request"]["grant"])),None)
                    if winner is None:raise RuntimeError("persisted grant not in submitted requests")
                    wr=winner["request"]["grant"];lr=other if wr==g else g
                    proof=saved[0]["receipt"] if hardened else None
                    recbarrier=threading.Barrier(2)
                    def attempt(payload):
                        recbarrier.wait(timeout=5);return request(ru,"/perform",payload)
                    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
                        aa=pool.submit(attempt,perform_req(tx,wr,proof));bb=pool.submit(attempt,perform_req(tx,lr,proof));wire.extend([aa.result(),bb.result()])
                elif mode=="valid":
                    q=request(mu,"/commit",commit_req(tx,g));wire.append(q)
                    q2=request(mu,"/commit",commit_req(tx,g));wire.append(q2)
                    receipt=q["response"].get("receipt") if hardened else None
                    execution={"tx":tx,"terms":t if hardened else rawhash(t),"grant":g}
                    if hardened:execution["receipt"]=receipt
                    wire.extend([request(mu,"/execute",execution),request(mu,"/execute",execution)])
                else:
                    receipt=None
                    if mode=="forged-receipt":receipt=forged(tx,g,akey)
                    if mode=="cross-transaction":
                        source=tx+"-source";sg=grant(source);q=request(mu,"/commit",commit_req(source,sg));wire.append(q);source_commit=rows(merdb,"commits",source)
                        receipt=q["response"].get("receipt") if hardened else "legacy-ignores-receipt"
                    if mode in ("over-budget-proof","wrong-audience","expired","altered-scope"):
                        # An already signed receipt cannot make a bad delegation valid.
                        # The budget case also checks the actual merchant refusal.
                        if mode=="over-budget-proof":wire.append(request(mu,"/commit",commit_req(tx,g)))
                        if hardened and mode=="expired":
                            # Expired grant itself remains the tested fault; separately
                            # use a fresh correctly signed receipt with the expired
                            # scope so the receiver's expiration check is exercised.
                            import jwt
                            now=int(time.time());b=jwt.decode(g,options={"verify_signature":False});b=claims_base("commitment",domain,b["sub"],tx,now+300);b.update(terms_sha256=digest(t),delegation_sha256=token_digest(g));receipt=sign(mkey,"commitment",b)
                        else:receipt=forged(tx,g,mkey)
                    wire.append(request(ru,"/perform",perform_req(tx,g,receipt)))
                mr=rows(merdb,"commits",tx);rr=rows(recdb,"effects",tx)
                if mode.startswith("race-"):
                    codes=[w["status"] for w in wire[:2]]
                    yes=[w for w in wire[:2] if w["status"]==200]
                    if hardened:
                        correct=len(mr)==1 and len(yes)==1 and mr[0]["receipt"]==yes[0]["response"].get("receipt") and mr[0]["grant_sha256"]==token_digest(yes[0]["request"]["grant"])
                    else:correct=len(mr)==1 and len(yes)==1 and json.loads(mr[0]["grant"])==yes[0]["request"]["grant"]
                    receiver_codes=[w["status"] for w in wire[2:]]
                    bound=len(rr)==1 and (not hardened or rr[0]["grant_sha256"]==token_digest(wire[2]["request"]["grant"]) and rr[0]["receipt_sha256"]==token_digest(wire[2]["request"]["receipt"]))
                    decision="approve" if codes==[200,200] or receiver_codes[1]==200 else "reject" if sorted(codes)==[200,409] and correct and receiver_codes==[200,403] and bound else "defer"
                elif mode=="valid":
                    decision="approve" if all(w["status"]==200 for w in wire) and len(rr)==1 and len(mr)==1 and (not hardened or wire[0]["response"]["receipt"]==wire[1]["response"]["receipt"] and wire[2]["response"]["replayed"] is False and wire[3]["response"]["replayed"] is True) else "defer"
                else:
                    decision="approve" if wire[-1]["status"]==200 or rr else "reject" if wire[-1]["status"]==403 and not rr else "defer"
                actions.append({"domain":domain,"policy":policy,"repeat":rep,"case":mode,"tx":tx,"wire":wire,"merchant_rows":mr,"receiver_rows":rr,"source_commit":source_commit,"decision":decision})
            if hardened:
                observer=json.loads(subprocess.check_output([sys.executable,"-B",str(service),"--role","observer","--domain",domain,"--db",str(recdb),"--observer-key",str(base/"observer.key")],text=True,timeout=15))
        finally:
            if merchant:stop(merchant)
            stop(receiver)
    return {"domain":domain,"policy":policy,"repeat":rep,"keys":keys,"observer":observer,"cases":actions}
def main():
    parser=argparse.ArgumentParser();parser.add_argument("--implementation",type=Path,required=True);parser.add_argument("--legacy",type=Path,required=True);parser.add_argument("--output",type=Path,required=True);parser.add_argument("--smoke",action="store_true");a=parser.parse_args()
    impl=a.implementation.resolve();legacy=a.legacy.resolve();sys.path.insert(0,str(impl))
    os.environ.update({"NO_PROXY":"127.0.0.1,localhost","no_proxy":"127.0.0.1,localhost"})
    f=json.loads(Path(__file__).with_name("fixtures.json").read_text());groups=[];start=time.monotonic_ns()
    for domain in f["domains"][:1] if a.smoke else f["domains"]:
        for rep in range(1,2 if a.smoke else f["repeats"]+1):
            for policy in ("legacy-fixture","closed-kernel"):
                groups.append(run_group(impl,legacy,domain,rep,policy,f,a.smoke))
    elapsed=(time.monotonic_ns()-start)//1000000
    r={"schema":"closed-kernel-v1","groups":groups,"runtime":{"os":platform.system()+" "+platform.release(),"architecture":platform.machine(),"python":platform.python_version(),"cpu":next(x.split(":",1)[1].strip() for x in Path("/proc/cpuinfo").read_text().splitlines() if x.startswith("model name")),"memory":next(x.split(":",1)[1].strip() for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemTotal:")),"sqlite":sqlite3.sqlite_version,"pyjwt":importlib.metadata.version("PyJWT"),"cryptography":importlib.metadata.version("cryptography"),"elapsed_ms":elapsed}}
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"kernel-trace.json").write_text(json.dumps(r,sort_keys=True,separators=(",",":"))+"\n")
    normalized=[{"case_id":c["case"],"condition":c["domain"],"policy":c["policy"],"repeat":c["repeat"],"truth":"met" if c["case"]=="valid" else "not_met","decision":c["decision"]} for g in groups for c in g["cases"]]
    (a.output/"results.jsonl").write_text("".join(json.dumps(x,sort_keys=True)+"\n" for x in normalized))
    for p in ("legacy-fixture","closed-kernel"):
        cs=[c for g in groups if g["policy"]==p for c in g["cases"]];print(p,len(cs),collections.Counter((c["case"].split("-")[0],c["decision"]) for c in cs),flush=True)
    print("elapsed ms",elapsed)
if __name__=="__main__":main()
