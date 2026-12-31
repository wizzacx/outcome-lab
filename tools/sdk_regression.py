"""Validate a newly executed SDK trace against frozen stable decisions and effects."""
import argparse, json, shutil
from pathlib import Path
from author import calculate_bundle
ROOT=Path(__file__).resolve().parents[1]
def stable(m):
    return {"groups":m["groups"],"status":m["status"],"effects":m["sdk"]["total_observed_effects"],
            "coverage":[{k:v for k,v in g.items() if k!="elapsed_us"} for g in m["sdk"]["groups"]]}
def main():
    p=argparse.ArgumentParser();p.add_argument("output",type=Path);args=p.parse_args()
    source=ROOT/"experiments/EXP-035-v1";dest=args.output
    for f in ("config.json","fixtures.json"):shutil.copyfile(source/f,dest/f)
    f=json.loads((dest/"fixtures.json").read_text());cfg=json.loads((dest/"config.json").read_text());raw=json.loads((dest/"sdk-trace.json").read_text())
    truth={c["id"]:c["truth"] for c in f["cases"]}
    rows=[{"condition":c["domain"],"policy":cfg[pol],"repeat":c["repeat"],"case_id":c["case"],"truth":truth[c["case"]],"decision":c[pol]} for c in raw["cases"] for pol in ("baseline","candidate")]
    (dest/"results.jsonl").write_text("".join(json.dumps(r,sort_keys=True)+"\n" for r in rows))
    m=calculate_bundle(dest)
    original=json.loads((source/"metrics.json").read_text())
    if stable(m)!=stable(original):raise SystemExit("SDK regression decisions or actual effects differ")
    print("SDK integration rerun matched frozen decision and durable effect counts; signatures, IDs and timing differ by design.")
if __name__=="__main__":main()
