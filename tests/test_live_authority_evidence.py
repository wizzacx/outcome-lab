"""Replay sanitized actual live introspection; reject potency claims on digest only."""
import json,sys,unittest,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"tools"))
from authority_introspection_evidence import analyze,evaluate,loadjsonl
F=ROOT/"experiments/EXP-047-v1"
class AuthorityEvidence(unittest.TestCase):
    def test_actual_two_repeats(self):
        m=analyze(F);self.assertEqual(len(m["groups"]),2);self.assertFalse(m["static_token_replayable_from_saved_artifacts"]);self.assertEqual(m["business_effects_requested"],0)
        self.assertTrue(all(x["live_allows"]==1 and x["live_holds"]==1 for x in m["groups"]))
    def test_tampered_response_not_accepted(self):
        r=loadjsonl(F/"raw-http.jsonl");d=loadjsonl(F/"authority-decisions.jsonl")
        x=next(x for x in r if x["name"]=="inspect-valid");x["body_sanitized"]='{"active":false}'
        with self.assertRaises(AssertionError):evaluate(r,d,json.loads((F/"runtime.json").read_text()),json.loads((F/"upstream-metrics.json").read_text()),1)
    def test_revocation_digest_binding(self):
        r=loadjsonl(F/"raw-http.jsonl");d=loadjsonl(F/"authority-decisions.jsonl")
        x=next(x for x in r if x["name"]=="revoke-valid");x["token_sha256"]="0"*64
        with self.assertRaises(AssertionError):evaluate(r,d,json.loads((F/"runtime.json").read_text()),json.loads((F/"upstream-metrics.json").read_text()),1)
if __name__=="__main__":unittest.main()
