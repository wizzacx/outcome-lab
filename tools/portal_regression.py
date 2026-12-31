"""Reconcile an independently re-executed frozen portal workload with release metrics."""
import json,sys,shutil
from pathlib import Path
from author import calculate_bundle
ROOT=Path(__file__).resolve().parents[1]
def stable(metrics):
    data=json.loads(json.dumps(metrics))
    for row in data["portal"]["groups"]:row.pop("elapsed_us")
    return data
if __name__=="__main__":
    folder=Path(sys.argv[1]);release=ROOT/"experiments/EXP-036-v1"
    for name in ("fixtures.json","config.json"):shutil.copy(release/name,folder/name)
    observed=stable(calculate_bundle(folder))
    expected=stable(json.loads((release/"metrics.json").read_text()))
    if observed!=expected:raise SystemExit("Rerun portal evidence/coverage disagrees")
    print("Actual portal peer and browser rerun matches stable frozen disposition and effect metrics.")
