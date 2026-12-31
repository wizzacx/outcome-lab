import json,shutil,tempfile,unittest
from pathlib import Path
from tools.knowledge import ROOT,read
class KnowledgeTest(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.addCleanup(self.t.cleanup);self.root=Path(self.t.name)
  (self.root/"knowledge").mkdir();shutil.copy(ROOT/"knowledge/ledger.json",self.root/"knowledge/ledger.json")
  for p in (ROOT/"experiments").glob("*/record.json"):
   f=self.root/"experiments"/p.parent.name;f.mkdir(parents=True)
   shutil.copy(p,f/"record.json");shutil.copy(p.parent/"metrics.json",f/"metrics.json")
 def test_ledger(self):self.assertGreaterEqual(len(read(self.root)["sources"]),10)
 def test_claim_mismatch(self):
  p=self.root/"knowledge/ledger.json";d=json.loads(p.read_text());d["measurements"][0]["checks"][0]["equals"]["correct"]+=1;p.write_text(json.dumps(d))
  with self.assertRaisesRegex(ValueError,"Measured claim does not match"):read(self.root)
 def test_unmapped_experiment(self):
  p=self.root/"experiments/EXP-999-v1";p.mkdir();(p/"record.json").write_text("{}")
  with self.assertRaisesRegex(ValueError,"Each immutable"):read(self.root)
 def test_untraceable_hypothesis(self):
  p=self.root/"knowledge/ledger.json";d=json.loads(p.read_text());d["hypotheses"][0]["sources"].append("nonexistent");p.write_text(json.dumps(d))
  with self.assertRaisesRegex(ValueError,"Hypotheses require"):read(self.root)
