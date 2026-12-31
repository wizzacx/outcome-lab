"""Actual A2A / MCP local processes; no receiver ledger used for appraisal."""
import argparse,asyncio,collections,datetime,importlib.metadata,json,os,platform,random,shutil,socket,sqlite3,subprocess,sys,tempfile,time
from pathlib import Path
import jwt,httpx,httpx2
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PrivateFormat,NoEncryption
from securesystemslib.signer import CryptoSigner
from a2a.client import ClientConfig,ClientFactory,A2ACardResolver
from a2a.types import a2a_pb2 as p
from google.protobuf.struct_pb2 import Value
from google.protobuf.json_format import MessageToDict
from mcp import Client
from mcp.client.streamable_http import streamable_http_client
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/"infrastructure"))
from sdk_agency import normalized,pub
from portable_lifecycle import pack,merchant_token,ISSUER,RESOURCE
from portable_authority import DETAIL_TYPE
from canonical_contract import digest
from contract_verifier import canonical,digest as inner_digest,compile_layout,signed_layout
from assess_bundle import assess
OLD=ROOT/"research-design"/"EXP-039-v1"
MODES=("valid","alternate-valid","missing-merchant","wrong-receipt","changed-contract","over-budget","expired","conflicting-grant","retry","signed-invalid","lying-witness","missing-witness")
def port():
    with socket.socket() as s:s.bind(("127.0.0.1",0));return s.getsockname()[1]
def ready(pt,proc):
    for _ in range(200):
        if proc.poll() is not None:raise RuntimeError("process exited "+str(proc.returncode))
        try:
            with socket.create_connection(("127.0.0.1",pt),timeout=.1):return
        except OSError:time.sleep(.04)
    raise RuntimeError("not ready")
def keyfile(p,k):
    p.write_bytes(k.private_bytes(Encoding.PEM,PrivateFormat.PKCS8,NoEncryption()));p.chmod(0o600)
def info(k):
    a=CryptoSigner(k).public_key;return {"keyid":a.keyid,**a.to_dict()}
def grant(c,authority,*,over=False,expired=False,jti="one"):
    now=int(time.time())
    return jwt.encode({"iss":ISSUER,"aud":RESOURCE,"sub":c["buyer"],"iat":now-100 if expired else now,"nbf":now-100 if expired else now,"exp":now-1 if expired else now+300,"jti":jti,
      "authorization_details":[{"type":DETAIL_TYPE,"locations":[RESOURCE],"actions":["commit","execute"],"identifier":c["transaction"],"terms_sha256":digest(c),"currency":"CAD","max_minor":199 if over else 200}]},authority,algorithm="EdDSA",headers={"typ":"at+jwt"})
def dbrows(p,t):
    with sqlite3.connect(p) as c:
        return c.execute("SELECT tx,contract,grant,receipt FROM "+t+" ORDER BY tx").fetchall()
def static(folder):
    code="from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler;s=ThreadingHTTPServer(('127.0.0.1',0),SimpleHTTPRequestHandler);print(s.server_port,flush=True);s.serve_forever()"
    log=folder.parent/(folder.name+"-http.log");f=log.open("w");proc=subprocess.Popen([sys.executable,"-u","-c",code],cwd=folder,stdout=subprocess.PIPE,stderr=f,text=True)
    return proc,f,"http://127.0.0.1:"+proc.stdout.readline().strip(),log
def finish(proc):proc.terminate();proc.wait(timeout=10)
def witness_and_verify(c,doc,answer,mode,owner,provider,witness):
    with tempfile.TemporaryDirectory() as t:
        base=Path(t);buyer=base/"buyer";deliv=base/"delivery";obs=base/"witness";bundle=base/"bundle"
        for d in (buyer,deliv,obs,bundle):d.mkdir()
        inner=c["accepted"]["contract"];(buyer/"contract.json").write_bytes(canonical(inner));(buyer/"input.json").write_bytes(canonical(doc));(deliv/"result.json").write_bytes(canonical(answer["result"]))
        for n in ("contract.json","input.json"):(bundle/n).write_bytes((buyer/n).read_bytes())
        (bundle/"result.json").write_bytes((deliv/"result.json").read_bytes())
        pkey,wkey=CryptoSigner(provider).public_key,CryptoSigner(witness).public_key
        layout=signed_layout(compile_layout(inner,pkey,wkey,c["accepted"]["expiry"]),CryptoSigner(owner));(bundle/"layout.json").write_text(json.dumps(layout.to_dict()))
        (bundle/f"deliver.{pkey.keyid[:8]}.link").write_text(json.dumps(answer["link"]))
        paths=[]
        if mode!="missing-witness":
            keyfile(base/"witness.key",witness);shutil.copyfile(OLD/"role.py",obs/"role.py")
            bp,bf,bu,bl=static(buyer);dp,df,du,dl=static(deliv)
            try:
                subprocess.run([sys.executable,str(OLD/"sign_role.py"),"observe","lying-witness" if mode=="lying-witness" else "valid","role.py",str(base/"witness.key"),str(bundle),bu,du],cwd=obs,check=True,timeout=20,capture_output=True)
            finally:
                finish(bp);finish(dp);bf.close();df.close()
            (bundle/"verdict.json").write_bytes((obs/"verdict.json").read_bytes())
            paths=[line.split('"')[1] for log in (bl,dl) for line in log.read_text().splitlines() if '"' in line]
        # actual evidence gate snapshots bundle; no receiver ledger
        result=assess(c["accepted"],bundle)
        return result,{"files":{x.name:json.loads(x.read_text()) for x in bundle.iterdir() if x.is_file()},"witness_http_paths":paths}
