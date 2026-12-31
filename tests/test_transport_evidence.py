import json, tempfile, shutil, unittest
from pathlib import Path
from tools import author as a
class TransportEvidenceTest(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
  self.folder=Path(self.tmp.name)/"EXP-033-v1"
  shutil.copytree(a.ROOT/"experiments/EXP-033-v1",self.folder)
  self.cfg=a.readj(self.folder/"config.json")
 def test_frozen_actual_wire(self):
  self.assertEqual(a.calculate_bundle(self.folder),a.readj(self.folder/"metrics.json"))
 def test_raw_wire_decision_mismatch(self):
  p=self.folder/"wire.jsonl";rows=[json.loads(x) for x in p.read_text().splitlines()];rows[0]["decision"]="defer";p.write_text("\n".join(json.dumps(x) for x in rows)+"\n")
  with self.assertRaisesRegex(a.Invalid,"normalized trace differs|wire-derived"):
   a.verify_transport(self.folder,self.cfg)
 def test_bytes_timing_mismatch(self):
  p=self.folder/"timing.json";d=json.loads(p.read_text());d["merchant-signed"]["http_requests"]+=1;p.write_text(json.dumps(d))
  with self.assertRaisesRegex(a.Invalid,"transport timing summary"):
   a.verify_transport(self.folder,self.cfg)
 def test_client_agreement_mismatch(self):
  p=self.folder/"client-agreement.json";d=json.loads(p.read_text());d["matched"]-=1;p.write_text(json.dumps(d))
  with self.assertRaisesRegex(a.Invalid,"client agreement differs"):
   a.verify_transport(self.folder,self.cfg)

 def test_missing_transport_evidence(self):
  (self.folder/"wire.jsonl").unlink();(self.folder/"client-agreement.json").unlink()
  with self.assertRaisesRegex(a.Invalid,"required transport evidence absent"):
   a.verify_transport(self.folder,self.cfg)
