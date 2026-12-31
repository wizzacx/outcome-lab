"""One-shot resource-owner process; crash injected after actual commit."""
import argparse,json,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/"infrastructure"))
from governed_profile import execute,cancel,observe
from cryptography.hazmat.primitives.serialization import load_pem_private_key
p=argparse.ArgumentParser();p.add_argument("--pgport",type=int,required=True);p.add_argument("--authority",required=True);p.add_argument("--merchant",required=True);p.add_argument("--keyfile",required=True);p.add_argument("--operation",choices=("execute","cancel","observe"),required=True);p.add_argument("--crash-after-commit",action="store_true");a=p.parse_args();r=json.load(sys.stdin)
if a.operation=="execute":
    o=execute(a.pgport,r["contract"],r["grant"],r["receipt"],a.authority,a.merchant)
    if a.crash_after_commit and o["state"]=="reserved" and not o["replayed"]:os._exit(79)
elif a.operation=="cancel":o=cancel(a.pgport,r,a.authority)
else:o=observe(a.pgport,r["tx"],load_pem_private_key(Path(a.keyfile).read_bytes(),None))
print(json.dumps(o,separators=(",",":"),sort_keys=True))
