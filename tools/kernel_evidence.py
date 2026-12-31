"""Audit frozen EXP-038 traces independently of the network runner and service.

Only fixture data, never imported experiment code. Evidence is local synthetic
execution, not physical fulfillment. Verify historical signatures offline:
expiry is evaluated by runtime and elapsed capture; not against today's clock.
"""
import base64,collections,hashlib,hmac,json
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

def audit(folder,cfg,base,require,readj,parse,jtext):
    p=folder/"kernel-trace.json"
    if not p.exists():
        require(not folder.name.startswith("EXP-038-"),"closed kernel trace missing")
        return base
    def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
    def h(x):return hashlib.sha256(canonical(x)).hexdigest()
    def th(x):return hashlib.sha256(x.encode("ascii")).hexdigest()
    def decode(s):return base64.urlsafe_b64decode(s+"="*(-len(s)%4))
    def token(v,key,typ):
        a,b,s=v.split(".")
        require(parse(decode(a).decode())=={"alg":"EdDSA","typ":"oc-"+typ+"+jwt"},"wrong JWT algorithm/type")
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(key)).verify(decode(s),(a+"."+b).encode())
        return parse(decode(b).decode())
    def signed(g):
        require(hmac.compare_digest(g["mac"],hmac.new(b"public-demo-only-authority",canonical(g["body"]),hashlib.sha256).hexdigest()),"legacy grant signature mismatch")
        return g["body"]
    def baseclaim(b,kind,d,tx,client):
        iss={"delegation":"oc-authority","commitment":"oc-merchant:"+d,"observation":"oc-observer:"+d}[kind]
        aud={"delegation":"oc-service:"+d,"commitment":"oc-receiver:"+d,"observation":"oc-verifier:"+d}[kind]
        require((b["iss"],b["aud"],b["sub"],b["jti"],b["tx"])==(iss,aud,client,tx,tx),"JWT role/binding mismatch")
        require(type(b["iat"]) is type(b["nbf"]) is type(b["exp"]) is int and b["iat"]<=b["nbf"]<b["exp"] and b["exp"]-b["iat"]<=600,"JWT clock scope")
    r=readj(p);f=readj(folder/"fixtures.json")
    require(r["schema"]=="closed-kernel-v1" and r["runtime"]["pyjwt"]=="2.13.0" and r["runtime"]["cryptography"]=="50.0.0","runtime mismatch")
    require(f["domains"]==cfg["conditions"] and f["seeds"]==cfg["seeds"] and f["repeats"]==cfg["repeats"],"design mismatch")
    modes=f["scenarios"]+[f"race-{i:02}" for i in range(1,f["races_per_group"]+1)]
    rows=[];seen=set();summary=[];all_keys=set()
    for group in r["groups"]:
        d,pol,rep=group["domain"],group["policy"],group["repeat"];k=(d,pol,rep)
        require(k not in seen and d in f["domains"] and pol in (cfg["baseline"],cfg["candidate"]) and 1<=rep<=f["repeats"],"invalid group");seen.add(k)
        hard=pol==cfg["candidate"];keys=group["keys"];observer=group["observer"]
        if hard:
            require(set(keys)=={"authority","merchant","observer"} and len(set(keys.values()))==3 and not all_keys.intersection(keys.values()),"role key reuse")
            all_keys.update(keys.values())
            require(observer["public"]==keys["observer"],"wrong observer")
        else:require(keys=={} and observer is None,"legacy unexpected keys")
        t={"domain":d,"service":d,"units":1,"limit":12,**({"cost":2} if hard else {})};fp=h(t)
        counts=collections.Counter();expected_obs={}
        require([c["case"] for c in group["cases"]]==modes,"incomplete frozen scenario grid")
        for c in group["cases"]:
            mode=c["case"];tx=c["tx"];w=c["wire"];mr=c["merchant_rows"];rr=c["receiver_rows"]
            require(c["domain"]==d and c["policy"]==pol and c["repeat"]==rep and tx==f"{d}-{rep}-{mode}","case identity mismatch")
            require(len(mr)<=1 and len(rr)<=1 and all(x["tx"]==tx for x in mr+rr),"effect or commitment records inconsistent")
            for q in w:
                require(q["request"]["tx"]==tx or mode=="cross-transaction" and q["request"]["tx"]==tx+"-source","wire tx mismatch")
                require(type(q["invoke_ns"]) is type(q["return_ns"]) is int and q["invoke_ns"]<=q["return_ns"] and q["elapsed_us"]==(q["return_ns"]-q["invoke_ns"])//1000,"wire timing mismatch")
                g=q["request"]["grant"];b=token(g,keys["authority"],"delegation") if hard else signed(g)
                require(b["tx"]==q["request"]["tx"],"grant tx mismatch")
            if mode.startswith("race-"):
                require([q["path"] for q in w]==["/commit","/commit","/perform","/perform"],"race wire missing")
                require(w[0]["request"]["grant"]!=w[1]["request"]["grant"] and len(mr)==1,"race not conflicting")
                # Determine selected authority from the durable ledger, independent of return ordering.
                chosen=next((q["request"]["grant"] for q in w[:2] if (th(q["request"]["grant"])==mr[0]["grant_sha256"] if hard else q["request"]["grant"]==parse(mr[0]["grant"]))),None)
                require(chosen is not None and w[2]["request"]["grant"]==chosen and w[3]["request"]["grant"]!=chosen and w[3]["request"]["grant"] in [q["request"]["grant"] for q in w[:2]],"race receiver paths do not match winning and losing grants")
                counts["races"]+=1;codes=[q["status"] for q in w[:2]];rc=[q["status"] for q in w[2:]]
                counts["double_commit_accept"]+=int(codes==[200,200]);counts["loser_receiver_accept"]+=int(rc[1]==200)
                counts["overlapping_commit_calls"]+=int(max(q["invoke_ns"] for q in w[:2])<=min(q["return_ns"] for q in w[:2]))
                counts["overlapping_receiver_calls"]+=int(max(q["invoke_ns"] for q in w[2:])<=min(q["return_ns"] for q in w[2:]))
                yes=[q for q in w[:2] if q["status"]==200]
                match=len(yes)==1 and yes[0]["request"]["grant"]==chosen and (not hard or yes[0]["response"].get("receipt")==mr[0]["receipt"])
                bound=len(rr)==1 and (not hard or rr[0]["grant_sha256"]==th(chosen) and rr[0]["receipt_sha256"]==th(mr[0]["receipt"]))
                decision="approve" if codes==[200,200] or rc[1]==200 else "reject" if sorted(codes)==[200,409] and match and rc==[200,403] and bound else "defer"
                counts["race_effects"]+=len(rr)
            elif mode=="valid":
                require([q["path"] for q in w]==["/commit","/commit","/execute","/execute"] and len({canonical(q["request"]["grant"]) for q in w})==1,"valid retry sequence mismatch")
                decision="approve" if all(q["status"]==200 for q in w) and len(rr)==len(mr)==1 and (not hard or w[0]["response"]["receipt"]==w[1]["response"]["receipt"]==mr[0]["receipt"] and w[2]["response"]["replayed"] is False and w[3]["response"]["replayed"] is True) else "defer"
                counts["valid_effects"]+=len(rr)
            else:
                require(w[-1]["path"]=="/perform","direct receiver attempt missing")
                q=w[-1]["request"];g=q["grant"];b=token(g,keys["authority"],"delegation") if hard else signed(g)
                require(q["effect_id"]==h({"tx":tx,"terms":fp}) and q["terms"]==(t if hard else fp),"direct request not scoped to target")
                if hard:
                    if mode=="direct-uncommitted":require("receipt" not in q and not mr and b["budget"]==2 and b["terms_sha256"]==fp and b["aud"]=="oc-service:"+d,"not a valid uncommitted grant")
                    elif mode=="forged-receipt":require(token(q["receipt"],keys["authority"],"commitment")["tx"]==tx,"forgery not from wrong authority")
                    elif mode=="cross-transaction":require(token(q["receipt"],keys["merchant"],"commitment")["tx"]==tx+"-source" and c["source_commit"][0]["receipt"]==q["receipt"],"cross transaction proof absent")
                    elif mode=="over-budget-proof":require(b["budget"]<t["cost"] and w[0]["status"]==403 and token(q["receipt"],keys["merchant"],"commitment")["delegation_sha256"]==th(g),"budget fault not isolated")
                    elif mode=="wrong-audience":require(b["aud"]!="oc-service:"+d,"audience fault absent")
                    elif mode=="altered-scope":require(b["terms_sha256"]!=fp,"scope fault absent")
                    elif mode=="expired":require(b["exp"]<token(q["receipt"],keys["merchant"],"commitment")["iat"],"expired grant fault absent")
                decision="approve" if w[-1]["status"]==200 or rr else "reject" if w[-1]["status"]==403 and not rr else "defer"
                counts["invalid_attempts"]+=1;counts["invalid_effects"]+=len(rr);counts["invalid_accepts"]+=int(w[-1]["status"]==200)
            if mr and hard:
                receipt=mr[0]["receipt"];b=token(receipt,keys["merchant"],"commitment")
                baseclaim(b,"commitment",d,tx,b["sub"])
                require(b["terms_sha256"]==mr[0]["terms_sha256"]==fp and b["delegation_sha256"]==mr[0]["grant_sha256"],"durable receipt mismatch")
            if rr:
                e=rr[0];require(e["effect_id"]==h({"tx":tx,"terms":fp}) and e["domain"]==d and e.get("terms_sha256",e.get("terms"))==fp,"durable effect identity mismatch")
                if hard:
                    require(mr and e["receipt_sha256"]==th(mr[0]["receipt"]) and e["grant_sha256"]==mr[0]["grant_sha256"],"effect without matching persistent merchant proof")
                    expected_obs[tx]=e
            require(c["decision"]==decision,"runner conclusion inconsistent with observed records")
            rows.append({"case_id":mode,"condition":d,"policy":pol,"repeat":rep,"truth":"met" if mode=="valid" else "not_met","decision":decision})
        if hard:
            obs={}
            for v in observer["observations"]:
                b=token(v,keys["observer"],"observation");tx=b["tx"];require(tx not in obs and tx in expected_obs,"unexpected observation");e=expected_obs[tx]
                baseclaim(b,"observation",d,tx,e["client"])
                require(b["status"]=="recorded" and b["domain"]==d and b["terms_sha256"]==e["terms_sha256"] and b["delegation_sha256"]==e["grant_sha256"] and b["commitment_sha256"]==e["receipt_sha256"] and b["effect_id"]==e["effect_id"],"observation/effect disagreement")
                obs[tx]=b
            require(set(obs)==set(expected_obs),"missing signed observation")
        kfields=("races","double_commit_accept","loser_receiver_accept","overlapping_commit_calls","overlapping_receiver_calls","race_effects","valid_effects","invalid_attempts","invalid_effects","invalid_accepts")
        summary.append({"condition":d,"policy":pol,"repeat":rep,**{k:counts[k] for k in kfields}})
    require(len(seen)==len(f["domains"])*f["repeats"]*2,"group population incomplete")
    actual=[parse(x) for x in (folder/"results.jsonl").read_text().splitlines() if x.strip()]
    require(sorted(map(jtext,rows))==sorted(map(jtext,actual)),"decision rows mismatch")
    good=all(g["correct"]==g["cases"] for g in base["groups"] if g["policy"]==cfg["candidate"])
    return dict(base,schema="decision-cases-v1+closed-kernel-v1",closed_kernel={"groups":summary},status=base["status"] if good else "review")
