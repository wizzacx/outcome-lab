"""Record actual role command with upstream in-toto DSSE, in isolated cwd."""
import sys,json,os,urllib.request
from pathlib import Path
from cryptography.hazmat.primitives.serialization import load_pem_private_key
from securesystemslib.signer import CryptoSigner
from in_toto.runlib import in_toto_run
role,mode,role_script,keyfile,linkdir,customer,delivery=sys.argv[1:]
if role=="observe":
    for n in ("contract.json","input.json","result.json"):
        u=(delivery if n=="result.json" else customer)+"/"+n
        with urllib.request.urlopen(u,timeout=5) as resp:
            if resp.status!=200:raise RuntimeError("external artifact unavailable")
            Path(n).write_bytes(resp.read())
key=CryptoSigner(load_pem_private_key(Path(keyfile).read_bytes(),password=None))
materials=["contract.json","input.json"]+(["result.json"] if role=="observe" else [])
products=["verdict.json"] if role=="observe" else ["result.json"]
in_toto_run(role,materials,products,["python3","-B",str(role_script),"witness" if role=="observe" else "provider",mode],
    signer=key,metadata_directory=linkdir,use_dsse=True,record_streams=True,timeout=10)
