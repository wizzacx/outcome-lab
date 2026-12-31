"""Apache-2.0. Outcome Commons SDK-backed agency adapter (local synthetic use)."""
import argparse, asyncio, hashlib, json, sqlite3, time
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from cryptography.exceptions import InvalidSignature

def normalized(v):
    if isinstance(v,dict):return {k:normalized(x) for k,x in v.items()}
    if isinstance(v,list):return [normalized(x) for x in v]
    if type(v) is float and v.is_integer():return int(v)
    return v
def canon(v): return json.dumps(normalized(v),sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
def sha(v):return hashlib.sha256(canon(v)).hexdigest()
def pub(key):return key.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw).hex()
def signed(key,body):return {"body":body,"signature":key.sign(canon(body)).hex()}
def verified(key,packet):
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(key)).verify(bytes.fromhex(packet["signature"]),canon(packet["body"]))
        return packet["body"]
    except (KeyError,ValueError,TypeError,InvalidSignature):return None

def receiver(db,authority,schemas,terms,document,grant):
    # Authorize before work and before a replay. The exact terms and input are scoped.
    body=verified(authority,grant)
    now=int(time.time())
    if (not body or body.get("aud")!="outcome-schema-receiver" or body.get("transaction")!=terms.get("transaction")
        or body.get("terms_sha256")!=sha(terms) or type(body.get("expires")) is not int or body["expires"]<=now
        or body.get("max_cost",0)<terms.get("cost",999) or terms.get("service")!="schema-check"
        or terms.get("domain") not in schemas or terms.get("cost")!=2 or terms.get("input_sha256")!=sha(document)):
        return {"state":"rejected","reason":"scope","checked_at":now}
    from jsonschema import Draft202012Validator
    tx=terms["transaction"]
    with sqlite3.connect(db,timeout=10,isolation_level=None) as con:
        con.execute("BEGIN IMMEDIATE")
        old=con.execute("SELECT terms,report FROM effects WHERE tx=?",(tx,)).fetchone()
        if old:
            con.commit()
            if old[0]!=sha(terms):return {"state":"rejected","reason":"conflict","checked_at":now}
            return {"state":"done","replayed":True,"report":json.loads(old[1]),"checked_at":now}
        errors=sorted([{"path":"/"+"/".join(map(str,e.absolute_path)),"rule":e.validator} for e in Draft202012Validator(schemas[terms["domain"]]).iter_errors(document)],key=canon)
        report={"domain":terms["domain"],"valid":not errors,"errors":errors}
        con.execute("INSERT INTO effects(tx,terms,report) VALUES (?,?,?)",(tx,sha(terms),canon(report).decode()))
        con.commit()
        return {"state":"done","replayed":False,"report":report,"checked_at":now}
def serve_receiver(args):
    import uvicorn
    from mcp.server import MCPServer
    fixture=json.loads(Path(args.fixtures).read_text())
    with sqlite3.connect(args.db) as con:
        con.execute("CREATE TABLE IF NOT EXISTS effects(tx TEXT PRIMARY KEY, terms TEXT NOT NULL, report TEXT NOT NULL)")
    sdk=MCPServer("Schema validation receiver")
    @sdk.tool()
    def perform(terms:dict, document:dict, grant:dict)->dict:
        """Validate a synthetic document against the scoped schema and persist one idempotent result."""
        return receiver(args.db,args.authority,fixture["schemas"],terms,document,grant)
    uvicorn.run(sdk.streamable_http_app(json_response=True,stateless_http=True),host="127.0.0.1",port=args.port,log_level="warning")
