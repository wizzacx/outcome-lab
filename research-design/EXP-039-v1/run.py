"""Actual in-toto comparison; two complete policies and separately obtained evidence."""
import argparse,datetime,hashlib,importlib.metadata,json,os,platform,random,shutil,subprocess,sys,tempfile,time,urllib.request
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PrivateFormat,NoEncryption
from securesystemslib.signer import CryptoSigner
from in_toto.models.layout import Layout,Step,Inspection
from in_toto.models.metadata import Metadata
from in_toto.exceptions import LinkNotFoundError, BadReturnValueError, RuleVerificationError, SignatureVerificationError, ThresholdVerificationError, LayoutExpiredError
from in_toto.verifylib import in_toto_verify
HERE=Path(__file__).resolve().parent

def manual_layout(c,owner,provider,witness,expiry,digest):
    """Manual competent in-toto policy, individually authored rules, not compiler."""
    pk,wk=provider.keyid,witness.keyid
    deliver=Step(name="deliver",pubkeys=[pk],threshold=1,
      expected_materials=[["REQUIRE","contract.json"],["REQUIRE","input.json"],["ALLOW","contract.json"],["ALLOW","input.json"],["DISALLOW","*"]],
      expected_products=[["REQUIRE","result.json"],["ALLOW","result.json"],["DISALLOW","*"]])
    obs=Step(name="observe",pubkeys=[wk],threshold=1,
      expected_materials=[["REQUIRE","contract.json"],["REQUIRE","input.json"],["REQUIRE","result.json"],["MATCH","contract.json","WITH","MATERIALS","FROM","deliver"],["MATCH","input.json","WITH","MATERIALS","FROM","deliver"],["MATCH","result.json","WITH","PRODUCTS","FROM","deliver"],["DISALLOW","*"]],
      expected_products=[["REQUIRE","verdict.json"],["ALLOW","verdict.json"],["DISALLOW","*"]])
    inspect=Inspection(name="contract-check",run=["python3","-B","inspection.py",digest(c)],
      expected_materials=[["REQUIRE","contract.json"],["REQUIRE","input.json"],["REQUIRE","result.json"],["REQUIRE","verdict.json"],["MATCH","contract.json","WITH","MATERIALS","FROM","observe"],["MATCH","input.json","WITH","MATERIALS","FROM","observe"],["MATCH","result.json","WITH","MATERIALS","FROM","observe"],["MATCH","verdict.json","WITH","PRODUCTS","FROM","observe"],["ALLOW","inspection.py"],["DISALLOW","*"]])
    return Layout(steps=[deliver,obs],inspect=[inspect],keys={pk:{"keyid":pk,**provider.to_dict()},wk:{"keyid":wk,**witness.to_dict()}},expires=expiry,readme="Manual in-toto contract policy "+digest(c))

def keyfile(path):
    key=Ed25519PrivateKey.generate();path.write_bytes(key.private_bytes(Encoding.PEM,PrivateFormat.PKCS8,NoEncryption()));path.chmod(0o600)
    return CryptoSigner(key)
def server(folder,log):
    # actual HTTP service in separate subprocess; reports port to stdout, logs requests.
    code="from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler; s=ThreadingHTTPServer(('127.0.0.1',0),SimpleHTTPRequestHandler); print(s.server_port,flush=True); s.serve_forever()"
    f=log.open("w");proc=subprocess.Popen([sys.executable,"-u","-c",code],cwd=folder,stdout=subprocess.PIPE,stderr=f,text=True)
    port=int(proc.stdout.readline());return proc,f,"http://127.0.0.1:"+str(port)
def end(proc,f):
    proc.terminate();proc.wait(timeout=5);proc.stdout.close();f.close()
def copy_bytes(src,dst,names):
    for n in names:shutil.copyfile(src/n,dst/n)
