import json
import tempfile
from pathlib import Path
import unittest
from tools import references

ROOT=Path(__file__).resolve().parents[1]

class ReferenceIndexTests(unittest.TestCase):
    def test_canonical_keep_versions_and_locations(self):
        self.assertEqual(references.canonical("https://WWW.EXAMPLE.NET/a/"),"https://www.example.net/a")
        self.assertNotEqual(references.canonical("https://github.com/example/repo/blob/deadbeef/readme"),references.canonical("https://github.com/example/repo/blob/f00d/readme"))
        self.assertNotEqual(references.canonical("https://www.rfc-editor.org/rfc/rfc9421.html#section-1"),references.canonical("https://www.rfc-editor.org/rfc/rfc9421.html#section-2"))

    def test_every_recorded_experiment_and_exact_ledger_source(self):
        index=references.collect(ROOT)
        keys={r["key"]:r for r in index["references"]}
        for path in (ROOT/"experiments").glob("EXP-*/record.json"):
            data=json.loads(path.read_text())
            for i,source in enumerate(data["references"]):
                ref=keys[references.canonical(source["url"])]
                self.assertIn(path.parent.name,ref["experiments"])
                self.assertTrue(any(o["role"]=="versioned experiment citation" and o["path"]==str(path.relative_to(ROOT)) and o["location"]==f"/references/{i}" for o in ref["occurrences"]))
        ledger=json.loads((ROOT/"knowledge/ledger.json").read_text())
        for source in ledger["sources"]:
            ref=keys[references.canonical(source["url"])]
            self.assertTrue(any(r["id"]==source["id"] and r["depth"]==source["depth"] and r["boundary"]==source["boundary"] for r in ref["ledger_records"]))

    def test_legacy_citation_provenance_and_missing_urls(self):
        index=references.collect(ROOT)
        self.assertEqual(index["counts"]["historical_reports"],30)
        self.assertEqual(index["counts"]["historical_unlinked_reference_occurrences"],60)
        studies={r["experiment"]:r for r in index["studies"]}
        paper=next(r for r in index["references"] if r["key"]=="https://arxiv.org/abs/1503.00310")
        self.assertIn("Laure Berti-Equille",paper["metadata"]["authors"])
        self.assertEqual(len([e for e in paper["occurrences"] if e["role"]=="retrospective citation"]),30)
        self.assertIn("not established",studies["EXP-001"]["status"])

    def test_nonpublic_artifact_detail_omitted(self):
        index=references.collect(ROOT)
        for record in index["historical_source_records"]:
            for item in record["artifact_inventory"]:
                self.assertEqual(set(item),{"line","availability"})
            for item in record["missing_public_url"]:
                self.assertEqual(item["recorded"],"Historical source detail omitted from public index.")
        self.assertFalse(any("context" in o for r in index["references"] for o in r["occurrences"]))
        self.assertTrue(references.excluded("https://merchant.private.example:8443"))

    def test_generated_outputs_not_recursively_scanned(self):
        one,counts=references.render(ROOT)
        two,again=references.render(ROOT)
        self.assertEqual(counts,again)
        self.assertEqual(one,two)
        ref_index=json.loads(one["knowledge/references.json"])
        self.assertFalse(any(o["path"] in references.OUTPUTS or o["path"].startswith("site/") for r in ref_index["references"] for o in r["occurrences"]))
        self.assertIn("Laure Berti-Equille",one["knowledge/REFERENCES.md"])
        self.assertIn("Bibliographic check",one["site/references.html"])
        self.assertTrue(all(r["id"].startswith("REF-") for r in ref_index["references"]))

    def test_new_experiment_and_metadata_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/"knowledge").mkdir();(root/"experiments/EXP-999-v1").mkdir(parents=True)
            (root/"knowledge/ledger.json").write_text('{"sources":[]}')
            (root/"knowledge/reference-metadata.json").write_text('{"schema":"outcome-reference-metadata-v1","verified":[]}')
            (root/"experiments/EXP-999-v1/record.json").write_text('{"references":[{"title":"Paper","url":"https://official.test/paper"}]}')
            data=references.collect(root)
            self.assertEqual(data["studies"][0]["experiment"],"EXP-999-v1")
            (root/"experiments/EXP-999-v1/record.json").write_text('{"references":[{"title":"Paper"}]}')
            with self.assertRaises(ValueError):references.collect(root)

if __name__=="__main__":unittest.main()
