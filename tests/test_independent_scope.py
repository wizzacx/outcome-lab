"""Regression guards for the widened study, negative evidence and coverage."""
import copy,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"tools"))
from independent_mapping_evidence import analyze as mapping_audit
from exact_ingress_evidence import analyze as ingress_audit
from study_scope import render
class IndependentStudyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mapping=json.loads((ROOT/"experiments/EXP-044-v1/independent-mapping-trace.json").read_text())
        cls.ingress=json.loads((ROOT/"experiments/EXP-045-v1/exact-ingress-trace.json").read_text())
    def test_actual_mapping_trace(self):
        m=mapping_audit(self.mapping)
        self.assertEqual(m["operator_independence"],"not-established")
        self.assertEqual([g["ordinary_agreements"] for g in m["groups"]],[4,4,4])
        self.assertEqual([g["unauthorized_bookings"] for g in m["groups"]],[0,0,0])
    def test_unapproved_map_cannot_be_reclassified(self):
        t=copy.deepcopy(self.mapping);t["groups"][0]["registry"]["buyer-python-v1|seller-node-v1"]=["0"*64]
        with self.assertRaises(AssertionError):mapping_audit(t)
    def test_missing_observation_not_a_verified_booking(self):
        t=copy.deepcopy(self.mapping);r=t["groups"][0]["faults"][-1]["effect"];r["assessment"]["enforcement"]="approve"
        with self.assertRaises(AssertionError):mapping_audit(t)
    def test_exact_ingress_negative_result_survives(self):
        m=ingress_audit(self.ingress);g={(x["arm"],x["ingress"]):x for x in m["groups"]}
        self.assertEqual(g["jq","raw"]["false_agreements"],8)
        self.assertEqual(g["direct","raw"]["false_holds"],16)
        self.assertTrue(all(g[a,"corrected"]["correct"]==144 for a in ("direct","profile","jq")))
    def test_rounded_fraction_rejected_by_independent_audit(self):
        t=copy.deepcopy(self.ingress);r=next(x for x in t["rows"] if x["case"]=="precision-trap");r["normalized"][0]={"not":"expected"}
        with self.assertRaises(AssertionError):ingress_audit(t)
    def test_scope_registry(self):
        text,_=render();self.assertIn("independently administered businesses",text);self.assertIn(str(len([p for p in (ROOT/"experiments").iterdir() if (p/"record.json").exists()]))+" versioned evidence bundles",text)
if __name__=="__main__":unittest.main()
