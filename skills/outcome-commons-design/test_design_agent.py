"""Mutation tests for the read-only design diagnostics."""
from pathlib import Path
import importlib.util
import json
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("design_agent", Path(__file__).resolve().parents[2] / "tools/design_agent.py")
agent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(agent)

class StaticChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.write("catalog.json", json.dumps([{"id":"EXP-001","html":"EXP-001-v1.html","path":"case-studies/EXP-001-v1/"}]))
        self.public = {"updated":"2026-12-31", "verdict":{"label":"gap not established"},
            "active":[{"id":"EXP-001","href":"EXP-001-v1.html"}], "archive":[],
            "counts":{"active":1,"archived":0,"total":1,"open":1},
            "latest":{"id":"EXP-001","href":"EXP-001-v1.html"}, "update":"update.html",
            "priorities":[], "claims":[{"id":"novelty","status":"not-demonstrated",
            "evidence":[{"id":"EXP-001","href":"EXP-001-v1.html"}]}]}
        self.write("site/research-snapshot.json",json.dumps(self.public))
        self.write("study-scope.json",json.dumps({"dimensions":[]}))
        self.write("site/update.html","<p>Update</p>")
        self.write("site/archive.html", '<html lang="en"><meta name="viewport"><main><h1>Archive</h1></main></html>')
        self.write("site/index.html", '<html lang="en"><meta name="viewport"><main><h1>Research</h1><a href="EXP-001-v1.html#case">Case</a></main></html>')
        self.write("site/EXP-001-v1.html", '<p id="case">Case</p>')
        self.write("site/EXP-001.html", '<a href="EXP-001-v1.html">Case</a>')
        self.write("case-studies/EXP-001-v1/index.md", "Evidence")
    def write(self, relative, contents):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(contents)
    def codes(self):
        return {row["code"] for row in agent.check_static(self.root)}
    def test_clean(self):
        self.assertFalse(self.codes())
    def test_archive_regression(self):
        (self.root / "site/EXP-001.html").unlink()
        self.assertIn("archive-route-missing", self.codes())
    def test_broken_fragment(self):
        self.write("site/EXP-001-v1.html", "<p>Case</p>")
        self.assertIn("fragment-missing", self.codes())
    def test_dynamic_shell_valid(self):
        self.write("site/ui-assets/app.js","/* module */")
        self.write("site/index.html",'<html lang="en"><meta name="viewport"><div id="root"></div><script type="module" src="ui-assets/app.js"></script></html>')
        self.write("site/archive.html",'<html lang="en"><meta name="viewport"><div id="root"></div><script type="module" src="ui-assets/app.js"></script></html>')
        self.assertFalse(self.codes())
    def test_snapshot_href_mutation(self):
        self.public["active"][0]["href"] = "missing.html"
        self.write("site/research-snapshot.json",json.dumps(self.public))
        self.assertIn("snapshot-case-href", self.codes())
        self.assertIn("broken-local-link", self.codes())
    def test_closure_never_by_counts(self):
        self.assertFalse(agent.closure_gate(self.public,{"dimensions":[]})["eligible"])
        self.public["claims"][0]["status"] = "bounded-local"
        self.public["counts"]["open"] = 0
        self.assertFalse(agent.closure_gate(self.public,{"dimensions":[]})["eligible"])
    def test_broken_links_and_semantics(self):
        self.write("site/index.html", '<html><a href="missing.html">Oops</a><img src="photo.png"></html>')
        self.assertEqual(self.codes(), {"broken-local-link", "missing-img-alt", "landing-structure"})

if __name__ == "__main__":
    unittest.main()
