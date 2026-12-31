"""Experimental closed lifecycle adapter using actual A2A, MCP, JCS, JWT and in-toto.
One-host synthetic roles, not a commercial service or full standards conformance.
"""
import argparse,asyncio,base64,hashlib,json,re,sqlite3,shutil,subprocess,sys,tempfile,time
from pathlib import Path
import jwt
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import load_pem_private_key
from canonical_contract import digest,parse
from portable_authority import check
from contract_verifier import contract_ok,canonical,digest as inner_digest
from sdk_agency import normalized,pub
RESOURCE="https://merchant.example.invalid"
ISSUER="https://authority.example.invalid"
MERCHANT="https://merchant.example.invalid/commitment"
def token_sha(x):return hashlib.sha256(x.encode("ascii")).hexdigest()
def dbopen(path,table):
    with sqlite3.connect(path) as c:
        if table=="commitment":c.execute("CREATE TABLE IF NOT EXISTS commitment(tx TEXT PRIMARY KEY,contract TEXT,grant TEXT,receipt TEXT)")
        else:c.execute("CREATE TABLE IF NOT EXISTS effects(tx TEXT PRIMARY KEY,contract TEXT,grant TEXT,receipt TEXT,result TEXT,link TEXT)")
def contract_valid(c):
    try:
        if set(c)!={"version","transaction","service","price_minor","currency","buyer","accepted"} or c["version"]!="oc-portable-v1" or c["currency"]!="CAD" or c["price_minor"]!=200:return False
        if not re.fullmatch(r"[a-z0-9-]{1,100}",c["transaction"]):return False
        if set(c["accepted"])!={"contract","keys","expiry"}:return False
        a=c["accepted"];contract_ok(a["contract"])
        return a["contract"]["transaction"]==c["transaction"] and a["contract"]["kind"]==c["service"] and set(a["keys"])=={"owner","provider","witness"} and len({x["keyid"] for x in a["keys"].values()})==3
    except (ValueError,KeyError,TypeError,AttributeError):return False
def authority(c,g,key,action):
    return contract_valid(c) and check(c,g,authority_public=key,issuer=ISSUER,resource=RESOURCE,subject=c["buyer"],action=action)
def merchant_token(c,g,key):
    now=int(time.time())
    return jwt.encode({"iss":MERCHANT,"aud":RESOURCE,"sub":c["buyer"],"transaction":c["transaction"],"contract_sha256":digest(c),"grant_sha256":token_sha(g),"iat":now,"nbf":now,"exp":now+300},key,algorithm="EdDSA",headers={"typ":"oc-portable-commitment+jwt"})
def verify_commit(c,g,r,merchant):
    try:
        if not isinstance(r,str) or len(r)>8192:return False
        a,b,_=r.split(".")
        if parse(base64.urlsafe_b64decode(a+"="*(-len(a)%4)))!={"alg":"EdDSA","typ":"oc-portable-commitment+jwt"}:return False
        claimed=parse(base64.urlsafe_b64decode(b+"="*(-len(b)%4)))
        v=jwt.decode(r,Ed25519PublicKey.from_public_bytes(bytes.fromhex(merchant)),algorithms=["EdDSA"],issuer=MERCHANT,audience=RESOURCE,options={"strict_aud":True,"require":["iat","nbf","exp","sub","iss","aud","transaction","contract_sha256","grant_sha256"]})
        return v==claimed and set(v)=={"iss","aud","sub","transaction","contract_sha256","grant_sha256","iat","nbf","exp"} and all(type(v[k]) is int for k in ("iat","nbf","exp")) and v["iat"]<=v["nbf"]<v["exp"]<=v["iat"]+300 and v["sub"]==c["buyer"] and v["transaction"]==c["transaction"] and v["contract_sha256"]==digest(c) and v["grant_sha256"]==token_sha(g)
    except (ValueError,TypeError,KeyError,jwt.PyJWTError):return False
