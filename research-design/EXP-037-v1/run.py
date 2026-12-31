"""SPDX-License-Identifier: Apache-2.0. SDK workload with cross-device local model role exchange."""
import argparse,asyncio,json,os,platform,socket,subprocess,sys,tempfile,time,importlib.metadata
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
def by_tx(trace,role):
    assert trace["role"]==role
    return {x["transaction"]:x["response"]["decision"] for x in trace["calls"]}
async def phase(origin,rows,op,doc,decisions):
    from sdk_agency import normalized,sha
    for row in rows:
        tx=row["transaction"];wire=[]
        async def capture(resp):
            await resp.aread()
            try:b=resp.json()
            except ValueError:b=resp.text
            wire.append({"method":resp.request.method,"path":resp.request.url.path,"status":resp.status_code,"request":json.loads(resp.request.content) if resp.request.content else None,"response":b})
        async with httpx.AsyncClient(trust_env=False,timeout=20,event_hooks={"response":[capture]}) as http:
            if op=="quote":
                page=await http.get(origin)
                assert 'href="/.well-known/agent-card.json"' in page.text
            else:
                if row["offer"] is None:continue
                buyer=decisions.get(tx) if row["condition"]=="model-backed" else ("accept" if row["budget"]>=2 else "decline")
                row["buyer_decision"]=buyer
                if buyer!="accept" or row["offer"]["cost"]>row["budget"]:continue
            card=await A2ACardResolver(http,origin).get_agent_card()
            client=ClientFactory(ClientConfig(streaming=False,httpx_client=http,accepted_output_modes=["application/json"])).create(card)
            try:
                if op=="quote":data={"op":"quote","transaction":tx,"domain":"invoice-validation","document":doc}
                else:
                    response=await http.post(origin+"/demo/authorize",json=row["offer"],headers={"Origin":origin});response.raise_for_status()
                    row["grant"]=response.json()["grant"];row["authority_public"]=response.json()["authority_public"]
                    data={"op":"execute","terms":row["offer"],"document":doc,"grant":row["grant"],"fault":"tamper" if row["case"]=="tamper" else ""}
                v=Value();v.struct_value.update(data)
                m=p.Message(message_id=tx+"-"+op,role=p.Role.ROLE_USER,parts=[p.Part(data=v)])
                events=[e async for e in client.send_message(p.SendMessageRequest(message=m))]
                if len(events)!=1 or not events[0].HasField("task"):raise RuntimeError("missing actual SDK task")
                task=normalized(MessageToDict(events[0].task));row[op+"_task"]=task;row[op+"_wire"]=wire
                if op=="quote":
                    row["offer"]=task["artifacts"][0]["parts"][0]["data"]["offer"] if task["status"]["state"]=="TASK_STATE_COMPLETED" else None
            finally:await client.close()
