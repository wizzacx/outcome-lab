"""SPDX-License-Identifier: Apache-2.0
Outcome Commons v0.2 local merchant and receiver. Historical insecure fixture
is preserved under experiments/EXP-033-v1, not a supported live service path.
"""
import argparse,json,sqlite3,urllib.request,urllib.error
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from ucp_negotiation import negotiate,relevant,ProtocolError
from trust_kernel import *
VERSION="2026-08-25";CAP="example.outcome.service";EXT="example.outcome.observation"
def profile(domain):
    return {"ucp":{"version":VERSION,"capabilities":{CAP:[{"version":VERSION}],EXT:[{"version":VERSION,"extends":[CAP]}]}},"service":domain,"endpoint":"/negotiate","profile":"oc-commitment-v0.2"}
def post(url,data):
    q=urllib.request.Request(url,data=canonical(data),headers={"Content-Type":"application/json"},method="POST")
    try:
        with urllib.request.urlopen(q,timeout=12) as r:return r.status,json.load(r)
    except urllib.error.HTTPError as r:return r.code,json.load(r)
def handler(args,key):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*_):pass
        def send(self,status,body,content="application/json"):
            payload=canonical(body) if content=="application/json" else body.encode()
            self.send_response(status);self.send_header("Content-Type",content);self.send_header("Content-Length",str(len(payload)));self.end_headers();self.wfile.write(payload)
        def do_GET(self):
            if self.path=="/health":return self.send(200,{"role":args.role,"domain":args.domain})
            if args.role=="merchant":
                if self.path=="/":return self.send(200,'<!doctype html><html lang="en"><head><link rel="alternate" type="application/json" href="/profile"><title>Outcome Commons local merchant</title></head><body><h1>Synthetic service</h1><a href="/profile">Connect an agent (service profile)</a></body></html>',"text/html")
                if self.path=="/profile":return self.send(200,profile(args.domain))
            return self.send(404,{"error":"not-found"})
        def do_POST(self):
            try:
                n=int(self.headers.get("Content-Length","0"))
                if not 0<n<=65536:return self.send(400,{"error":"bad-length"})
                d=strict_json(self.rfile.read(n))
                if type(d) is not dict:return self.send(400,{"error":"invalid-input"})
                self.operate(d)
            except Conflict:return self.send(409,{"error":"conflict"})
            except Denied:return self.send(403,{"error":"authorization"})
            except ProtocolError as e:return self.send(e.status,{"error":e.code})
            except (ValueError,KeyError,TypeError):return self.send(400,{"error":"invalid-input"})
            except sqlite3.Error:return self.send(503,{"error":"database-unavailable"})
        def operate(self,d):
            domain=args.domain;tx=d.get("tx","")
            if args.role=="merchant":
                if self.path=="/negotiate":return self.send(200,{"capabilities":relevant(negotiate(profile(domain),d["profile"]),CAP)})
                if self.path=="/commit":
                    caps=relevant(negotiate(profile(domain),d["profile"]),CAP)
                    if CAP not in caps:return self.send(403,{"error":"capability-not-negotiated"})
                    receipt=commit(args.db,domain,tx,d["terms"],d["grant"],d["client"],args.authority_public,key)
                    return self.send(200,{"tx":tx,"terms":digest(d["terms"]),"receipt":receipt,"capabilities":caps})
                if self.path=="/execute":
                    t=d["terms"];grant=d["grant"];receipt=d["receipt"]
                    g=check_grant(grant,args.authority_public,domain,tx,t)
                    check_receipt(receipt,public(key),domain,tx,t,g,grant)
                    with connect(args.db) as c:old=c.execute("SELECT terms_sha256,grant_sha256,receipt FROM commits WHERE tx=?",(tx,)).fetchone()
                    if old!=(digest(t),token_digest(grant),receipt):raise Denied("uncommitted")
                    status,body=post(args.receiver+"/perform",{"tx":tx,"terms":t,"grant":grant,"receipt":receipt,"effect_id":effect_id(tx,digest(t))})
                    return self.send(status,body)
            elif args.role=="receiver" and self.path=="/perform":
                # Valid user delegation alone cannot authorize a receiver effect.
                if "receipt" not in d:raise Denied("missing-merchant-acceptance")
                return self.send(200,perform(args.db,domain,tx,d["terms"],d["grant"],d["receipt"],d["effect_id"],args.authority_public,args.merchant_public))
            return self.send(404,{"error":"not-found"})
    return Handler
def main():
    p=argparse.ArgumentParser();p.add_argument("--role",choices=("merchant","receiver","observer"),required=True);p.add_argument("--domain",choices=DOMAINS,required=True);p.add_argument("--port",type=int,default=0);p.add_argument("--db",required=True);p.add_argument("--receiver",default="");p.add_argument("--authority-public");p.add_argument("--merchant-public");p.add_argument("--merchant-key");p.add_argument("--observer-key");a=p.parse_args()
    if a.role=="observer":
        if not a.observer_key:p.error("observer private key required")
        key=private_file(a.observer_key);print(json.dumps({"public":public(key),"observations":observe(a.db,a.domain,key)}));return
    if not a.authority_public:p.error("pinned authority public key required")
    pubkey(a.authority_public)
    if a.role=="merchant":
        if not a.merchant_key or not re.fullmatch(r"http://127\.0\.0\.1:[0-9]+",a.receiver):p.error("merchant key and loopback receiver required")
        key=private_file(a.merchant_key)
        if public(key)==a.authority_public:raise Denied("authority and merchant keys must differ")
    else:
        if not a.merchant_public:p.error("pinned merchant public key required")
        pubkey(a.merchant_public)
        if a.merchant_public==a.authority_public:raise Denied("authority and merchant keys must differ")
        key=None
    init(a.db,a.role);server=ThreadingHTTPServer(("127.0.0.1",a.port),handler(a,key))
    print(json.dumps({"port":server.server_port,"role":a.role}),flush=True);server.serve_forever()
if __name__=="__main__":main()
