import json,shutil,tempfile,unittest,re
from pathlib import Path
from tools import author
ROOT=Path(__file__).resolve().parents[1]
F=ROOT/"experiments/EXP-036-v1"
class PortalTest(unittest.TestCase):
 def test_frozen_release(self):
  d=author.validate(F);m=d[3];self.assertEqual(m["portal"]["total_observed_effects"],21);self.assertEqual(len(m["portal"]["browser"]),3)
 def tamper(self,change):
  with tempfile.TemporaryDirectory() as t:
   d=Path(t)
   for name in ("portal-trace.json","fixtures.json","config.json","results.jsonl"):shutil.copy(F/name,d/name)
   p=d/"portal-trace.json";r=json.loads(p.read_text());change(r);p.write_text(json.dumps(r))
   with self.assertRaises(author.Invalid):author.calculate_bundle(d)
 def test_wrong_card(self):
  self.tamper(lambda r:r["cases"][0]["wire"][1]["response"]["supportedInterfaces"][0].update(protocolVersion="0.3"))
 def test_changed_extracted_task(self):
  self.tamper(lambda r:r["cases"][0]["task"]["status"].update(state="TASK_STATE_FAILED"))
 def test_extra_effect(self):
  self.tamper(lambda r:r["observations"].append(r["observations"][0]))
 def test_browser_missing_authorization(self):
  self.tamper(lambda r:r["browsers"][0]["requests"].pop())
 def test_peer_observation_signature(self):
  self.tamper(lambda r:r["observations"][0].update(signature="00"*64))
 def test_visual_is_recorded(self):
  rendered=author.agency_replay(F,author.validate(F))
  data=json.loads(re.search(r'<script type="application/json" id="agency-replay-data">(.*?)</script>',rendered).group(1))
  self.assertEqual(len(data["cases"]),18);self.assertEqual({c["domain"] for c in data["cases"]},{"python-sdk","typescript-sdk"})
  self.assertIn("18/18",rendered);self.assertIn("6/18",rendered);self.assertIn("not a live merchant",rendered)
