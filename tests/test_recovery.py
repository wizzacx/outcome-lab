"""Synthetic publisher checks; never release these as actual data."""
import json, tempfile, unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
import author as a
class RecoveryChecks(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name)
        self.cfg={"baseline":"local","candidate":"bound","conditions":["domain"],"deterministic":True,"repeats":1,"seeds":[0],"inputs":"test","generator":"test","model_settings":"none","uncertainty_method":"finite","gate":{"condition":"domain","policy":"bound","min_correct":1,"max_false_approvals":0,"max_false_rejections":0,"max_deferrals":0}}
        self.plan={"schema":"recovery-v1","conditions":["domain"],"max_extra_effects":0,"max_missing_effects":0,"max_unauthorized_effects":0,"max_missed_conflicts":0}
        self.fixtures={"domains":["domain"],"cases":[{"id":"case","truth":"met","expected_effects":1,"conflict_expected":True}]}
        self.d=[];self.e=[];self.t=[]
        for policy in ["local","bound"]:
            k={"case_id":"case","policy":policy,"condition":"domain","repeat":1}
            self.d.append(dict(k,truth="met",decision="approve"))
            self.e.append(dict(k,expected_effects=1,committed_effects=1,conflict_expected=True,conflict_observed=True))
            self.t.append(dict(k,state="completed",attempts=1,sink_rows=[{"tx":"domain-case","terms":"a"*64,"effect_id":"b"*64}],events=[{"operation":"commit","exit":0,"response":{"status":"conflict"}},{"operation":"verify","exit":0,"response":{"decision":"approve"}}]))
        self.save()
    def save(self):
        for name,obj in [("config.json",self.cfg),("recovery-plan.json",self.plan),("fixtures.json",self.fixtures)]:(self.root/name).write_text(a.jtext(obj))
        for name,data in [("results.jsonl",self.d),("recovery.jsonl",self.e),("traces.jsonl",self.t)]:(self.root/name).write_text("".join(json.dumps(x)+"\n" for x in data))
    def calc(self):return a.calculate_bundle(self.root)
    def test_consistent(self):self.assertEqual(self.calc()["status"],"passed-under-model")
    def test_extra_effect_is_negative_not_dropped(self):
        self.e[1]["committed_effects"]=2;self.t[1]["sink_rows"].append({"tx":"domain-case","terms":"a"*64,"effect_id":"c"*64});self.save()
        m=self.calc();self.assertEqual(m["groups"][1]["correct"],1);self.assertEqual(m["recovery"]["groups"][1]["extra_effects"],1);self.assertEqual(m["status"],"review")
    def test_false_count_rejected(self):
        self.e[1]["committed_effects"]=2;self.save()
        with self.assertRaisesRegex(a.Invalid,"sink trace"):self.calc()
    def test_frozen_labels_rejected(self):
        self.e[0]["expected_effects"]=0;self.save()
        with self.assertRaisesRegex(a.Invalid,"frozen fixture"):self.calc()
    def test_incomplete_extension_rejected(self):
        (self.root/"traces.jsonl").unlink()
        with self.assertRaisesRegex(a.Invalid,"incomplete"):self.calc()
    def test_trace_mismatch_rejected(self):
        self.t[0]["events"][-1]["response"]["decision"]="defer";self.save()
        with self.assertRaisesRegex(a.Invalid,"decision disagrees"):self.calc()
    def test_missed_conflict_retained(self):
        self.e[1]["conflict_observed"]=False;self.t[1]["events"][0]["response"]["status"]="accepted";self.save()
        m=self.calc();self.assertEqual(m["recovery"]["groups"][1]["missed_conflicts"],1);self.assertEqual(m["status"],"review")
if __name__=="__main__": unittest.main()
