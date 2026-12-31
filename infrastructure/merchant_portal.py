"""SPDX-License-Identifier: Apache-2.0
Runnable, synthetic loopback merchant website; not a public authentication service.
"""
import argparse, asyncio, html, json, os, secrets, socket, subprocess, sys, tempfile, time, uuid
from pathlib import Path
from types import SimpleNamespace

import httpx
from a2a.client import A2ACardResolver, ClientConfig, ClientFactory
from a2a.types import a2a_pb2 as p
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from google.protobuf.json_format import MessageToDict
from google.protobuf.struct_pb2 import Value
from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse
from starlette.routing import Route
from sdk_agency import canon, normalized, pub, serve_provider, sha, signed, verified

CARD="/.well-known/agent-card.json"
DOMAIN="invoice-validation"
def ready(port,proc):
    for _ in range(200):
        if proc.poll() is not None: raise RuntimeError("receiver exited")
        try:
            with socket.create_connection(("127.0.0.1",port),timeout=.1):return
        except OSError:time.sleep(.05)
    raise RuntimeError("receiver startup timed out")

class Portal:
    def __init__(self,port,fixture,authority,db,wire):
        self.origin=f"http://127.0.0.1:{port}"
        self.doc=fixture["documents"][DOMAIN]
        self.expected=fixture["expected"][DOMAIN]
        self.key=authority
        self.db=db
        self.wire=wire
        self.token=secrets.token_urlsafe(32)
        self.quotes={}
    def offer_valid(self,offer):
        return (isinstance(offer,dict) and isinstance(offer.get("transaction"),str)
           and 1 <=len(offer["transaction"])<=100 and offer=={"transaction":offer["transaction"],
           "domain":DOMAIN,"service":"schema-check","cost":2,"input_sha256":sha(self.doc)})
    def grant(self,offer):
        if not self.offer_valid(offer):raise ValueError("outside synthetic fixture")
        return signed(self.key,{"aud":"outcome-schema-receiver","transaction":offer["transaction"],
          "terms_sha256":sha(offer),"expires":int(time.time())+120,"max_cost":2})
    def page(self,title,body):
        return HTMLResponse(f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title} | Outcome Commons</title>
