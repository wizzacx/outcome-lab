"""Synthetic validator regression fixtures only; never published as experiments."""
import tempfile,unittest,json,hashlib,shutil,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
import author as a

class GateTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name)
        self.folder=self.root/"experiments"/"EXP-031-v1";self.folder.mkdir(parents=True)
        self.r={"id":"EXP-031","revision":1,"title":"Synthetic test only","question":"Can a checker defer on missing evidence?","hypothesis":"The candidate defers rather than inventing facts.","method":"Compare observed decisions against frozen truth labels.","related_work":"The cited reference is contextual.","limitations":"These are deliberately small constructed cases.","next_hypothesis":"Compare different input families.","assumptions":"Ground truth is provided by the fixture.","date":"2026-12-30","source_commit":"a"*40,"design_commit":"b"*40,"run_command":"python run.py","source_file":"source.txt","input_file":"inputs.json","source_license":"test fixture only","public_clearance":"sanitized-authorized","references":[{"title":"W3C PROV","url":"https://www.w3.org/TR/prov-dm/"}]}
        self.c={"baseline":"old","candidate":"new","conditions":["clean"],"deterministic":True,"repeats":2,"seeds":[1,1],"inputs":"Unit fixture","generator":"fixed rows","model_settings":"not applicable, deterministic rules","uncertainty_method":"Constructed finite grid; no population estimate.","gate":{"condition":"clean","policy":"new","min_correct":2,"max_false_approvals":0,"max_false_rejections":0,"max_deferrals":1}}
        self.h={"os":"fixture OS","cpu":"fixture CPU","architecture":"fixture arch","memory":"fixture memory","runtime":"fixture runtime","model":"not applicable","compute_cost":"zero test cost","elapsed_ms":1,"log_provenance":"synthetic unit-test metadata, not a real experiment"}
        self.rows=[]
        for rep in (1,2):
            for policy in ("old","new"):
                for k,truth,old,new in [("yes","met","approve","approve"),("no","not_met","approve","reject"),("unknown","unknown","approve","defer")]:
                    self.rows.append({"case_id":k,"condition":"clean","policy":policy,"repeat":rep,"truth":truth,"decision":old if policy=="old" else new})
        self.save()
    def wr(self,n,obj):(self.folder/n).write_text(a.jtext(obj))
    def rehash(self):
        self.wr("manifest.json",{p.name:a.sha(p) for p in self.folder.iterdir() if p.name!="manifest.json"})
    def save(self):
        self.wr("record.json",self.r);self.wr("config.json",self.c);self.wr("hardware.json",self.h)
        (self.folder/"source.txt").write_text("test fixture source")
        self.wr("inputs.json",{"fixture":"synthetic"})
        raw="\n".join(json.dumps(r) for r in self.rows)+"\n";(self.folder/"results.jsonl").write_text(raw)
        self.wr("metrics.json",a.calculate(self.c,raw));self.rehash()
    def val(self):return a.validate(self.folder,self.root)
    def test_valid_pass(self):
        r,c,h,m,manifest,lock=self.val();self.assertEqual(m["status"],"passed-under-model")
        self.assertEqual(len(m["groups"]),4);self.assertEqual(m["groups"][2]["correct"],3)
        report=a.markdown(self.folder,(r,c,h,m,manifest,lock));self.assertIn("3–3 correct decisions",report);self.assertIn("No independent replication",report)
    def test_negative_results_retained(self):
        self.c["gate"]["max_deferrals"]=0;self.save()
        self.assertEqual(self.val()[3]["status"],"review")
    def test_metrics_mismatch_rehashed(self):
        m=a.readj(self.folder/"metrics.json");m["groups"][0]["correct"]=999;self.wr("metrics.json",m);self.rehash()
        with self.assertRaisesRegex(a.Invalid,"metrics disagree"):self.val()
    def test_mutation_without_hash(self):
        (self.folder/"source.txt").write_text("changed")
        with self.assertRaisesRegex(a.Invalid,"hash mismatch"):self.val()
    def test_missing_environment(self):
        (self.folder/"hardware.json").unlink()
        with self.assertRaisesRegex(a.Invalid,"manifest"):self.val()
    def test_missing_reference(self):
        self.r["references"]=[];self.save()
        with self.assertRaisesRegex(a.Invalid,"references required"):self.val()
    def test_numerical_narrative_rejected(self):
        self.r["limitations"]="99% accuracy measured";self.save()
        with self.assertRaisesRegex(a.Invalid,"numeric detail"):self.val()
    def test_hype_rejected(self):
        self.r["title"]="Revolutionary technology";self.save()
        with self.assertRaisesRegex(a.Invalid,"promotional"):self.val()
    def test_fake_status_field_rejected(self):
        self.r["status"]="passed";self.save()
        with self.assertRaisesRegex(a.Invalid,"exactly"):self.val()
    def test_no_release_clearance(self):
        self.r["public_clearance"]="private";self.save()
        with self.assertRaisesRegex(a.Invalid,"clearance"):self.val()
    def test_duplicate_observation(self):
        raw=(self.folder/"results.jsonl").read_text()+json.dumps(self.rows[0])+"\n"
        (self.folder/"results.jsonl").write_text(raw);self.rehash()
        with self.assertRaisesRegex(a.Invalid,"duplicate case"):self.val()
    def test_missing_baseline(self):
        raw="\n".join(json.dumps(r) for r in self.rows if r["policy"]=="new")
        (self.folder/"results.jsonl").write_text(raw);self.rehash()
        with self.assertRaisesRegex(a.Invalid,"missing baseline"):self.val()
    def test_changed_truth(self):
        raw=[dict(x) for x in self.rows];raw[-1]["truth"]="met"
        (self.folder/"results.jsonl").write_text("\n".join(map(json.dumps,raw)));self.rehash()
        with self.assertRaisesRegex(a.Invalid,"truth mismatch"):self.val()
    def test_disagreeing_deterministic_repeats(self):
        raw=[dict(x) for x in self.rows];raw[-1]["decision"]="approve"
        (self.folder/"results.jsonl").write_text("\n".join(map(json.dumps,raw)));self.rehash()
        with self.assertRaisesRegex(a.Invalid,"repeated observations disagree"):self.val()
    def test_private_path_rejected(self):
        (self.folder/"source.txt").write_text("/Users/example/private/file")
        self.rehash()
        with self.assertRaisesRegex(a.Invalid,"possible secret"):self.val()
    def test_release_immutable(self):
        lock=self.root/"case-studies"/self.folder.name/"artifact-lock.json";lock.parent.mkdir(parents=True);lock.write_text('{"manifest_sha256":"different"}')
        with self.assertRaisesRegex(a.Invalid,"published version changed"):self.val()
    def test_manifest_unlisted_file(self):
        (self.folder/"surprise.txt").write_text("not in manifest")
        with self.assertRaisesRegex(a.Invalid,"manifest must list every file"):self.val()
    def test_stochastic_distinct_seeds(self):
        cfg=dict(self.c,deterministic=False,repeats=3,seeds=[1,1,2])
        with self.assertRaisesRegex(a.Invalid,"distinct seeds"):a.calculate(cfg,"")
    def test_latest_update_must_be_in_public_stage_allowlist(self):
        (self.root/"site").mkdir()
        snapshot=self.root/"site"/"research-snapshot.json"
        snapshot.write_text(a.jtext({"update":"update-aep-2027-01-01.html"}))
        self.assertIn("update-aep-2027-01-01.html",a.public_site_files(self.root))
        snapshot.write_text(a.jtext({"update":"update-omitted-fixture.html"}))
        with self.assertRaisesRegex(a.Invalid,"not in the public staging allowlist"):
            a.stage(self.root,self.root/"staged",[])
        self.assertFalse((self.root/"staged").exists())
    def test_legacy_freeze(self):
        self.assertEqual(a.verify_legacy(a.ROOT),30)
    def test_publication_in_disposable_fixture(self):
        # Copy just the public assets and historic reports, not working private artifacts.
        for name in ("LICENSE","NOTICE","COPYRIGHT.md","site/index.html","catalog.json","README.md","PAPER_SPEC.md","TECHNICAL_AUTHOR.md","site/lab.js","demo-test.cjs"):
            (self.root/name).parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(a.ROOT/name,self.root/name)
        for k in range(1,31):
            name=f"EXP-{k:03d}"
            shutil.copytree(a.ROOT/"case-studies"/name,self.root/"case-studies"/name)
        shutil.copy2(a.ROOT/"legacy-archive.json",self.root/"legacy-archive.json")
        # Minimal disposable portal fixture: the publication gate requires
        # explicit triage instead of appending every study to a homepage.
        scope={"dimensions":[{"id":"authority","status":"bounded-local"}]}
        (self.root/"study-scope.json").write_text(a.jtext(scope));(self.root/"STUDY_SCOPE.md").write_text("Synthetic study scope fixture")
        (self.root/"architecture.json").write_text(a.jtext({"stages":[{} for _ in range(6)]}))
        status={"schema":"outcome-commons-status-v1","updated":"2026-12-30","verdict":{"label":"Synthetic fixture only","detail":"Not a research result."},"latest_update":"fixture-update.html","stages":[{"title":str(i),"status":"bounded-local" if i<5 else "open","detail":"fixture"} for i in range(6)],"active":{"EXP-031":{"summary":"Fixture only","limits":"Synthetic."}},"archive_groups":[{"ids":[f"EXP-{i:03d}" for i in range(1,31)],"reason":"Fixture archive","successor":"EXP-031"}],"claims":[{"id":"novelty","title":"Novelty","status":"not-demonstrated","summary":"Fixture only","evidence":["EXP-031"],"next":"test"},{"id":"authority","title":"Authority","status":"bounded-local","summary":"Fixture only","evidence":["EXP-031"],"next":"test"}],"priorities":[{"rank":1,"title":"Fixture","reason":"Test","acceptance":"Test","href":"fixture-update.html"}]}
        (self.root/"research-status.json").write_text(a.jtext(status));(self.root/"site/fixture-update.html").write_text("fixture")
        before_home=a.sha(self.root/"site/index.html")
        bundles=a.all_bundles(self.root);a.publish(self.root,bundles)
        snap=a.readj(self.root/"site/research-snapshot.json")
        self.assertEqual(snap["counts"],{"active":1,"archived":30,"open":1,"total":31})
        self.assertEqual(snap["active"][0]["href"],"EXP-031-v1.html")
        self.assertEqual(a.sha(self.root/"site/index.html"),before_home)
        self.assertTrue((self.root/"case-studies"/"EXP-031-v1"/"index.md").is_file())
        import zipfile
        with zipfile.ZipFile(self.root/"research-archive.zip") as z:
            self.assertEqual(z.read("LICENSE"),(self.root/"LICENSE").read_bytes())
            self.assertEqual(z.read("NOTICE"),(self.root/"NOTICE").read_bytes())
            self.assertEqual(z.read("COPYRIGHT.md"),(self.root/"COPYRIGHT.md").read_bytes())
        before=a.sha(self.root/"research-archive.zip");a.publish(self.root,a.all_bundles(self.root));self.assertEqual(before,a.sha(self.root/"research-archive.zip"))
        self.assertEqual(len(a.readj(self.root/"catalog.json")),31)
if __name__=="__main__":unittest.main()
