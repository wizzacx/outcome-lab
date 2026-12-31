"""SPDX-License-Identifier: Apache-2.0. Frozen merchant portal interoperability workload."""
import argparse, asyncio, importlib.metadata, json, os, platform, re, socket, subprocess, sys, tempfile, time
from pathlib import Path
import httpx
from a2a.client import A2ACardResolver, ClientConfig, ClientFactory
from a2a.types import a2a_pb2 as p
from google.protobuf.json_format import MessageToDict
from google.protobuf.struct_pb2 import Value
def port():
    with socket.socket() as s:s.bind(("127.0.0.1",0));return s.getsockname()[1]
def ready(port,proc):
    for _ in range(250):
        if proc.poll() is not None:raise RuntimeError("portal exited")
        try:
            with socket.create_connection(("127.0.0.1",port),timeout=.1):return
        except OSError:time.sleep(.05)
    raise RuntimeError("portal not ready")
async def python_peer(origin,tx,mode,doc):
    from sdk_agency import sha,normalized
    wire=[]
    async def capture(resp):
        await resp.aread()
        try:body=resp.json()
        except ValueError:body=resp.text
        wire.append({"method":resp.request.method,"path":resp.request.url.path,"status":resp.status_code,
          "request":json.loads(resp.request.content) if resp.request.content else None,"response":body})
    async with httpx.AsyncClient(trust_env=False,timeout=20,event_hooks={"response":[capture]}) as h:
        page=await h.get(origin)
        link=re.search(r'<link rel="alternate" type="application/json" title="A2A Agent Card" href="([^"]+)">',page.text).group(1)
        if link!="/.well-known/agent-card.json":raise RuntimeError("card link missing")
        card=await A2ACardResolver(h,origin).get_agent_card()
        client=ClientFactory(ClientConfig(streaming=False,httpx_client=h,accepted_output_modes=["application/json"])).create(card)
        async def send(op,body):
            value=Value();value.struct_value.update({"op":op,**body})
            m=p.Message(message_id=tx+"-"+op,role=p.Role.ROLE_USER,parts=[p.Part(data=value)])
            events=[e async for e in client.send_message(p.SendMessageRequest(message=m))]
            if len(events)!=1 or not events[0].HasField("task"):raise RuntimeError("missing task")
            return normalized(MessageToDict(events[0].task))
        try:
            quote=await send("quote",{"transaction":tx,"domain":"invoice-validation","document":doc})
            offer=quote["artifacts"][0]["parts"][0]["data"]["offer"]
            assert offer=={"transaction":tx,"service":"schema-check","domain":"invoice-validation","cost":2,"input_sha256":sha(doc)}
            reply=await h.post(origin+"/demo/authorize",json=offer,headers={"Origin":origin})
            reply.raise_for_status();grant=reply.json()["grant"]
            task=await send("execute",{"terms":offer,"document":doc,"grant":grant,"fault":"tamper" if mode=="tamper" else ""})
        finally:await client.close()
    return {"client":"python-sdk","transaction":tx,"case":mode,"link":link,"quote":quote,"offer":offer,"grant":grant,"authority_public":reply.json()["authority_public"],"task":task,"wire":wire}