<link rel="alternate" type="application/json" title="A2A Agent Card" href="{CARD}">
<style>
*{{box-sizing:border-box}}body{{margin:0;font:16px/1.55 system-ui,sans-serif;background:#f7f6f2;color:#192e2a}}
main{{max-width:680px;margin:0 auto;padding:48px 24px}}header{{display:flex;justify-content:space-between;border-bottom:1px solid #c9d4c9;padding-bottom:22px;color:#34594d;font-size:13px;font-weight:700;text-transform:uppercase;letter-spacing:.08em}}
h1{{font-size:clamp(2rem,6vw,3.5rem);line-height:1.05;letter-spacing:-.045em;margin:42px 0 18px}}p{{max-width:55ch}}section{{border:1px solid #c9d4c9;background:white;border-radius:14px;padding:24px;margin:24px 0}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;background:#e9eee7;padding:16px;border-radius:8px;font-size:14px}}button,.button{{font:inherit;font-weight:700;background:#174c3f;color:white;padding:13px 20px;border:0;border-radius:8px;text-decoration:none;display:inline-block;cursor:pointer}}button:hover,.button:hover{{background:#0a3027}}a{{color:#174c3f}}:focus-visible{{outline:3px solid #b15d12;outline-offset:4px}}small{{display:block;color:#435b51}}.badge{{font-weight:700;color:#174c3f}}footer{{margin-top:28px;border-top:1px solid #c9d4c9;padding-top:18px}}
</style><main><header><span>Outcome Commons</span><span>Synthetic local merchant</span></header>{body}<footer><a href="{CARD}">Machine-readable agent card (JSON)</a><p><small>Test service only. No real invoice, money or externally operated identity. Local signed observation is not independent business proof.</small></p></footer></main></html>''',headers={"Cache-Control":"no-store","Content-Security-Policy":"default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'","Referrer-Policy":"same-origin"})
    def guard(self,request):
        return request.headers.get("host")==self.origin.split("://")[1] and request.headers.get("origin")==self.origin
    async def home(self,request):
        return self.page("Validate your invoice",f'''<h1>Check an invoice.</h1><p>A tiny example of a business service that an ordinary program or compatible agent can discover.</p><section><strong>Invoice validation</strong><p>Check the invoice against a rule: the total must be zero or higher. This demo uses synthetic credits.</p><pre>{html.escape(json.dumps(self.doc,indent=2))}</pre><a class="button" href="/connect">Connect an agent</a></section>''')
    async def send(self,tx,op,payload):
        wire=[]
        async def capture(resp):
            await resp.aread()
            wire.append({"method":resp.request.method,"path":resp.request.url.path,"status":resp.status_code,
             "request":json.loads(resp.request.content) if resp.request.content else None,"response":resp.json()})
        async with httpx.AsyncClient(trust_env=False,timeout=15,event_hooks={"response":[capture]}) as h:
            card=await A2ACardResolver(h,self.origin).get_agent_card()
            if card.skills[0].id!="schema-check":raise RuntimeError("service missing")
            client=ClientFactory(ClientConfig(streaming=False,httpx_client=h,accepted_output_modes=["application/json"])).create(card)
            try:
                value=Value();value.struct_value.update({"op":op,**payload})
                m=p.Message(message_id=tx+"-"+op,role=p.Role.ROLE_USER,parts=[p.Part(data=value)])
                events=[e async for e in client.send_message(p.SendMessageRequest(message=m))]
                if len(events)!=1 or not events[0].HasField("task"):raise RuntimeError("missing task")
                task=normalized(MessageToDict(events[0].task))
            finally:await client.close()
        with self.wire.open("a") as f:f.write(json.dumps({"transaction":tx,"op":op,"wire":wire,"task":task})+"\n")
        return task
    async def connect(self,request):
        tx="browser-"+uuid.uuid4().hex
        task=await self.send(tx,"quote",{"transaction":tx,"domain":DOMAIN,"document":self.doc})
        offer=task["artifacts"][0]["parts"][0]["data"]["offer"]
        if not self.offer_valid(offer):raise RuntimeError("unexpected quote")
        if len(self.quotes)>=100:self.quotes.pop(next(iter(self.quotes)))
        self.quotes[tx]=offer
        return self.page("Review quote",f'''<h1>Review the offer.</h1><section><p>Service: <strong>Check the synthetic invoice</strong></p><p>Cost: <strong>2 test credits</strong> (no payment)</p><p>The agreed result is a validation report, including any failed rule.</p><form method="post" action="/demo/execute"><input type="hidden" name="token" value="{self.token}"><input type="hidden" name="transaction" value="{tx}"><button type="submit">Authorize test service</button></form></section><a href="/">Cancel</a>''')
    async def execute(self,request):
        if not self.guard(request):return JSONResponse({"error":"local origin required"},403)
        form=await request.form()
        if not secrets.compare_digest(str(form.get("token","")),self.token) or form.get("transaction") not in self.quotes:return JSONResponse({"error":"unknown consent"},403)
        tx=form["transaction"];offer=self.quotes.pop(tx)
        grant=self.grant(offer)
        task=await self.send(tx,"execute",{"terms":offer,"document":self.doc,"grant":grant,"fault":""})
        observed=json.loads(await asyncio.to_thread(subprocess.check_output,[sys.executable,str(Path(__file__).with_name("sdk_agency.py")),"observe","--db",str(self.db)],text=True,timeout=15))
        observation=next((x for x in observed["observations"] if x["body"]["transaction"]==tx),None)
        artifact=task["artifacts"][0]["parts"][0]["data"]
        statement=verified(observed["public"],observation) if observation else None
        ok=bool(task["status"]["state"]=="TASK_STATE_COMPLETED" and statement and statement["transaction"]==tx and
            statement["terms_sha256"]==sha(offer)==artifact["terms_sha256"] and
            statement["report_sha256"]==sha(statement["report"])==artifact["report_sha256"]==sha(artifact["report"]) and
            statement["report"]==artifact["report"]==self.expected)
        result={"transaction":tx,"offer":offer,"grant":grant,"task":task,"observer_public":observed["public"],"observation":observation,"verified":ok}
        with self.wire.open("a") as f:f.write(json.dumps({"browser_result":result})+"\n")
        return self.page("Transaction result",f'''<h1>{"Service fulfilled" if ok else "Outcome unresolved"}.</h1><section><p class="badge">{"✓ Verified against recorded observation" if ok else "Not verified"}</p><p>The service reports that the invoice is <strong>{"invalid" if not artifact["report"]["valid"] else "valid"}</strong>. That is distinct from whether the service fulfilled its promise.</p><pre>{html.escape(json.dumps(artifact["report"],indent=2))}</pre><small>Transaction: {html.escape(tx)}</small></section><a class="button" href="/">Start another test</a>''')
    async def authorize(self,request):
        # Explicitly open synthetic test issuer at loopback; not real identity or consent.
        # Origin check rejects ordinary cross-site browser requests. CLI sends local origin.
        if not self.guard(request):return JSONResponse({"error":"local origin required"},403)
        data=await request.json()
        if not self.offer_valid(data):return JSONResponse({"error":"not fixture terms"},400)
        return JSONResponse({"grant":self.grant(data),"authority_public":pub(self.key)})
    def routes(self):return [Route("/",self.home),Route("/connect",self.connect),Route("/demo/execute",self.execute,methods=["POST"]),Route("/demo/authorize",self.authorize,methods=["POST"])]

def main():
    p=argparse.ArgumentParser();p.add_argument("--port",type=int,default=8765);p.add_argument("--receiver-port",type=int,default=8766)
    p.add_argument("--quote-decisions",type=Path);p.add_argument("--fixtures",type=Path,required=True);p.add_argument("--run-dir",type=Path,required=True);args=p.parse_args()
    if args.port==args.receiver_port:raise ValueError("distinct loopback ports required")
    args.run_dir.mkdir(parents=True,exist_ok=False)
    authority=Ed25519PrivateKey.generate();db=args.run_dir/"receiver.sqlite";wire=args.run_dir/"mcp.jsonl"
    args.run_dir.joinpath("authority-public.txt").write_text(pub(authority))
    env={**os.environ,"NO_PROXY":"127.0.0.1,localhost","no_proxy":"127.0.0.1,localhost"}
    os.environ.update({"NO_PROXY":"127.0.0.1,localhost","no_proxy":"127.0.0.1,localhost"})
    service=Path(__file__).with_name("sdk_agency.py")
    proc=subprocess.Popen([sys.executable,str(service),"receiver","--port",str(args.receiver_port),"--db",str(db),"--fixtures",str(args.fixtures),"--authority",pub(authority)],env=env)
    try:
        ready(args.receiver_port,proc)
        portal=Portal(args.port,json.loads(args.fixtures.read_text()),authority,db,args.run_dir/"browser.jsonl")
        allowed=json.loads(args.quote_decisions.read_text()) if args.quote_decisions else None
        serve_provider(SimpleNamespace(port=args.port,receiver=f"http://127.0.0.1:{args.receiver_port}/mcp",wire=str(wire)),portal.routes(),(lambda tx:allowed.get(tx)=="offer") if allowed is not None else None)
    finally:
        proc.terminate()
        try:proc.wait(timeout=5)
        except subprocess.TimeoutExpired:proc.kill();proc.wait()
if __name__=="__main__":main()