def serve_provider(args, extra_routes=(), quote_policy=None):
    import uvicorn
    from mcp import Client
    from mcp.client.streamable_http import streamable_http_client
    import httpx2
    from starlette.applications import Starlette
    from a2a.server.agent_execution import AgentExecutor
    from a2a.server.request_handlers import DefaultRequestHandler
    from a2a.server.tasks import InMemoryTaskStore,TaskUpdater
    from a2a.server.routes import create_agent_card_routes,create_jsonrpc_routes
    from a2a.helpers.proto_helpers import new_task_from_user_message
    from a2a.types import a2a_pb2 as p
    from google.protobuf.json_format import MessageToDict
    from google.protobuf.struct_pb2 import Value
    def part(obj):
        st=Value();st.struct_value.update(obj);return p.Part(data=st)
    def dictpart(obj):return normalized(MessageToDict(obj.data))
    class Provider(AgentExecutor):
        async def execute(self,context,event_queue):
            u=TaskUpdater(event_queue,context.task_id,context.context_id)
            if not context.current_task:await event_queue.enqueue_event(new_task_from_user_message(context.message))
            await u.start_work()
            data=dictpart(context.message.parts[0])
            if data["op"]=="quote":
                if quote_policy is not None and not quote_policy(data["transaction"]):
                    await u.reject();return
                doc=data["document"]
                offer={"transaction":data["transaction"],"service":"schema-check","domain":data["domain"],"cost":2,"input_sha256":sha(doc)}
                await u.add_artifact([part({"offer":offer})],name="quote")
                await u.complete();return
            if data["op"]!="execute":
                await u.reject();return
            async def capture_mcp(response):
                req=response.request
                if req.method!="POST":return
                content_type=response.headers.get("content-type","")
                if "application/json" in content_type:
                    await response.aread()
                    try:reply=response.json()
                    except ValueError:reply=None
                    raw_size=len(response.content)
                else:reply=None;raw_size=None
                try:request=json.loads(req.content)
                except (ValueError,TypeError):request=None
                rec={"transaction":data["terms"]["transaction"],"a2a_message":context.message.message_id,"path":req.url.path,
                     "status":response.status_code,"request":request,"response":reply,
                     "request_bytes":len(req.content),"response_bytes":raw_size}
                with open(args.wire,"a",encoding="utf-8") as fh:fh.write(json.dumps(rec,sort_keys=True)+"\n")
            async with httpx2.AsyncClient(trust_env=False,timeout=10,event_hooks={"response":[capture_mcp]}) as mh:
                async with Client(streamable_http_client(args.receiver,http_client=mh),read_timeout_seconds=10) as client:
                    listing=await client.list_tools()
                    info={"version":client.protocol_version,"tools":[x.name for x in listing.tools]}
                    if "perform" not in info["tools"]:raise RuntimeError("receiver tool not discovered")
                    result=await client.call_tool("perform",{"terms":data["terms"],"document":data["document"],"grant":data["grant"]})
                    r=result.structured_content
                    info["result_channel"]="structured" if r is not None else "text"
                    if r is None and len(result.content)==1 and getattr(result.content[0],"type",None)=="text":
                        r=json.loads(result.content[0].text)
                    if result.is_error or not isinstance(r,dict):raise RuntimeError("receiver call failed")
            # Capture actual tool result in the returned task artifact; the verifier
            # does not trust that representation without a separate ledger observation.
            if data.get("fault")=="failed-task-after-effect" and r["state"]=="done":
                await u.add_artifact([part({"tool":r,"mcp":info})],name="interrupted")
                await u.failed();return
            if r["state"]!="done":
                await u.add_artifact([part({"tool":r,"mcp":info})],name="scope-rejection")
                await u.reject();return
            report=r["report"]
            if data.get("fault")=="tamper":
                report=dict(report,errors=[],valid=True)
            artifact={"report":report,"report_sha256":sha(report),"terms_sha256":sha(data["terms"]),"tool":r,"mcp":info}
            await u.add_artifact([part(artifact)],name="validation-report")
            await u.complete()
        async def cancel(self,context,event_queue):
            await TaskUpdater(event_queue,context.task_id,context.context_id).cancel()
    card=p.AgentCard(name="Schema validation agency",description="Validate a synthetic document against a scoped schema",
        version="0.1",supported_interfaces=[p.AgentInterface(url=f"http://127.0.0.1:{args.port}/rpc",protocol_binding="JSONRPC",protocol_version="1.0")],
        capabilities=p.AgentCapabilities(streaming=False),default_input_modes=["application/json"],default_output_modes=["application/json"],
        skills=[p.AgentSkill(id="schema-check",name="Schema validation",description="Return a deterministic validation report",tags=["validation"])])
    handler=DefaultRequestHandler(Provider(),InMemoryTaskStore(),card)
    app=Starlette(routes=create_agent_card_routes(card)+create_jsonrpc_routes(handler,"/rpc")+list(extra_routes))
    uvicorn.run(app,host="127.0.0.1",port=args.port,log_level="warning")
def observe(args):
    # The observer key is generated inside this distinct short-lived process.
    # Read-only DB connection, no access to authority private key or merchant code.
    key=Ed25519PrivateKey.generate()
    with sqlite3.connect(f"file:{Path(args.db).absolute()}?mode=ro",uri=True) as con:
        rows=[{"transaction":tx,"terms_sha256":terms,"report":json.loads(report)} for tx,terms,report in con.execute("SELECT tx,terms,report FROM effects ORDER BY tx")]
    print(json.dumps({"public":pub(key),"observations":[signed(key,{"transaction":r["transaction"],"terms_sha256":r["terms_sha256"],"report_sha256":sha(r["report"]),"report":r["report"]}) for r in rows]}))
def main():
    parser=argparse.ArgumentParser()
    s=parser.add_subparsers(dest="role",required=True)
    p=s.add_parser("receiver");p.add_argument("--db",required=True);p.add_argument("--fixtures",required=True);p.add_argument("--authority",required=True);p.add_argument("--port",required=True,type=int)
    p=s.add_parser("provider");p.add_argument("--receiver",required=True);p.add_argument("--port",required=True,type=int);p.add_argument("--wire",required=True)
    p=s.add_parser("observe");p.add_argument("--db",required=True)
    args=parser.parse_args()
    {"receiver":serve_receiver,"provider":serve_provider,"observe":observe}[args.role](args)
if __name__=="__main__":main()
