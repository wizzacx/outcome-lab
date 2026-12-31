"""Recompute stable metrics for the re-executed actual in-toto experiment."""
import json,shutil,sys
from pathlib import Path
from author import calculate_bundle
root=Path(__file__).resolve().parents[1];release=root/"experiments/EXP-039-v1";out=Path(sys.argv[1])
for n in ("config.json","fixtures.json"):shutil.copyfile(release/n,out/n)
if calculate_bundle(out)!=json.loads((release/"metrics.json").read_text()):raise RuntimeError("contract verifier stable metrics differ")
print("Fresh full in-toto verification matches frozen decisions and evidence counts.")