async def run_style(style,repmax,base,keys,smoke):
    authority,merchant,owner,provider,witness=keys
    mdb,rdb=base/"merchant.sqlite",base/"receiver.sqlite";wire=base/"mcp.jsonl"
    pport,rport=port(),port();assert pport!=rport
    keyfile(base/"merchant.key",merchant);keyfile(base/"provider.key",provider)
    cmd=[sys.executable,str(ROOT/"infrastructure"/"portable_lifecycle.py")]
    rf=(base/"receiver.log").open("w");mf=(base/"provider.log").open("w")
    rp=subprocess.Popen(cmd+["receiver","--db",str(rdb),"--port",str(rport),"--authority",pub(authority),"--merchant",pub(merchant),"--provider-key",str(base/"provider.key"),"--sign-role",str(OLD/"sign_role.py"),"--role-script",str(OLD/"role.py")],stdout=rf,stderr=rf)
    mp=None;rows=[];awire=[];directwire=[]
    try:
        ready(rport,rp)
        mp=subprocess.Popen(cmd+["provider","--db",str(mdb),"--port",str(pport),"--authority",pub(authority),"--merchant-key",str(base/"merchant.key"),"--receiver",f"http://127.0.0.1:{rport}/mcp","--wire",str(wire)],stdout=mf,stderr=mf)
        ready(pport,mp)
        async def capture(response):
            await response.aread()
            try:q=json.loads(response.request.content);r=response.json()
            except Exception:return
            awire.append({"request":q,"response":r,"status":response.status_code,"body_bytes":len(response.request.content)})
        async def md_capture(response):
            await response.aread()
            try:q=json.loads(response.request.content);r=response.json()
            except Exception:return
            directwire.append({"request":q,"response":r,"status":response.status_code})
        async with httpx.AsyncClient(timeout=40,trust_env=False,event_hooks={"response":[capture]}) as http,httpx2.AsyncClient(timeout=40,trust_env=False,event_hooks={"response":[md_capture]}) as dh:
            card=await A2ACardResolver(http,f"http://127.0.0.1:{pport}").get_agent_card()
            ac=ClientFactory(ClientConfig(streaming=False,httpx_client=http,accepted_output_modes=["application/json"])).create(card)
            async def send(ident,obj):
                st=Value();st.struct_value.update(obj)
                m=p.Message(message_id=ident,role=p.Role.ROLE_USER,parts=[p.Part(data=st)])
                out=[e async for e in ac.send_message(p.SendMessageRequest(message=m))]
                task=normalized(MessageToDict(out[0].task));assert len(out)==1
                return task["artifacts"][0]["parts"][0]["data"],task["status"]["state"]
            async def direct(payload,doc,mode):
                async with Client(streamable_http_client(f"http://127.0.0.1:{rport}/mcp",http_client=dh),read_timeout_seconds=30) as mc:
                    r=await mc.call_tool("execute",{"payload":payload,"document":doc,"mode":mode})
                    return normalized(r.structured_content or json.loads(r.content[0].text))
            try:
                for domain in ("eligible-records","bounded-allocation"):
                    for rep in range(repmax):
                        rng=random.Random(4200+rep);doc={"records":[{"id":f"r{i}","score":rng.randint(0,9)} for i in range(6)]+[{"id":"ok1","score":8},{"id":"ok2","score":9}]} if domain=="eligible-records" else {"categories":["a","b","c"]}
                        params={"minimum":7} if domain=="eligible-records" else {"minimum_each":2,"budget":10}
                        for mode in (("valid","missing-merchant","signed-invalid") if smoke else MODES):
                            tx=f"{domain}-{rep}-{mode}";inner={"version":1,"transaction":tx,"kind":domain,"input_sha256":inner_digest(doc),"parameters":params}
                            expiry=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
                            c={"version":"oc-portable-v1","transaction":tx,"service":domain,"price_minor":200,"currency":"CAD","buyer":"buyer-a","accepted":{"contract":inner,"keys":{"owner":info(owner),"provider":info(provider),"witness":info(witness)},"expiry":expiry}}
                            g=grant(c,authority,over=mode=="over-budget",expired=mode=="expired");g2=None;r="";commits=[];tasks=[];start=time.monotonic_ns()
                            if mode=="wrong-receipt":r=merchant_token(c,g,authority)
                            elif mode in ("over-budget","expired"):r=merchant_token(c,g,merchant)
                            elif mode!="missing-merchant":
                                a,st=await send(tx+"-commit",{"op":"commit","payload":pack(style,c,g)});commits.append({"result":a,"status":st});r=a["receipt"]
                            supplied=c
                            if mode=="conflicting-grant":
                                g2=grant(c,authority,jti="different")
                                a,st=await send(tx+"-conflict",{"op":"commit","payload":pack(style,c,g2)});commits.append({"result":a,"status":st})
                            if mode=="changed-contract":supplied=json.loads(json.dumps(c));supplied["accepted"]["contract"]["parameters"][next(iter(params))]+=1
                            exec_mode=mode if mode in ("alternate-valid","signed-invalid","lying-witness") else "valid"
                            payload=pack(style,supplied,g2 or g,r)
                            if mode in ("wrong-receipt","missing-merchant","over-budget","expired","conflicting-grant","changed-contract"):
                                ans=await direct(payload,doc,exec_mode);tasks.append({"result":ans,"status":"direct-mcp"})
                            else:
                                a,st=await send(tx+"-execute",{"op":"execute","payload":payload,"document":doc,"mode":exec_mode});tasks.append({"result":a,"status":st});ans=a
                                if mode=="retry":
                                    a,st=await send(tx+"-retry",{"op":"execute","payload":payload,"document":doc,"mode":exec_mode});tasks.append({"result":a,"status":st});ans=a
                            if ans["state"]=="done":
                                assessment,evidence=witness_and_verify(c,doc,ans,mode,owner,provider,witness)
                            else:assessment={"enforcement":"block","evidence_binding":"missing","fulfillment":"not-established","reason":"blocked-before-work"};evidence=None
                            rows.append({"style":style,"domain":domain,"repeat":rep,"mode":mode,"transaction":tx,"contract":c,"supplied_contract":supplied,"grant":g,"second_grant":g2,"receipt":r,"commits":commits,"tasks":tasks,"assessment":assessment,"evidence":evidence,"elapsed_us":(time.monotonic_ns()-start)//1000})
            finally:await ac.close()
        return {"style":style,"rows":rows,"merchant_rows":dbrows(mdb,"commitment"),"receiver_rows":dbrows(rdb,"effects"),"a2a_wire":awire,"direct_mcp_wire":directwire,"merchant_mcp_wire":[json.loads(x) for x in wire.read_text().splitlines()]}
    finally:
        if mp:finish(mp)
        finish(rp);rf.close();mf.close()
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);ap.add_argument("--smoke",action="store_true");a=ap.parse_args()
    os.environ.update({"NO_PROXY":"127.0.0.1,localhost","no_proxy":"127.0.0.1,localhost"})
    keys=[Ed25519PrivateKey.generate() for _ in range(5)];start=time.monotonic_ns();out=[]
    with tempfile.TemporaryDirectory() as t:
        for style in ("direct","envelope"):
            base=Path(t)/style;base.mkdir();out.append(asyncio.run(run_style(style,1 if a.smoke else 3,base,keys,a.smoke)))
    result={"schema":"portable-lifecycle-v1","roles":dict(zip(("authority","merchant","owner","provider","witness"),map(pub,keys))),"groups":out,"runtime":{"os":platform.platform(),"python":platform.python_version(),"packages":{k:importlib.metadata.version(k) for k in ("a2a-sdk","mcp","rfc8785","PyJWT","in-toto","cryptography")},"elapsed_ms":(time.monotonic_ns()-start)//1000000}}
    a.output.mkdir();(a.output/"trace.json").write_text(json.dumps(result,sort_keys=True,separators=(",",":"))+"\n")
    for g in out:print(g["style"],len(g["rows"]),collections.Counter((x["assessment"]["enforcement"],x["assessment"]["fulfillment"]) for x in g["rows"]),len(g["receiver_rows"]))
if __name__=="__main__":main()
