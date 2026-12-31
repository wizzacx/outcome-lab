import json,shutil,tempfile,unittest
from pathlib import Path
from tools import author
ROOT=Path(__file__).resolve().parents[1]
class TestSDKEvidence(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.p=Path(self.temp.name)/"EXP-035-v1";shutil.copytree(ROOT/"experiments"/"EXP-035-v1",self.p)
    def change(self,f):
        p=self.p/"sdk-trace.json";o=json.loads(p.read_text());f(o);p.write_text(json.dumps(o))
    def test_original(self):
        self.assertEqual(author.calculate_bundle(self.p)["sdk"]["total_observed_effects"],30)
    def test_tampered_observation(self):
        self.change(lambda x:x["observations"][0]["body"]["report"].__setitem__("valid",True))
        with self.assertRaises(author.Invalid):author.calculate_bundle(self.p)
    def test_tampered_grant(self):
        self.change(lambda x:x["cases"][0]["grant"]["body"].__setitem__("max_cost",99))
        with self.assertRaises(author.Invalid):author.calculate_bundle(self.p)
    def test_tampered_sdk_call(self):
        self.change(lambda x:x["mcp_wire"][2]["request"]["params"]["arguments"]["document"].__setitem__("extra",1))
        with self.assertRaises(author.Invalid):author.calculate_bundle(self.p)
    def test_wrong_returned_task(self):
        self.change(lambda x:x["cases"][0]["tasks"][0]["status"].__setitem__("state","TASK_STATE_FAILED"))
        with self.assertRaises(author.Invalid):author.calculate_bundle(self.p)
    def test_unmatched_observer(self):
        self.change(lambda x:x["observations"].pop())
        with self.assertRaises(author.Invalid):author.calculate_bundle(self.p)
    def test_missing_trace(self):
        (self.p/"sdk-trace.json").unlink()
        with self.assertRaises(author.Invalid):author.calculate_bundle(self.p)