def commit(db,c,g,authority_key,merchant_key):
    if not authority(c,g,authority_key,"commit"):return {"state":"rejected","reason":"authority"}
    h,gh=digest(c),token_sha(g)
    with sqlite3.connect(db,timeout=10,isolation_level=None) as con:
        con.execute("BEGIN IMMEDIATE")
        old=con.execute("SELECT contract,grant,receipt FROM commitment WHERE tx=?",(c["transaction"],)).fetchone()
        if old:
            if old[:2]!=(h,gh):return {"state":"rejected","reason":"conflict"}
            return {"state":"committed","receipt":old[2],"replayed":True}
        r=merchant_token(c,g,merchant_key)
        con.execute("INSERT INTO commitment VALUES (?,?,?,?)",(c["transaction"],h,gh,r));con.commit()
        return {"state":"committed","receipt":r,"replayed":False}
def perform(args,c,g,r,doc,mode):
    if not authority(c,g,args.authority,"execute") or not verify_commit(c,g,r,args.merchant):return {"state":"rejected","reason":"authority-or-commitment"}
    from securesystemslib.signer import CryptoSigner
    actual=CryptoSigner(load_pem_private_key(Path(args.provider_key).read_bytes(),None)).public_key
    if c["accepted"]["keys"]["provider"]!={"keyid":actual.keyid,**actual.to_dict()}:return {"state":"rejected","reason":"provider-role"}
    if inner_digest(doc)!=c["accepted"]["contract"]["input_sha256"]:return {"state":"rejected","reason":"input"}
    if mode not in ("valid","alternate-valid","signed-invalid","lying-witness"):return {"state":"rejected","reason":"unknown-mode"}
    tx=c["transaction"];h,gh,rh=digest(c),token_sha(g),token_sha(r)
    with sqlite3.connect(args.db,timeout=30,isolation_level=None) as con:
        con.execute("BEGIN IMMEDIATE")
        old=con.execute("SELECT contract,grant,receipt,result,link FROM effects WHERE tx=?",(tx,)).fetchone()
        if old:
            if old[:3]!=(h,gh,rh):return {"state":"rejected","reason":"conflict"}
            return {"state":"done","replayed":True,"result":json.loads(old[3]),"link":json.loads(old[4])}
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);(p/"contract.json").write_bytes(canonical(c["accepted"]["contract"]));(p/"input.json").write_bytes(canonical(doc))
            shutil.copyfile(args.role_script,p/"role.py")
            subprocess.run([sys.executable,args.sign_role,"deliver",mode,"role.py",args.provider_key,str(p),"",""],cwd=p,check=True,timeout=20,capture_output=True)
            result=json.loads((p/"result.json").read_text());link=json.loads(next(p.glob("deliver.*.link")).read_text())
        con.execute("INSERT INTO effects VALUES(?,?,?,?,?,?)",(tx,h,gh,rh,json.dumps(result),json.dumps(link)));con.commit()
        return {"state":"done","replayed":False,"result":result,"link":link}
def unpack(payload):
    if "package" in payload:
        if set(payload["package"])!={"profile","contract","grant","receipt"} or payload["package"]["profile"]!="oc-portable-v1":raise ValueError("envelope")
        return tuple(payload["package"][k] for k in ("contract","grant","receipt"))
    return payload["contract"],payload["grant"],payload.get("receipt","")
def pack(style,c,g,r=""):
    struct={"contract":c,"grant":g,"receipt":r}
    return {"package":{"profile":"oc-portable-v1",**struct}} if style=="envelope" else struct
def receiver(args):
    from mcp.server import MCPServer
    import uvicorn
    dbopen(args.db,"effects");sdk=MCPServer("Portable digital receiver")
    @sdk.tool()
    def execute(payload:dict,document:dict,mode:str)->dict:
        try:
            c,g,r=unpack(normalized(payload))
            return perform(args,c,g,r,normalized(document),mode)
        except (ValueError,KeyError,TypeError):return {"state":"rejected","reason":"malformed"}
    uvicorn.run(sdk.streamable_http_app(json_response=True,stateless_http=True),host="127.0.0.1",port=args.port,log_level="warning")
