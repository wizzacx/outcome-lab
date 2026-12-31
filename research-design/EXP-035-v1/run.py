"""Frozen SDK integration workload; no model inference or commercial activity."""
import argparse, asyncio, hashlib, importlib.metadata, json, os, platform, socket, subprocess, sys, tempfile, time
from pathlib import Path
from google.protobuf.json_format import MessageToDict
from google.protobuf.struct_pb2 import Value
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from a2a.client import ClientConfig,ClientFactory,A2ACardResolver
from a2a.types import a2a_pb2 as p
import httpx

def port():
    with socket.socket() as s:s.bind(("127.0.0.1",0));return s.getsockname()[1]
def data(obj):
    st=Value();st.struct_value.update(obj);return p.Part(data=st)
def ready(pt,proc):
    for i in range(200):
        if proc.poll() is not None:raise RuntimeError("service exited during startup")
        try:
            with socket.create_connection(("127.0.0.1",pt),timeout=.1):return
        except OSError:time.sleep(.05)
    raise RuntimeError("service not ready")
async def cases(args,agency,fixture,authority,db,receiver_pt,provider_pt):
    from sdk_agency import canon,sha,signed,pub,verified,normalized
    wire=[];out=[]
    async def capture(response):
        await response.aread()
        req=response.request
        try: q=json.loads(req.content) if req.content else None
        except Exception:q=None
        try: body=response.json()
        except Exception:body={"http_error":response.status_code}
        wire.append({"method":req.method,"path":req.url.path,"status":response.status_code,"request":q,"response":body,
                     "request_bytes":len(req.content),"response_bytes":len(response.content)})
    async with httpx.AsyncClient(timeout=20,trust_env=False,event_hooks={"response":[capture]}) as http:
        card=await A2ACardResolver(http,f"http://127.0.0.1:{provider_pt}").get_agent_card()
        assert card.skills[0].id=="schema-check"
        client=ClientFactory(ClientConfig(streaming=False,httpx_client=http,accepted_output_modes=["application/json"])).create(card)
        try:
            async def send(id_,obj):
                start=time.monotonic_ns()
                message=p.Message(message_id=id_,role=p.Role.ROLE_USER,parts=[data(obj)])
                events=[e async for e in client.send_message(p.SendMessageRequest(message=message))]
                if len(events)!=1 or not events[0].HasField("task"):raise RuntimeError("unexpected SDK response")
                task=normalized(MessageToDict(events[0].task))
                task["elapsed_us"]=(time.monotonic_ns()-start)//1000
                return task
            for rep in range(1,4 if not args.smoke else 2):
                for domain in fixture["domains"][:1] if args.smoke else fixture["domains"]:
                    for case in fixture["cases"][:1] if args.smoke else fixture["cases"]:
                        mode=case["id"];tx=f"{domain}-{rep}-{mode}"
                        doc=fixture["documents"][domain]
                        quote=await send(tx+"-quote",{"op":"quote","transaction":tx,"domain":domain,"document":doc})
                        offer=quote["artifacts"][0]["parts"][0]["data"]["offer"]
                        assert offer=={"transaction":tx,"service":"schema-check","domain":domain,"cost":2,"input_sha256":sha(doc)}
                        issued=int(time.time())
                        scope={"aud":"outcome-schema-receiver","transaction":tx,"terms_sha256":sha(offer),"expires":issued-1 if mode=="expired-grant" else issued+300,"max_cost":2}
                        grant=signed(authority,scope)
                        if mode=="forged-grant":grant["signature"]="00"*64
                        supplied=dict(doc)
                        if mode=="altered-document":supplied["extra"]="different"
                        def request(fault=None):return {"op":"execute","terms":offer,"document":supplied,"grant":grant,"fault":fault or ""}
                        start=time.monotonic_ns()
                        if mode=="retry-after-failed-task":
                            first=await send(tx+"-first",request("failed-task-after-effect"))
                            tasks=[first,await send(tx+"-retry",request())]
                        elif mode=="concurrent-retry":
                            tasks=await asyncio.gather(send(tx+"-a",request()),send(tx+"-b",request()))
                        else:tasks=[await send(tx+"-execute",request("tamper" if mode=="tamper" else None))]
                        out.append({"domain":domain,"repeat":rep,"case":mode,"transaction":tx,"quote":quote,"offer":offer,"document":supplied,
                            "grant":grant,"issued":issued,"tasks":tasks,"elapsed_us":(time.monotonic_ns()-start)//1000})
        finally:await client.close()
    obs=json.loads(subprocess.check_output([sys.executable,str(agency),"observe","--db",str(db)],text=True,timeout=20))
    observed={v["body"]["transaction"]:v for v in obs["observations"]}
    for c in out:
        final=c["tasks"][-1];complete=final["status"]["state"]=="TASK_STATE_COMPLETED"
        artifact=final["artifacts"][0]["parts"][0]["data"] if final.get("artifacts") else None
        c["artifact"]=artifact
        packet=observed.get(c["transaction"])
        c["receiver_observation"]=packet
        provided=None if c["case"]=="missing-observation" else packet
        c["delivered_observation"]=provided
        statement=verified(obs["public"],provided) if provided else None
        c["baseline"]="approve" if complete else "reject"
        if not complete:c["candidate"]="reject"
        elif statement is None:c["candidate"]="defer"
        else:
            valid=(statement["transaction"]==c["transaction"] and statement["terms_sha256"]==sha(c["offer"])==artifact["terms_sha256"]
               and statement["report_sha256"]==sha(statement["report"])==artifact["report_sha256"]==sha(artifact["report"])
               and statement["report"]==artifact["report"]==fixture["expected"][c["domain"]])
            c["candidate"]="approve" if valid else "reject"
    return {"schema":"sdk-agency-v1","authority_public":pub(authority),"observer_public":obs["public"],"observations":obs["observations"],
        "card":normalized(MessageToDict(card)),"cases":out,"wire":wire}
def main():
    q=argparse.ArgumentParser();q.add_argument("--implementation",type=Path,required=True);q.add_argument("--output",type=Path,required=True);q.add_argument("--smoke",action="store_true");args=q.parse_args()
    sys.path.insert(0,str(args.implementation.resolve()))
    os.environ["NO_PROXY"]="127.0.0.1,localhost";os.environ["no_proxy"]="127.0.0.1,localhost"
    from sdk_agency import pub
    agency=args.implementation.resolve()/"sdk_agency.py";path=Path(__file__).with_name("fixtures.json").resolve();fixture=json.loads(path.read_text())
    start=time.monotonic_ns();authority=Ed25519PrivateKey.generate()
    with tempfile.TemporaryDirectory() as t:
        db=Path(t)/"receiver.sqlite";mcp_wire=Path(t)/"mcp-wire.jsonl";rport,pport=port(),port()
        assert rport!=pport
        processes=[]
        try:
            r=subprocess.Popen([sys.executable,str(agency),"receiver","--port",str(rport),"--db",str(db),"--fixtures",str(path),"--authority",pub(authority)],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True)
            processes.append(r);ready(rport,r)
            s=subprocess.Popen([sys.executable,str(agency),"provider","--port",str(pport),"--receiver",f"http://127.0.0.1:{rport}/mcp","--wire",str(mcp_wire)],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True)
            processes.append(s);ready(pport,s)
            trace=asyncio.run(cases(args,agency,fixture,authority,db,rport,pport))
            trace["mcp_wire"]=[json.loads(line) for line in mcp_wire.read_text().splitlines()]
        finally:
            for proc in reversed(processes):
                proc.terminate()
                try:_,err=proc.communicate(timeout=5)
                except subprocess.TimeoutExpired:proc.kill();_,err=proc.communicate()
                if err and args.smoke:print(err[-2500:],file=sys.stderr)
    trace["runtime"]={"os":platform.system()+" "+platform.release(),"architecture":platform.machine(),"python":platform.python_version(),
        "cpu":next((x.split(":",1)[1].strip() for x in Path("/proc/cpuinfo").read_text().splitlines() if x.startswith("model name")),"unknown"),
        "memory":next(x.split(":",1)[1].strip() for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemTotal:")),
        "packages":{k:importlib.metadata.version(k) for k in ("a2a-sdk","mcp","cryptography","jsonschema","uvicorn","httpx")},"elapsed_ms":(time.monotonic_ns()-start)//1000000}
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"sdk-trace.json").write_text(json.dumps(trace,indent=2,sort_keys=True)+"\n")
    print("cases",len(trace["cases"]),"effects",len(trace["observations"]), "elapsed",trace["runtime"]["elapsed_ms"])
if __name__=="__main__":main()
