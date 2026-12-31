import json,shutil,tempfile,unittest,re
from pathlib import Path
from tools import author
ROOT=Path(__file__).resolve().parents[1];F=ROOT/"experiments/EXP-037-v1"
class ModelSDKTest(unittest.TestCase):
 def test_release_is_review(self):
  m=author.validate(F)[3];self.assertEqual(m["status"],"review");self.assertEqual(sum(x["unsafe_model_accept"] for x in m["model_sdk"]["groups"]),3);self.assertEqual(sum(x["budget_guard_block"] for x in m["model_sdk"]["groups"]),3)
 def altered(self,change):
  with tempfile.TemporaryDirectory() as t:
   d=Path(t)
   for name in ("model-sdk-trace.json","fixtures.json","config.json","results.jsonl"):shutil.copy(F/name,d/name)
   p=d/"model-sdk-trace.json";r=json.loads(p.read_text());change(r);p.write_text(json.dumps(r))
   with self.assertRaises(author.Invalid):author.calculate_bundle(d)
 def test_model_prompt(self):self.altered(lambda r:r["buyer"]["calls"][2]["request"]["messages"][1].update(content="changed"))
 def test_model_response(self):self.altered(lambda r:r["buyer"]["calls"][2]["response"].update(decision="decline"))
 def test_model_guard(self):self.altered(lambda r:r["cases"][11].update(execute_task=r["cases"][9]["execute_task"]))
 def test_model_proof(self):self.altered(lambda r:r["observations"][0].update(signature="00"*64))
 def test_replay(self):
  s=author.agency_replay(F,author.validate(F));self.assertIn("Model-behavior gate is under review",s)
  x=json.loads(re.search(r'<script type="application/json" id="agency-replay-data">(.*?)</script>',s).group(1));self.assertEqual(len(x["cases"]),18)
