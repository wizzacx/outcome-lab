"""Re-execute actual SDK transport with frozen recorded local role outputs, not fresh inference."""
import json,subprocess,sys,tempfile,time,shutil
from pathlib import Path
from author import calculate_bundle
ROOT=Path(__file__).resolve().parents[1]
release=ROOT/"experiments/EXP-037-v1"
raw=json.loads((release/"model-sdk-trace.json").read_text())
with tempfile.TemporaryDirectory() as t:
 base=Path(t);provider=base/"provider.json";provider.write_text(json.dumps(raw["provider"]))
 out=base/"output"
 proc=subprocess.Popen([sys.executable,str(ROOT/"research-design/EXP-037-v1/run.py"),"--implementation",str(ROOT/"infrastructure"),"--provider",str(provider),"--output",str(out)])
 try:
  for _ in range(400):
   if proc.poll() is not None:raise RuntimeError("SDK replay exited early")
   if (out/"buyer-jobs.json").exists() and (out/"quote-checkpoint.json").exists():break
   time.sleep(.1)
  else:raise RuntimeError("SDK replay did not return quotes")
  actual=json.loads((out/"buyer-jobs.json").read_text())
  expected=[{"transaction":c["transaction"],"seed":c["seed"],"budget":c["budget"],"offer":c["offer"]} for c in raw["cases"] if c["condition"]=="model-backed" and c["offer"] is not None]
  if actual!=expected:raise RuntimeError("fresh SDK quote differs from recorded model input")
  tmp=out/"buyer-trace.tmp";tmp.write_text(json.dumps(raw["buyer"]));tmp.rename(out/"buyer-trace.json")
  if proc.wait(timeout=40)!=0:raise RuntimeError("SDK replay failed")
  for name in ("fixtures.json","config.json"):shutil.copy(release/name,out/name)
  if calculate_bundle(out)!=json.loads((release/"metrics.json").read_text()):raise RuntimeError("stable evidence differs")
  print("Actual SDK rerun with recorded model decisions matched the release; no fresh model inference.")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