def main():
    parser=argparse.ArgumentParser();parser.add_argument("--implementation",type=Path,required=True);parser.add_argument("--output",type=Path,required=True);args=parser.parse_args()
    root=args.implementation.resolve();sys.path.insert(0,str(root));from sdk_agency import sha,verified
    web=root/"merchant-web";web=web if web.is_dir() else root
    fixture_path=Path(__file__).with_name("fixtures.json").resolve();fixture=json.loads(fixture_path.read_text())
    doc=fixture["documents"]["invoice-validation"];expected=fixture["expected"]["invoice-validation"]
    os.environ.update({"NO_PROXY":"127.0.0.1,localhost","no_proxy":"127.0.0.1,localhost"})
    start=time.monotonic_ns();rows=[];browsers=[];decisions=[]
    with tempfile.TemporaryDirectory() as temp:
        base=Path(temp)/"portal";a,b=port(),port()
        if a==b:raise RuntimeError("port collision")
        origin=f"http://127.0.0.1:{a}"
        proc=subprocess.Popen([sys.executable,str(root/"merchant_portal.py"),"--port",str(a),"--receiver-port",str(b),"--fixtures",str(fixture_path),"--run-dir",str(base)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        try:
            ready(a,proc)
            for rep in range(1,fixture["repeats"]+1):
                for condition in fixture["clients"]:
                    for case in fixture["cases"]:
                        mode=case["id"];tx=f"{condition}-{rep}-{mode}";began=time.monotonic_ns()
                        if condition=="python-sdk":row=asyncio.run(python_peer(origin,tx,mode,doc))
                        else:row=json.loads(subprocess.check_output(["node",str(web/"peer.mjs"),origin,tx,mode],text=True,timeout=30))
                        row["repeat"]=rep;row["elapsed_us"]=(time.monotonic_ns()-began)//1000;rows.append(row)
                browser=json.loads(subprocess.check_output(["node",str(web/"browser-test.mjs"),origin],text=True,timeout=90))
                browser["repeat"]=rep;browsers.append(browser)
            observations=json.loads(subprocess.check_output([sys.executable,str(root/"sdk_agency.py"),"observe","--db",str(base/"receiver.sqlite")],text=True,timeout=20))
            pub=(base/"authority-public.txt").read_text()
            mcp=[json.loads(x) for x in (base/"mcp.jsonl").read_text().splitlines()]
            browser_wire=[json.loads(x) for x in (base/"browser.jsonl").read_text().splitlines()]
        finally:
            proc.terminate()
            try:proc.wait(timeout=10)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
    by_tx={x["body"]["transaction"]:x for x in observations["observations"]}
    for row in rows:
        packet=by_tx.get(row["transaction"]);row["receiver_observation"]=packet
        row["delivered_observation"]=None if row["case"]=="missing-observation" else packet
        statement=verified(observations["public"],row["delivered_observation"]) if row["delivered_observation"] else None
        task=row["task"];complete=task["status"]["state"]=="TASK_STATE_COMPLETED";art=task["artifacts"][0]["parts"][0]["data"]
        baseline="approve" if complete else "reject"
        if not complete:candidate="reject"
        elif statement is None:candidate="defer"
        else:
            candidate="approve" if (statement["transaction"]==row["transaction"] and statement["terms_sha256"]==sha(row["offer"])==art["terms_sha256"] and statement["report_sha256"]==sha(statement["report"])==art["report_sha256"]==sha(art["report"]) and statement["report"]==art["report"]==expected) else "reject"
        row["baseline"]=baseline;row["candidate"]=candidate
        truth=next(c["truth"] for c in fixture["cases"] if c["id"]==row["case"])
        for pol,decision in (("task-completion",baseline),("bound-observation",candidate)):
            decisions.append({"case_id":row["case"],"condition":row["client"],"policy":pol,"repeat":row["repeat"],"truth":truth,"decision":decision})
    runtime={"os":platform.system()+" "+platform.release(),"architecture":platform.machine(),"python":platform.python_version(),
     "cpu":next(x.split(":",1)[1].strip() for x in Path("/proc/cpuinfo").read_text().splitlines() if x.startswith("model name")),
     "memory":next(x.split(":",1)[1].strip() for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemTotal:")),
     "packages":{k:importlib.metadata.version(k) for k in ("a2a-sdk","mcp","cryptography","jsonschema","uvicorn","httpx")},
     "node":subprocess.check_output(["node","--version"],text=True).strip(),"typescript_sdk":"1.3.0","browser":browsers[0]["browser"],"elapsed_ms":(time.monotonic_ns()-start)//1000000}
    trace={"schema":"merchant-portal-v1","authority_public":pub,"observer_public":observations["public"],"observations":observations["observations"],"cases":rows,"browsers":browsers,"browser_wire":browser_wire,"mcp_wire":mcp,"runtime":runtime}
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"portal-trace.json").write_text(json.dumps(trace,sort_keys=True,separators=(",",":"))+"\n")
    (args.output/"results.jsonl").write_text("".join(json.dumps(x,sort_keys=True)+"\n" for x in decisions))
    print("Peer transactions",len(rows),"browser flows",len(browsers),"ledger rows",len(observations["observations"]),"elapsed",runtime["elapsed_ms"])
if __name__=="__main__":main()
