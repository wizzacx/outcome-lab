"""Ensure research triage cannot make an unsupported claim disappear."""
import json,unittest,tempfile,sys,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"tools"))
from research_portal import generate
class PortalTests(unittest.TestCase):
    def test_inventory_and_scope(self):
        s,_=generate();self.assertEqual(s["counts"]["active"]+s["counts"]["archived"],s["counts"]["total"])
        self.assertEqual(s["counts"]["open"],sum(x["status"]!="bounded-local" for x in s["claims"]))
        self.assertTrue(all((ROOT/"site"/c["href"]).is_file() for c in s["active"]+s["archive"]))
    def fixture(self,root):
        for name in ("research-status.json","study-scope.json","architecture.json","catalog.json"):
            shutil.copyfile(ROOT/name,root/name)
        (root/"experiments").mkdir();(root/"site").mkdir()
        for p in (ROOT/"experiments").iterdir():
            if (p/"record.json").is_file():
                d=root/"experiments"/p.name;d.mkdir();shutil.copyfile(p/"record.json",d/"record.json")
        r=json.loads((root/"research-status.json").read_text());(root/"site"/r["latest_update"]).write_text("fixture")
        return r
    def test_fails_if_archive_classification_deleted(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);r=self.fixture(root);r["archive_groups"][0]["ids"].pop()
            (root/"research-status.json").write_text(json.dumps(r))
            with self.assertRaises(AssertionError):generate(root)
    def test_fails_if_unsupported_claim_reclassified(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);r=self.fixture(root);c=next(x for x in r["claims"] if x["id"]=="administration");c["status"]="bounded-local"
            (root/"research-status.json").write_text(json.dumps(r))
            with self.assertRaises(AssertionError):generate(root)
    def test_fails_if_claim_evidence_is_missing(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);r=self.fixture(root);r["claims"][0]["evidence"]=[]
            (root/"research-status.json").write_text(json.dumps(r))
            with self.assertRaises(AssertionError):generate(root)
if __name__=="__main__":unittest.main()
