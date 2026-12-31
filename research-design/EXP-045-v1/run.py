import argparse,importlib.util,json,os,platform,subprocess,sys,tempfile,time,urllib.request,urllib.error,socket
from pathlib import Path
from scenario import PEERS,VERSIONS,CASES,requests,mode
HERE=Path(__file__).resolve().parent;PREV=HERE.parent/"EXP-044-v1"
# Existing standard comparator, not candidate mapping implementation.
sys.path.insert(0,str(PREV))
from standards.validate import map_record
ARMS=("direct","profile","jq")
def port():
    with socket.socket() as s:s.bind(("127.0.0.1",0));return s.getsockname()[1]
def call(url,path,raw=None):
    req=urllib.request.Request(url+path,data=None if raw is None else raw.encode(),headers={"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(req,timeout=10) as r:return json.load(r)
    except urllib.error.HTTPError as e:return json.load(e)
def start(peer,db):
    p=port();prefix=[sys.executable,"-B",str(PREV/peer/"service.py")] if peer=="python" else ["node",str(PREV/peer/"service.mjs")]
    proc=subprocess.Popen(prefix+["--port",str(p),"--db",str(db)],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE);url=f"http://127.0.0.1:{p}"
    for _ in range(200):
        if proc.poll() is not None:raise RuntimeError(proc.stderr.read())
        try:call(url,"/health");return proc,url
        except OSError:time.sleep(.03)
    proc.terminate();proc.wait();raise RuntimeError("startup timeout")
def normalize(peer,raw):
    cmd=[sys.executable,"-B",str(HERE/peer/"normalize.py")] if peer=="python" else ["node",str(HERE/peer/"normalize.mjs")]
    ans=subprocess.run(cmd,input=raw,text=True,capture_output=True,check=True,timeout=5)
    return json.loads(ans.stdout)
def mapped(arm,peer,raw,url):
    if raw is None:return {"status":"hold"}
    return map_record(peer,mode(raw,arm)) if arm=="jq" else call(url,"/map",mode(raw,arm))
def agree(x):return x[0]["status"]==x[1]["status"]=="mapped" and x[0]["terms"]==x[1]["terms"]
def main(output):
    os.environ.update({"NO_PROXY":"127.0.0.1,localhost","no_proxy":"127.0.0.1,localhost"})
    at=time.monotonic_ns();rows=[]
    with tempfile.TemporaryDirectory() as d:
        procs={};urls={}
        try:
            for peer in PEERS:procs[peer],urls[peer]=start(peer,Path(d)/(peer+".db"))
            idx=0
            for a in VERSIONS:
                for b in VERSIONS:
                    for side in PEERS:
                        for case in CASES:
                            src=requests(a,b,side,case,idx);norm=[normalize(p,r) for p,r in zip(PEERS,src)]
                            corrected=[json.dumps(n,separators=(",",":"),ensure_ascii=True) if n is not None else None for n in norm]
                            # Normalize serialization deterministically; preserve numeric meaning.
                            res={}
                            for arm in ARMS:
                                before=[mapped(arm,p,r,urls[p]) for p,r in zip(PEERS,src)]
                                after=[mapped(arm,p,r,urls[p]) for p,r in zip(PEERS,corrected)]
                                res[arm]={"raw":before,"corrected":after,"raw_agreement":agree(before),"corrected_agreement":agree(after)}
                            rows.append({"a":a,"b":b,"side":side,"case":case,"index":idx,"input":src,"normalized":norm,"outcomes":res});idx+=1
        finally:
            for p in procs.values():p.terminate();p.wait(timeout=10);p.stderr.close()
    output.mkdir();(output/"trace.json").write_text(json.dumps({"schema":"exact-ingress-v1","rows":rows,"runtime":{"python":platform.python_version(),"node":subprocess.check_output(["node","--version"],text=True).strip(),"jq":subprocess.check_output(["jq","--version"],text=True).strip(),"os":platform.platform(),"elapsed_ms":(time.monotonic_ns()-at)//1000000}},sort_keys=True,separators=(",",":"))+"\n")
    print("Recorded",len(rows),"symmetric version/side scenarios")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);main(p.parse_args().output)
