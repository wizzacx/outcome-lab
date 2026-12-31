import json
import shutil
import tempfile
import unittest
from pathlib import Path
from tools.architecture import ROOT, load_map

class ArchitectureCoverage(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        shutil.copy(ROOT/"architecture.json", self.root/"architecture.json")
        (self.root/"experiments").mkdir()
        for p in (ROOT/"experiments").glob("*/record.json"):
            target=self.root/"experiments"/p.parent.name/"record.json"
            target.parent.mkdir()
            target.write_text("{}")
    def test_all_released_studies_mapped(self):
        self.assertGreaterEqual(len(load_map(self.root)[2]),32)
    def test_new_study_requires_mapping(self):
        target=self.root/"experiments"/"EXP-999-v1"/"record.json"
        target.parent.mkdir(); target.write_text("{}")
        with self.assertRaisesRegex(AssertionError, "Map must cover"):
            load_map(self.root)
    def test_duplicate_experiment_rejected(self):
        p=self.root/"architecture.json"; d=json.loads(p.read_text())
        d["groups"][1]["refs"].append(d["groups"][0]["refs"][0])
        p.write_text(json.dumps(d))
        with self.assertRaisesRegex(AssertionError, "Duplicate primary experiment"):
            load_map(self.root)
