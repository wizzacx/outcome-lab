"""Outcome Commons synthetic loopback infrastructure; not a production payment or identity service."""
import argparse
import hashlib
import hmac
import json
import sqlite3
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from ucp_negotiation import negotiate, relevant, ProtocolError

VERSION = "2026-08-25" # pinned upstream draft reference's stand-in
CAP = "example.outcome.service"
EXT = "example.outcome.observation"
NOW = 1000
KEYS = {s: ("public-demo-only-"+s).encode() for s in ("authority","merchant","observer")}
PRED = "https://example.invalid/outcome/fulfillment/v1"
DOMAINS = ("digital-build","equipment-reservation")

def canonical(obj): return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()
def digest(obj): return hashlib.sha256(canonical(obj)).hexdigest()
def sign(obj,role): return {"body":obj,"mac":hmac.new(KEYS[role],canonical(obj),hashlib.sha256).hexdigest()}
def valid(envelope,role):
    try: return hmac.compare_digest(envelope["mac"],sign(envelope["body"],role)["mac"])
    except (KeyError,TypeError): return False
def profile(domain):
    return {"ucp":{"version":VERSION,"capabilities":{CAP:[{"version":VERSION}],EXT:[{"version":VERSION,"extends":[CAP]}]}},"service":domain,"endpoint":"/negotiate"}
def terms(domain):return {"domain":domain,"service":domain,"units":1,"limit":12}
def identity(tx,termhash):return digest({"tx":tx,"terms":termhash})
def statement(tx,termhash,domain,status):
    return {"_type":"https://in-toto.io/Statement/v1","subject":[{"name":"commitment","digest":{"sha256":termhash}}],"predicateType":PRED,"predicate":{"tx":tx,"domain":domain,"status":status}}

def db(path):
    conn=sqlite3.connect(path,timeout=5)
    conn.execute("PRAGMA journal_mode=WAL")
    return conn
def init(path,role):
    with db(path) as c:
        if role=="merchant":c.execute("CREATE TABLE IF NOT EXISTS commits(tx TEXT PRIMARY KEY, terms TEXT NOT NULL, fingerprint TEXT NOT NULL, grant TEXT NOT NULL)")
        else:c.execute("CREATE TABLE IF NOT EXISTS effects(effect_id TEXT PRIMARY KEY,tx TEXT NOT NULL UNIQUE,terms TEXT NOT NULL,domain TEXT NOT NULL)")

def post(url,data):
    req=urllib.request.Request(url,data=canonical(data),headers={"Content-Type":"application/json"},method="POST")
    try:
        with urllib.request.urlopen(req,timeout=5) as r:return r.status,json.load(r)
    except urllib.error.HTTPError as r:return r.code,json.load(r)
