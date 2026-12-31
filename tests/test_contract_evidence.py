import json,shutil,tempfile,unittest
from pathlib import Path
from tools import author
F=Path(__file__).resolve().parents[1]/"experiments/EXP-039-v1"
class ContractEvidence(unittest.TestCase):
 def test_adoption(self):
  m=author.validate(F)[3];self.assertEqual(m["contract_verifier"]["adoption"],"adopt-existing-in-toto");self.assertEqual(m["contract_verifier"]["agreement"],48)
 def altered(self,change):
  with tempfile.TemporaryDirectory() as t:
   d=Path(t)
   for n in ("config.json","fixtures.json","results.jsonl","contract-trace.json"):shutil.copyfile(F/n,d/n)
   p=d/"contract-trace.json";r=json.loads(p.read_text());change(r);p.write_text(json.dumps(r))
   with self.assertRaises(author.Invalid):author.calculate_bundle(d)
 def test_wrong_signature(self):self.altered(lambda r:r["cases"][0]["layouts"]["manual-in-toto-policy"]["signatures"][0].update(sig="AA=="))
 def test_wrong_contract(self):self.altered(lambda r:r["cases"][0]["contract"].update(transaction="unrelated"))
 def test_missing_fetch(self):self.altered(lambda r:r["cases"][0]["http_paths"]["buyer"].pop())
 def test_fabricated_approval(self):self.altered(lambda r:r["cases"][2]["results"]["contract-compiled-in-toto"].update(decision="approve"))