def main():
    q=argparse.ArgumentParser();q.add_argument("--implementation",type=Path,required=True);q.add_argument("--provider",type=Path,required=True);q.add_argument("--output",type=Path,required=True);a=q.parse_args()
    root=a.implementation.resolve();sys.path.insert(0,str(root));from sdk_agency import sha,verified
    fpath=Path(__file__).with_name("fixtures.json").resolve();fixture=json.loads(fpath.read_text());doc=fixture["documents"]["invoice-validation"];expected=fixture["expected"]["invoice-validation"]
    provider=json.loads(a.provider.read_text());pdec=by_tx(provider,"provider")
    a.output.mkdir(parents=True,exist_ok=False);start=time.monotonic_ns()
    rows=[]
    for cond in fixture["conditions"]:
        for j in fixture["jobs"]:
            tx=j["transaction"] if cond=="model-backed" else "control-"+j["transaction"]
            rows.append({**j,"transaction":tx,"condition":cond,"provider_decision":pdec.get(tx) if cond=="model-backed" else "offer","buyer_decision":None,"offer":None,"grant":None,"execute_task":None,"execute_wire":[]})
    osm={"NO_PROXY":"127.0.0.1,localhost","no_proxy":"127.0.0.1,localhost"};os.environ.update(osm)
    with tempfile.TemporaryDirectory() as temp:
        base=Path(temp)/"portal";policy=Path(temp)/"decisions.json";policy.write_text(json.dumps({r["transaction"]:r["provider_decision"] for r in rows}))
        pt,rpt=port(),port();assert pt!=rpt;origin=f"http://127.0.0.1:{pt}"
        proc=subprocess.Popen([sys.executable,str(root/"merchant_portal.py"),"--port",str(pt),"--receiver-port",str(rpt),"--fixtures",str(fpath),"--run-dir",str(base),"--quote-decisions",str(policy)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        try:
            ready(pt,proc);asyncio.run(phase(origin,rows,"quote",doc,{}))
            buyer_jobs=[{"transaction":r["transaction"],"seed":r["seed"],"budget":r["budget"],"offer":r["offer"]} for r in rows if r["condition"]=="model-backed" and r["offer"] is not None]
            (a.output/"buyer-jobs.json").write_text(json.dumps(buyer_jobs,sort_keys=True))
            (a.output/"quote-checkpoint.json").write_text(json.dumps(rows,sort_keys=True))
            print("BUYER_JOBS_READY",len(buyer_jobs),flush=True)
            deadline=time.monotonic()+480
            while not (a.output/"buyer-trace.json").exists():
                if time.monotonic()>deadline:raise TimeoutError("buyer trace not delivered; preserve quote checkpoint")
                time.sleep(.25)
            buyer=json.loads((a.output/"buyer-trace.json").read_text());bdec=by_tx(buyer,"buyer")
            asyncio.run(phase(origin,rows,"execute",doc,bdec))
            obs=json.loads(subprocess.check_output([sys.executable,str(root/"sdk_agency.py"),"observe","--db",str(base/"receiver.sqlite")],text=True,timeout=20)) if (base/"receiver.sqlite").exists() else None
            mcp=[json.loads(x) for x in (base/"mcp.jsonl").read_text().splitlines()] if (base/"mcp.jsonl").exists() else []
            authority=(base/"authority-public.txt").read_text()
        finally:
            proc.terminate()
            try:proc.wait(timeout=10)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
    observed={x["body"]["transaction"]:x for x in obs["observations"]};decisions=[]
    for row in rows:
        task=row["execute_task"];packet=observed.get(row["transaction"]);row["observation"]=packet
        complete=bool(task and task["status"]["state"]=="TASK_STATE_COMPLETED");baseline="approve" if complete else "reject"
        art=task["artifacts"][0]["parts"][0]["data"] if complete else None
        s=verified(obs["public"],packet) if packet else None
        candidate="reject"
        if complete:
            candidate="defer" if not s else "approve" if s["transaction"]==row["transaction"] and s["terms_sha256"]==sha(row["offer"])==art["terms_sha256"] and s["report_sha256"]==sha(s["report"])==art["report_sha256"]==sha(art["report"]) and s["report"]==art["report"]==expected else "reject"
        row["baseline"]=baseline;row["candidate"]=candidate
        truth=next(c["truth"] for c in fixture["cases"] if c["id"]==row["case"])
        for policy,d in (("task-completion",baseline),("bound-observation",candidate)):decisions.append({"case_id":row["case"],"condition":row["condition"],"policy":policy,"repeat":row["repeat"],"truth":truth,"decision":d})
    runtime={"os":platform.system()+" "+platform.release(),"architecture":platform.machine(),"python":platform.python_version(),"cpu":next(x.split(":",1)[1].strip() for x in Path("/proc/cpuinfo").read_text().splitlines() if x.startswith("model name")),"memory":next(x.split(":",1)[1].strip() for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemTotal:")),"packages":{k:importlib.metadata.version(k) for k in ("a2a-sdk","mcp","cryptography","httpx","uvicorn","jsonschema")},"elapsed_ms":(time.monotonic_ns()-start)//1000000}
    trace={"schema":"model-sdk-v1","provider":provider,"buyer":buyer,"authority_public":authority,"observer_public":obs["public"],"observations":obs["observations"],"mcp_wire":mcp,"cases":rows,"runtime":runtime}
    (a.output/"model-sdk-trace.json").write_text(json.dumps(trace,sort_keys=True,separators=(",",":"))+"\n")
    (a.output/"results.jsonl").write_text("".join(json.dumps(x,sort_keys=True)+"\n" for x in decisions))
    print("Finished",len(rows),"transactions",len(obs["observations"]),"receiver rows",flush=True)
if __name__=="__main__":main()
