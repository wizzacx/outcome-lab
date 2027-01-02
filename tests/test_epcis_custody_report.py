"""Check bounded published counts against recorded decisions; no conformance claim."""
import importlib.util,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'research-design/epcis-custody'
sp=importlib.util.spec_from_file_location('epcis_update',ROOT/'tools/epcis_custody_update.py')
m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
class EPCISCustodyReport(unittest.TestCase):
 def test_revised_matrix_counts(self):
  plan=json.loads((D/'PLAN.json').read_text())
  for name in ('results','results-repeat'):
   rows=json.loads((D/name/'rows.json').read_text());metrics=json.loads((D/name/'metrics.json').read_text())
   self.assertEqual(len(rows),42)
   self.assertEqual({(r['case'],r['arm'])for r in rows},{(c,a)for c in plan['cases'] for a in plan['arms']})
   for arm in plan['arms']:
    r=[x for x in rows if x['arm']==arm];metrics_arm=metrics['arms'][arm]
    self.assertEqual(sum(x['decision']==plan['cases'][x['case']] for x in r),metrics_arm['correct'])
    self.assertEqual(sum(x['decision']=='confirmed' and plan['cases'][x['case']]!='confirmed' for x in r),metrics_arm['false_confirmations'])
    self.assertEqual(metrics_arm['decisions'],len(r))
    self.assertEqual({s:sum(x['decision']==s for x in r) for s in set(plan['cases'].values())},metrics_arm['counts'])
   replay=json.loads((D/name/'public-replay.json').read_text())
   self.assertEqual(replay['decisions_replayed'],42)
   self.assertEqual(replay['rows'],[{k:r[k] for k in ('case','arm','decision')} for r in rows])
 def test_corpus_disposition_summary(self):
  rows=json.loads((D/'diagnostics/corpus.json').read_text());c=json.loads((D/'diagnostics/corpus-summary.json').read_text())
  self.assertEqual(c['documents'],len(rows))
  self.assertEqual(c['schema_valid'],sum(r['schema_valid'] is True for r in rows))
  self.assertEqual(c['both_conform'],sum(r.get('jena_conforms') is True and r.get('pyshacl_conforms') is True for r in rows))
  self.assertEqual(c['both_nonconform'],sum(r.get('jena_conforms') is False and r.get('pyshacl_conforms') is False for r in rows))
  self.assertEqual(c['different_dispositions'],sum(r.get('jena_conforms')!=r.get('pyshacl_conforms') for r in rows))
  self.assertEqual(c['official_example'],rows[-1]);self.assertFalse(c['official_example']['jena_conforms'])
 def test_rendered_page(self):self.assertEqual((ROOT/'site/update-epcis-custody-2027-01-02.html').read_text(),m.render())
if __name__=='__main__':unittest.main()