def handler(args):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def send(self,status,body,content="application/json"):
            payload=canonical(body) if content=="application/json" else body.encode()
            self.send_response(status);self.send_header("Content-Type",content);self.send_header("Content-Length",str(len(payload)));self.end_headers();self.wfile.write(payload)
        def do_GET(self):
            if self.path=="/health":return self.send(200,{"role":args.role,"domain":args.domain})
            if args.role=="merchant":
                if self.path=="/":return self.send(200,'<!doctype html><html><head><link rel="alternate" type="application/json" href="/profile"><title>Mock service</title></head><body><h1>Sandbox business</h1><a href="/profile">Connect an agent (read-only profile)</a></body></html>',"text/html")
                if self.path=="/profile":return self.send(200,profile(args.domain))
            return self.send(404,{"error":"not-found"})
        def do_POST(self):
            try:
                n=int(self.headers.get("Content-Length","0"))
                if not 0<n<=65536:return self.send(400,{"error":"bad-length"})
                data=json.loads(self.rfile.read(n))
                return self.operate(data)
            except (KeyError,TypeError,ValueError,json.JSONDecodeError):return self.send(400,{"error":"invalid-input"})
        def negotiate(self,client):
            active=negotiate(profile(args.domain),client)
            return relevant(active,CAP)
        def operate(self,d):
            tx=d.get("tx","")
            if args.role=="merchant":
                if self.path=="/negotiate":
                    try:return self.send(200,{"capabilities":self.negotiate(d["profile"])})
                    except ProtocolError as e:return self.send(e.status,{"error":e.code})
                if self.path=="/commit":
                    try: caps=self.negotiate(d["profile"])
                    except ProtocolError as e:return self.send(e.status,{"error":e.code})
                    if CAP not in caps:return self.send(403,{"error":"capability-not-negotiated"})
                    t=d["terms"];g=d["grant"]
                    if t!=terms(args.domain) or not valid(g,"authority"):return self.send(403,{"error":"authorization"})
                    b=g["body"]
                    if b!={"tx":tx,"terms":digest(t),"client":d["client"],"expires":b.get("expires")} or type(b["expires"]) is not int or b["expires"]<=NOW:return self.send(403,{"error":"authorization"})
                    fp=digest(t)
                    with db(args.db) as c:
                        old=c.execute("SELECT fingerprint,grant FROM commits WHERE tx=?",(tx,)).fetchone()
                        if old and old!=(fp,json.dumps(g,sort_keys=True)):return self.send(409,{"error":"commit-conflict"})
                        c.execute("INSERT OR IGNORE INTO commits VALUES(?,?,?,?)",(tx,canonical(t).decode(),fp,json.dumps(g,sort_keys=True)))
                    return self.send(200,{"tx":tx,"terms":fp,"capabilities":caps})
                if self.path=="/execute":
                    with db(args.db) as c:row=c.execute("SELECT fingerprint,grant FROM commits WHERE tx=?",(tx,)).fetchone()
                    if not row or d["terms"]!=row[0] or not valid(d["grant"],"authority") or json.dumps(d["grant"],sort_keys=True)!=row[1]:return self.send(403,{"error":"uncommitted"})
                    # The receiver is separately persisted; the lost response scenario deliberately withholds the merchant result once.
                    status,ans=post(args.receiver+"/perform",{"tx":tx,"terms":row[0],"effect_id":identity(tx,row[0]),"grant":d["grant"]})
                    if status!=200:return self.send(status,ans)
                    if d.get("lose_response"):return self.send(503,{"error":"simulated-lost-ack"})
                    return self.send(200,sign(statement(tx,row[0],args.domain,"met"),"merchant"))
            elif args.role=="receiver":
                if self.path=="/perform":
                    g=d["grant"]
                    if not valid(g,"authority") or g["body"].get("tx")!=tx or g["body"].get("expires",0)<=NOW or g["body"].get("terms")!=d["terms"] or d["terms"]!=digest(terms(args.domain)) or d["effect_id"]!=identity(tx,d["terms"]):return self.send(403,{"error":"receiver-authorization"})
                    with db(args.db) as c:
                        old=c.execute("SELECT effect_id,terms FROM effects WHERE tx=?",(tx,)).fetchone()
                        if old and old!=(d["effect_id"],d["terms"]):return self.send(409,{"error":"effect-conflict"})
                        c.execute("INSERT OR IGNORE INTO effects VALUES(?,?,?,?)",(d["effect_id"],tx,d["terms"],args.domain))
                    return self.send(200,{"effect_id":d["effect_id"],"status":"recorded"})
                if self.path=="/observe":
                    # Explicit failure injection for synthetic evaluation; not a production endpoint.
                    with db(args.db) as c:row=c.execute("SELECT terms,domain FROM effects WHERE tx=?",(tx,)).fetchone()
                    if not row or d.get("fault")=="missing":return self.send(404,{"error":"missing-observation"})
                    body=statement(tx,row[0],row[1],"met")
                    if d.get("fault")=="wrong-subject":body["subject"][0]["digest"]["sha256"]="0"*64
                    if d.get("fault")=="conflict":body["predicate"]["status"]="not_met"
                    packet=sign(body,"observer")
                    if d.get("fault")=="bad-signature":packet["mac"]="0"*64
                    return self.send(200,packet)
            return self.send(404,{"error":"not-found"})
    return Handler

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--role",choices=("merchant","receiver"),required=True);p.add_argument("--domain",choices=DOMAINS,required=True);p.add_argument("--port",type=int,default=0);p.add_argument("--db",required=True);p.add_argument("--receiver",default="");a=p.parse_args()
    if a.role=="merchant" and not a.receiver.startswith("http://127.0.0.1:"):p.error("receiver must be a loopback URL")
    init(a.db,a.role);server=ThreadingHTTPServer(("127.0.0.1",a.port),handler(a))
    print(json.dumps({"port":server.server_port,"role":a.role}),flush=True);server.serve_forever()