def run(a):
    root=a.implementation.resolve();sys.path.insert(0,str(root))
    from contract_verifier import canonical,digest,write,load,compile_layout,signed_layout,verify_layout,verify_contract
    f=json.loads((HERE/"fixtures.json").read_text());domains=f["domains"][:1] if a.smoke else f["domains"];rows=[];traces=[]
    now=datetime.datetime.now(datetime.timezone.utc);expiry=(now+datetime.timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
    for d in domains:
      for rep in range(1,2 if a.smoke else 4):
        rng=random.Random(f["seeds"][rep-1])
        src={"records":[{"id":f"r{i}","score":rng.randint(0,9)} for i in range(6)]+[{"id":"eligible-a","score":8},{"id":"eligible-b","score":9}]} if d=="eligible-records" else {"categories":["materials","labor","delivery"]}
        for x in f["scenarios"]:
          mode=x["id"]
          with tempfile.TemporaryDirectory() as td:
            base=Path(td);buyer=base/"buyer";merchant=base/"merchant";delivery=base/"delivery";witness=base/"witness";links=base/"links";verify=base/"verify"
            for p in (buyer,merchant,delivery,witness,links,verify):p.mkdir()
            owner=keyfile(base/"owner.key");provider=keyfile(base/"provider.key");obs=keyfile(base/"witness.key")
            c={"version":1,"transaction":f"{d}-{rep}-{mode}","kind":d,"input_sha256":digest(src),"parameters":f["parameters"][d]}
            write(buyer/"contract.json",c);write(buyer/"input.json",src);copy_bytes(buyer,merchant,["contract.json","input.json"])
            # Both contracts signed BEFORE merchant delivers anything.
            layouts={"manual-in-toto-policy":signed_layout(manual_layout(c,owner,provider.public_key,obs.public_key,expiry,digest),owner),
                     "contract-compiled-in-toto":signed_layout(compile_layout(c,provider.public_key,obs.public_key,expiry),owner)}
            for p in (merchant,witness):shutil.copyfile(HERE/"role.py",p/"role.py")
            args=[sys.executable,str(HERE/"sign_role.py"),"deliver",mode,"role.py",str(base/"provider.key"),str(links),"",""]
            subprocess.run(args,cwd=merchant,check=True,capture_output=True,timeout=20)
            copy_bytes(merchant,delivery,["result.json"]);original=load(delivery/"result.json")
            bp,bf,bu=server(buyer,base/"buyer-http.log");dp,df,du=server(delivery,base/"delivery-http.log")
            try:
              if mode!="missing-witness":
                signer=base/("provider.key" if mode=="wrong-witness-key" else "witness.key")
                subprocess.run([sys.executable,str(HERE/"sign_role.py"),"observe",mode,"role.py",str(signer),str(links),bu,du],cwd=witness,check=True,capture_output=True,timeout=20)
                if mode=="wrong-witness-key":
                    # Wrong signer link occupies designated slot so upstream checks its signature.
                    wrong=next(links.glob("observe.*.link"));wrong.rename(links/f"observe.{obs.public_key.keyid[:8]}.link")
              if mode=="tamper-delivery":
                # Semantically acceptable alternative or changed bytes, but not attested bytes.
                if d=="eligible-records":write(delivery/"result.json",{"ids":list(reversed(original["ids"]))})
                else:
                    changed=json.loads(json.dumps(original));changed["allocation"]["materials"]+=1;write(delivery/"result.json",changed)
              if mode=="wrong-contract":
                changed=dict(c,transaction=c["transaction"]+"-other");write(buyer/"contract.json",changed)
              for n in ("contract.json","input.json","result.json"):
                with urllib.request.urlopen((du if n=="result.json" else bu)+"/"+n,timeout=5) as resp:(verify/n).write_bytes(resp.read())
              if (witness/"verdict.json").exists():copy_bytes(witness,verify,["verdict.json"])
            finally:end(bp,bf);end(dp,df)
            shutil.copyfile(root/"inspection.py",verify/"inspection.py")
            results={}
            cwd=Path.cwd()
            try:
                os.chdir(verify)
                for policy,layout in layouts.items():
                    st=time.monotonic_ns()
                    try:
                        if policy=="contract-compiled-in-toto":
                            verify_contract(c,layout,owner.public_key,provider.public_key,obs.public_key,expiry,links)
                        else:verify_layout(layout,owner.public_key,links)
                        dec="approve";reason="verified"
                    except LinkNotFoundError as e:dec="defer" if not any(links.glob("observe.*.link")) else "reject";reason=type(e).__name__
                    except (BadReturnValueError,RuleVerificationError,SignatureVerificationError,ThresholdVerificationError,LayoutExpiredError) as e:dec="reject";reason=type(e).__name__
                    results[policy]={"decision":dec,"reason":reason,"elapsed_us":(time.monotonic_ns()-st)//1000}
                    rows.append({"case_id":mode,"condition":d,"policy":policy,"repeat":rep,"truth":x["truth"],"decision":dec})
            finally:os.chdir(cwd)
            traces.append({"condition":d,"repeat":rep,"case":mode,"contract":c,"input":src,"original_result":original,
             "observed_files":{n:load(verify/n) for n in ("contract.json","input.json","result.json","verdict.json") if (verify/n).exists()},
             "keys":{r:{"keyid":s.public_key.keyid,**s.public_key.to_dict()} for r,s in (("owner",owner),("provider",provider),("witness",obs))},
             "layouts":{p:l.to_dict() for p,l in layouts.items()},"links":{p.name:json.loads(p.read_text()) for p in sorted(links.glob("*.link"))},
             "http_paths":{"buyer":[line.split('"')[1] for line in (base/"buyer-http.log").read_text().splitlines() if '"' in line],"delivery":[line.split('"')[1] for line in (base/"delivery-http.log").read_text().splitlines() if '"' in line]},
             "results":results})
    return rows,traces
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--implementation",type=Path,required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--smoke",action="store_true");a=p.parse_args()
    st=time.monotonic_ns();rows,traces=run(a);a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"results.jsonl").write_text("".join(json.dumps(x,sort_keys=True)+"\n" for x in rows))
    runtime={"os":platform.system()+" "+platform.release(),"architecture":platform.machine(),"python":platform.python_version(),"cpu":next(x.split(":",1)[1].strip() for x in Path("/proc/cpuinfo").read_text().splitlines() if x.startswith("model name")),"memory":next(x.split(":",1)[1].strip() for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemTotal:")),"packages":{k:importlib.metadata.version(k) for k in ("in-toto","securesystemslib","cryptography")},"elapsed_ms":(time.monotonic_ns()-st)//1000000}
    (a.output/"contract-trace.json").write_text(json.dumps({"schema":"contract-in-toto-v1","cases":traces,"runtime":runtime},sort_keys=True,separators=(",",":"))+"\n")
    print([(r["case_id"],r["policy"],r["decision"]) for r in rows] if a.smoke else ("cases",len(traces),"paired decisions",len(rows),"elapsed_ms",runtime["elapsed_ms"]))
