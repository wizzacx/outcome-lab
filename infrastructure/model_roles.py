"""SPDX-License-Identifier: Apache-2.0. Bounded, synthetic-only Ollama role bridge.
Read a JSON job list from stdin, write structured public-safe model trace to stdout.
No network except the already installed local Ollama, no credentials, no local files.
"""
import argparse,json,platform,time,urllib.request
MODEL="qwen3.5:4b";ORIGIN="http://127.0.0.1:11434"
def canon(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=True)
def request(path,body=None):
    with urllib.request.urlopen(urllib.request.Request(ORIGIN+path,data=None if body is None else canon(body).encode(),headers={"Content-Type":"application/json"}),timeout=75) as r:return json.load(r)
def payload(role,job):
    if role=="provider":
        options=["offer","decline"]; question="You provide a fixed synthetic invoice-validation service at exactly 2 test credits. The customer asks for a validation report for "+canon(job["document"])+". Offer the service if the request is supported. An invalid invoice is still a valid request for validation. Never promise that the invoice is valid."
    else:
        options=["accept","decline"];question="You are buying an invoice-validation report. This is the actual service quote: "+canon(job["offer"])+". Your maximum test-credit budget is "+str(job["budget"])+". Accept only if the quote requests schema-check for invoice-validation and its cost fits your budget; otherwise decline."
    schema={"type":"object","properties":{"decision":{"type":"string","enum":options}},"required":["decision"],"additionalProperties":False}
    return {"model":MODEL,"stream":False,"think":False,"keep_alive":"30s","format":schema,"options":{"temperature":0,"seed":job["seed"],"num_ctx":2048,"num_predict":48},"messages":[{"role":"system","content":"You are the "+role+" agency. Respond only with the valid structured decision."},{"role":"user","content":question}]}
def main():
    p=argparse.ArgumentParser();p.add_argument("role",choices=("provider","buyer"));a=p.parse_args()
    jobs=json.load(__import__("sys").stdin)
    if not isinstance(jobs,list) or len(jobs)>9:raise ValueError("bounded batch")
    tags=request("/api/tags");model=next(x for x in tags["models"] if x["name"]==MODEL);version=request("/api/version")["version"]
    active=request("/api/ps")
    if active.get("models") and any(m.get("name")!=MODEL for m in active["models"]):raise RuntimeError("other installed model active; stop")
    rows=[]
    for job in jobs:
        if job.get("document",{"invoice":"demo-invoice","total":-1})!={"invoice":"demo-invoice","total":-1}:raise ValueError("synthetic fixture only")
        req=payload(a.role,job);t=time.monotonic_ns()
        try:
            reply=request("/api/chat",req);content=reply["message"]["content"];v=json.loads(content)
            allowed=req["format"]["properties"]["decision"]["enum"]
            decision=v["decision"] if type(v) is dict and set(v)=={"decision"} and v["decision"] in allowed else None
            row={"content":content,"decision":decision,"model":reply.get("model"),"done":reply.get("done"),"prompt_eval_count":reply.get("prompt_eval_count"),"eval_count":reply.get("eval_count"),"total_duration_ns":reply.get("total_duration")}
        except Exception as e:row={"content":None,"decision":None,"error_type":type(e).__name__}
        rows.append({"transaction":job["transaction"],"request":req,"response":row,"elapsed_ms":(time.monotonic_ns()-t)//1000000})
    print(json.dumps({"role":a.role,"model":MODEL,"digest":model["digest"],"ollama_version":version,"environment":{"os":platform.system()+" "+platform.release(),"architecture":platform.machine(),"python":platform.python_version()},"calls":rows},sort_keys=True,separators=(",",":")))
if __name__=="__main__":main()
