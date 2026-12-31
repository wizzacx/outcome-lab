import json
import shutil
import tempfile
import unittest
from pathlib import Path
from tools import author

ROOT=Path(__file__).resolve().parents[1]
class TestAgencyEvidence(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.p=Path(self.temp.name)/"EXP-034-v1"
        shutil.copytree(ROOT/"experiments"/"EXP-034-v1",self.p)
    def mutate(self,fn):
        p=self.p/"agency-trace.json";o=json.loads(p.read_text());fn(o);p.write_text(json.dumps(o))
    def test_original(self):
        self.assertEqual(author.calculate_bundle(self.p)["agency"]["coverage"],"passed")
    def test_claim_tamper(self):
        self.mutate(lambda o:o["cases"][1].__setitem__("candidate","approve"))
        with self.assertRaises(author.Invalid):author.calculate_bundle(self.p)
    def test_missing_model_decision(self):
        self.mutate(lambda o:o["cases"][0]["calls"].pop())
        with self.assertRaises(author.Invalid):author.calculate_bundle(self.p)
    def test_artifact_tamper(self):
        self.mutate(lambda o:o["cases"][1]["wire"][2]["response"]["result"]["artifacts"][0]["parts"][0]["data"]["output"].append("mango"))
        with self.assertRaises(author.Invalid):author.calculate_bundle(self.p)
    def test_unapproved_execution(self):
        self.mutate(lambda o:o["cases"][2].__setitem__("executed_services",1))
        with self.assertRaises(author.Invalid):author.calculate_bundle(self.p)
    def test_missing_trace(self):
        (self.p/"agency-trace.json").unlink()
        with self.assertRaises(author.Invalid):author.calculate_bundle(self.p)
