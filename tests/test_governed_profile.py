"""Raw signed TUF and resource-state audit regressions."""
import json,copy,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"tools"))
from governed_profile_evidence import analyze
class GovernedProfileTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.t=json.loads((ROOT/"experiments/EXP-046-v1/governed-profile-trace.json").read_text())
    def test_actual_trace(self):
        m=analyze(self.t);self.assertEqual(m["distribution"]["held_per_arm"],12);self.assertEqual(m["lifecycle"]["cancelled_rows"],1);self.assertEqual(m["lifecycle"]["crash_after_commit_exit"],79)
    def test_upgrade_proof_cannot_be_edited(self):
        t=copy.deepcopy(self.t);t["distribution"][0]["versions"][2]["targets/reservation-policy.json"]+=" "
        with self.assertRaises(Exception):analyze(t)
    def test_cancelled_booking_cannot_be_reclassified(self):
        t=copy.deepcopy(self.t);v=next(s for s in t["lifecycle"]["steps"] if s["step"]=="cancel-valid");v["state"]["rows"][0][9]=True
        with self.assertRaises(AssertionError):analyze(t)
    def test_signed_semantic_rollback_not_installed(self):
        t=copy.deepcopy(self.t);v=next(s for s in t["lifecycle"]["steps"] if s["step"]=="semantic-rollback");v["state"]["policy"]["ready"]=True
        with self.assertRaises(AssertionError):analyze(t)
if __name__=="__main__":unittest.main()
