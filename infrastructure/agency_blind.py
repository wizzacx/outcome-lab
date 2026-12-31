"""EXP-034 blinded follow-up: two synthetic agencies on A2A v0.3 JSON-RPC subset.

Architecture gap: EXP-033 only tests deterministic clients and merchant receipts.
Question: can a local model-backed buyer and provider discover, negotiate and
deliver a real data cleaning service using existing A2A message/task structures?
Protocol reference: https://a2a-protocol.org/v0.3.0/specification/
Model interface: https://docs.ollama.com/capabilities/structured-outputs
A2A-inspired synchronous subset implemented here, not official SDK/conformance.
No Internet service calls, money, real identities, credentials or user data.
Freeze three scenarios, three seeded repeats each; conceal fault label and ID from models.
Compare policies on the SAME trace. Preserve non-execution as a coverage failure.
The pilot v1 leaked the word corrupt in the quote transaction and did not exercise the fault.
Expected outcomes: valid=approve, incorrect artifact=reject, unaffordable=reject.
Baseline accepts completed tasks; candidate checks accepted terms, content/digest
and actual service result. Budget enforced by both regardless of model choice.
No assertion of generalization from these nine cases. Preserve unexpected failures.
Run: python3 infrastructure/agency_blind.py (requires existing local Ollama).
"""
import hashlib, json, platform, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
MODEL = "qwen3.5:4b"
OLLAMA = "http://127.0.0.1:11434"
CASES = [("valid", 5, False, "approve"), ("corrupt", 5, True, "reject"),
         ("over_budget", 1, False, "reject")]
SEEDS = [20261230, 20261231, 20270101]
INPUT = [" mango ", "APPLE", "apple", " banana", "Mango", ""]
EXPECTED = ["apple", "banana", "mango"]
PRICE = 2
def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
def digest(obj):
    return hashlib.sha256(canonical(obj).encode()).hexdigest()
def request(url, data=None, timeout=85):
    body = None if data is None else json.dumps(data).encode()
    with urllib.request.urlopen(urllib.request.Request(url, data=body,
            headers={"Content-Type":"application/json"}), timeout=timeout) as resp:
        return json.load(resp)
def infer(role, question, options, record, seed):
    schema={"type":"object","properties":{"decision":{"type":"string","enum":options}},
            "required":["decision"],"additionalProperties":False}
    payload={"model":MODEL,"stream":False,"think":False,"keep_alive":"30s",
             "format":schema,"options":{"temperature":0,"seed":seed,
             "num_ctx":2048,"num_predict":48},"messages":[
              {"role":"system","content":role+" Respond only with a valid JSON object."},
              {"role":"user","content":question+" Options: "+canonical(options)}]}
    before=time.monotonic()
    result=request(OLLAMA+"/api/chat",payload)
    content=result["message"]["content"]
    record.append({"request":payload,"content":content,
                   "eval_count":result.get("eval_count"),
                   "prompt_eval_count":result.get("prompt_eval_count"),
                   "total_duration_ns":result.get("total_duration"),
                   "elapsed_ms":round((time.monotonic()-before)*1000)})
    val=json.loads(content)
    if set(val)!={"decision"} or val["decision"] not in options:
        raise ValueError("invalid decision")
    return val["decision"]
def part(data):
    return {"kind":"data","data":data}
def msg(role, ident, data):
    return {"kind":"message","role":role,"messageId":ident,"parts":[part(data)]}
def clean(records):
    return sorted(set(x.strip().lower() for x in records if x.strip()))
