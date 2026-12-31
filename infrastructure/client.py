"""SPDX-License-Identifier: Apache-2.0
Ordinary client, closed kernel profile v0.2. Not a wallet or user issuer.
Input JSON: merchant (loopback), domain, tx, client, grant, authority_public,
merchant_public. A separate observer verifies fulfillment; a returned effect
alone is NOT claimed to prove fulfillment.
"""
import json,sys,re,urllib.request,urllib.error
from trust_kernel import check_grant,check_receipt,terms,canonical,digest
def request(origin,path,body=None):
    q=urllib.request.Request(origin+path,data=canonical(body) if body is not None else None,headers={"Content-Type":"application/json"} if body is not None else {})
    try:
        with urllib.request.urlopen(q,timeout=10) as r:return r.status,r.read()
    except urllib.error.HTTPError as e:return e.code,e.read()
def run(args):
    origin=args["merchant"]
    if not re.fullmatch(r"http://127\.0\.0\.1:[0-9]+",origin):raise ValueError("loopback only")
    domain=args["domain"];tx=args["tx"];client=args["client"];grant=args["grant"];t=terms(domain)
    status,page=request(origin,"/")
    if status!=200 or b'href="/profile"' not in page:return {"status":"not-discovered"}
    status,p=request(origin,"/profile");p=json.loads(p)
    if status!=200 or p["service"]!=domain or p["profile"]!="oc-commitment-v0.2":return {"status":"unsupported-profile"}
    g=check_grant(grant,args["authority_public"],domain,tx,t,client)
    status,answer=request(origin,"/commit",{"tx":tx,"terms":t,"client":client,"grant":grant,"profile":{"ucp":p["ucp"]}});answer=json.loads(answer)
    if status!=200:return {"status":"commit-refused","http":status}
    receipt=answer["receipt"];check_receipt(receipt,args["merchant_public"],domain,tx,t,g,grant)
    if answer["tx"]!=tx or answer["terms"]!=digest(t):raise ValueError("commitment summary mismatch")
    status,effect=request(origin,"/execute",{"tx":tx,"terms":t,"grant":grant,"receipt":receipt});effect=json.loads(effect)
    return {"status":"effect-recorded-not-verified" if status==200 else "execute-refused","http":status,"receipt":receipt,"effect":effect}
if __name__=="__main__":print(json.dumps(run(json.load(sys.stdin)),sort_keys=True))