def provider(args):
    import uvicorn,httpx2
    from mcp import Client
    from mcp.client.streamable_http import streamable_http_client
    from starlette.applications import Starlette
    from a2a.server.agent_execution import AgentExecutor
    from a2a.server.request_handlers import DefaultRequestHandler
    from a2a.server.tasks import InMemoryTaskStore,TaskUpdater
    from a2a.server.routes import create_agent_card_routes,create_jsonrpc_routes
    from a2a.helpers.proto_helpers import new_task_from_user_message
    from a2a.types import a2a_pb2 as p
    from google.protobuf.json_format import MessageToDict
    from google.protobuf.struct_pb2 import Value
    dbopen(args.db,"commitment");merchant=load_pem_private_key(Path(args.merchant_key).read_bytes(),None)
    def part(obj):
        st=Value();st.struct_value.update(obj);return p.Part(data=st)
    class Provider(AgentExecutor):
        async def execute(self,context,event_queue):
            u=TaskUpdater(event_queue,context.task_id,context.context_id)
            if not context.current_task:await event_queue.enqueue_event(new_task_from_user_message(context.message))
            await u.start_work();data=normalized(MessageToDict(context.message.parts[0].data))
            try:
                c,g,_=unpack(data["payload"])
                if data["op"]=="commit":ans=commit(args.db,c,g,args.authority,merchant)
                elif data["op"]=="execute":
                    async def capture(response):
                        await response.aread()
                        try:q=json.loads(response.request.content);rs=response.json()
                        except Exception:return
                        with open(args.wire,"a") as f:f.write(json.dumps({"request":q,"response":rs,"status":response.status_code})+"\n")
                    async with httpx2.AsyncClient(trust_env=False,timeout=30,event_hooks={"response":[capture]}) as http:
                        async with Client(streamable_http_client(args.receiver,http_client=http),read_timeout_seconds=30) as client:
                            result=await client.call_tool("execute",{"payload":data["payload"],"document":data["document"],"mode":data["mode"]})
                            ans=result.structured_content or json.loads(result.content[0].text)
                else:ans={"state":"rejected","reason":"operation"}
            except (ValueError,KeyError,TypeError):ans={"state":"rejected","reason":"malformed"}
            await u.add_artifact([part(ans)],name="record")
            if ans["state"]=="rejected":await u.reject()
            else:await u.complete()
        async def cancel(self,context,event_queue):await TaskUpdater(event_queue,context.task_id,context.context_id).cancel()
    card=p.AgentCard(name="Portable digital agency",description="Local test only",version="1",supported_interfaces=[p.AgentInterface(url=f"http://127.0.0.1:{args.port}/rpc",protocol_binding="JSONRPC",protocol_version="1.0")],capabilities=p.AgentCapabilities(streaming=False),default_input_modes=["application/json"],default_output_modes=["application/json"],skills=[p.AgentSkill(id="portable-lifecycle",name="Portable digital",description="Commit then execute",tags=["synthetic"])])
    handler=DefaultRequestHandler(Provider(),InMemoryTaskStore(),card)
    uvicorn.run(Starlette(routes=create_agent_card_routes(card)+create_jsonrpc_routes(handler,"/rpc")),host="127.0.0.1",port=args.port,log_level="warning")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("role",choices=["receiver","provider"]);p.add_argument("--db",required=True);p.add_argument("--port",type=int,required=True)
    for k in ("authority","merchant","merchant-key","provider-key","sign-role","role-script","receiver","wire"):p.add_argument("--"+k)
    a=p.parse_args();{"receiver":receiver,"provider":provider}[a.role](a)