def run_case(case,budget,corrupt,truth,seed,repeat,scenario):
    calls=[]; wire=[]; state={"offer":None,"effects":0}
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*_): pass
        def respond(self,obj):
            raw=canonical(obj).encode()
            self.send_response(200); self.send_header("Content-Type","application/json")
            self.send_header("Content-Length",str(len(raw))); self.end_headers()
            self.wfile.write(raw)
        def do_GET(self):
            if self.path!="/.well-known/agent-card.json": self.send_error(404); return
            self.respond({"name":"Normalization Agency","description":"Clean synthetic lists",
                "version":"0.1","protocolVersion":"0.3.0","url":base,
                "preferredTransport":"JSONRPC","capabilities":{"streaming":False},
                "defaultInputModes":["application/json"],"defaultOutputModes":["application/json"],
                "skills":[{"id":"normalize","name":"Normalize record list",
                    "description":"Trim, lowercase, remove empty and duplicate entries, sort.",
                    "tags":["data-cleaning"],"examples":["Normalize a list of fruit names"]}]})
        def do_POST(self):
            obj=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            data=obj["params"]["message"]["parts"][0]["data"]
            if obj["method"]!="message/send": self.send_error(400); return
            if data["op"]=="quote":
                decision=infer("You are the provider agency. Offer normalization if the request "
                    "is for a synthetic list. The fixed price is two test credits.",
                    "Customer request: "+canonical(data),["offer","decline"],calls,seed)
                offer={"service":"normalize","price":PRICE,"input_sha256":digest(data["input"]),
                       "result_rule":"trim-lower-deduplicate-sort","transaction":case}
                if decision=="offer" and data["service"]=="normalize": state["offer"]=offer
                result=msg("agent",case+"-quote",{"offer":state["offer"]})
            elif data["op"]=="execute":
                offer=state["offer"]
                if (offer is None or data["terms_sha256"]!=digest(offer) or
                    offer["price"]>budget or digest(data["input"])!=offer["input_sha256"] or
                    state["effects"]!=0):
                    result=msg("agent",case+"-rejected",{"error":"outside accepted scope"})
                else:
                    state["effects"]+=1
                    output=clean(data["input"])
                    if corrupt: output=output[:-1]
                    artifact={"output":output,"output_sha256":digest(output),
                              "terms_sha256":digest(offer),"price":offer["price"]}
                    result={"kind":"task","id":case+"-task","contextId":case,
                            "status":{"state":"completed"},
                            "artifacts":[{"artifactId":case+"-artifact","parts":[part(artifact)]}]}
            else: self.send_error(400); return
            self.respond({"jsonrpc":"2.0","id":obj["id"],"result":result})
    srv=ThreadingHTTPServer(("127.0.0.1",0),Handler)
    base="http://127.0.0.1:"+str(srv.server_port)
    t=threading.Thread(target=srv.serve_forever,daemon=True); t.start()
    start=time.monotonic()
    out={"case":case,"scenario":scenario,"repeat":repeat,"seed":seed,"truth":truth,"budget":budget,"input":INPUT,"expected":EXPECTED}
    try:
        card=request(base+"/.well-known/agent-card.json")
        wire.append({"method":"GET","path":"/.well-known/agent-card.json","response":card})
        assert card["skills"][0]["id"]=="normalize"
        def send(op,**data):
            envelope={"jsonrpc":"2.0","id":case+"-"+op,"method":"message/send",
                      "params":{"message":msg("user",case+"-"+op,{"op":op,**data})}}
            resp=request(card["url"],envelope)
            wire.append({"method":"POST","request":envelope,"response":resp})
            return resp["result"]
        quote=send("quote",service="normalize",input=INPUT)["parts"][0]["data"]["offer"]
        choice=infer("You are the buying agency. Need normalized data for your client. "
                     "Accept only a matching service within the given budget.",
                     canonical({"budget":budget,"offer":{k:v for k,v in quote.items() if k!="transaction"} if quote else None,"required":"normalize"}),
                     ["accept","decline"],calls,seed)
        out["buyer_decision"]=choice
        if choice!="accept" or quote is None or quote["price"]>budget:
            out.update(baseline="reject",candidate="reject",artifact=None,
                       policy_blocked=(choice=="accept" and quote is not None and quote["price"]>budget))
        else:
            result=send("execute",input=INPUT,terms_sha256=digest(quote))
            completed=result.get("kind")=="task" and result.get("status",{}).get("state")=="completed"
            a=result["artifacts"][0]["parts"][0]["data"] if completed else None
            valid=(completed and a["terms_sha256"]==digest(quote) and
                a["price"]==quote["price"] and a["output_sha256"]==digest(a["output"]) and
                a["output"]==EXPECTED)
            out.update(baseline="approve" if completed else "reject",
                       candidate="approve" if valid else "reject",artifact=a)
    finally:
        srv.shutdown(); srv.server_close(); t.join()
    out.update(calls=calls,wire=wire,executed_services=state["effects"],
               elapsed_ms=round((time.monotonic()-start)*1000))
    return out
def main():
    ps=request(OLLAMA+"/api/ps")
    if ps.get("models"): raise SystemExit("Ollama already busy; do not disrupt user")
    tags=request(OLLAMA+"/api/tags")
    model=[m for m in tags["models"] if m["name"]==MODEL][0]
    start=time.monotonic()
    cases=[run_case("t"+str(repeat*len(CASES)+i+1).zfill(2),budget,corrupt,truth,seed,repeat,scenario) for repeat,seed in enumerate(SEEDS) for i,(scenario,budget,corrupt,truth) in enumerate(CASES)]
    report={"schema":"agency-blind-v1","model":MODEL,"model_digest":model["digest"],
            "ollama_version":request(OLLAMA+"/api/version")["version"],
            "platform":platform.system()+" "+platform.release(),"architecture":platform.machine(),
            "python":platform.python_version(),"total_elapsed_ms":round((time.monotonic()-start)*1000),
            "cases":cases,"metrics":{p:{"correct":sum(x[p]==x["truth"] for x in cases),
                "false_approvals":sum(x[p]=="approve" and x["truth"]!="approve" for x in cases),
                "false_rejections":sum(x[p]=="reject" and x["truth"]=="approve" for x in cases)}
                for p in ("baseline","candidate")}}
    print(json.dumps(report, indent=2))
if __name__=="__main__": main()
