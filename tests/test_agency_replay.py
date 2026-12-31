import html
import json
import re
import unittest
from pathlib import Path
from tools import author
ROOT=Path(__file__).resolve().parents[1]
class TestAgencyReplay(unittest.TestCase):
    def test_embedding_is_bound_to_immutable_raw_evidence(self):
        f=ROOT/"experiments"/"EXP-034-v1"
        d=author.validate(f)
        rendered=author.agency_replay(f,d)
        payload=json.loads(re.search(r'<script type="application/json" id="agency-replay-data">(.*?)</script>',rendered).group(1))
        trace=json.loads((f/"agency-trace.json").read_text())
        self.assertEqual(len(payload["cases"]),len(trace["cases"]))
        for p,c in zip(payload["cases"],trace["cases"]):
            self.assertEqual(p["artifact"],c["artifact"])
            self.assertEqual(p["baseline"],c["baseline"])
            self.assertEqual(p["candidate"],c["candidate"])
            self.assertEqual(p["offer"],c["wire"][1]["response"]["result"]["parts"][0]["data"]["offer"])
        self.assertIn("6/9",rendered);self.assertIn("9/9",rendered)
        self.assertIn("animation speed is illustrative",rendered.lower())
        self.assertIn('data-fallback',rendered)
    def test_unrelated_case_has_no_replay(self):
        f=ROOT/"experiments"/"EXP-033-v1"
        self.assertEqual(author.agency_replay(f,author.validate(f)),"")
    def test_sdk_replay_is_grounded(self):
        f=ROOT/"experiments"/"EXP-035-v1"
        rendered=author.agency_replay(f,author.validate(f))
        payload=json.loads(re.search(r'<script type="application/json" id="agency-replay-data">(.*?)</script>',rendered).group(1))
        trace=json.loads((f/"sdk-trace.json").read_text())
        self.assertEqual(len(payload["cases"]),48)
        for p,c in zip(payload["cases"],trace["cases"]):
            self.assertEqual(p["artifact"],c["artifact"])
            self.assertEqual(p["baseline"],c["baseline"]);self.assertEqual(p["candidate"],c["candidate"])
            self.assertEqual(p["executed"],int(c["receiver_observation"] is not None))
        self.assertIn("36/48",rendered);self.assertIn("48/48",rendered)
        self.assertIn("data-domain",rendered)
