import json,sys,tempfile,unittest,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import author
class KernelAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.p=Path(self.temp.name)/'EXP-038-v1';self.p.mkdir()
        for n in ('config.json','fixtures.json','results.jsonl','kernel-trace.json'):
            shutil.copyfile(ROOT/'experiments'/'EXP-038-v1'/n,self.p/n)
    def trace(self):return json.loads((self.p/'kernel-trace.json').read_text())
    def write(self,r):(self.p/'kernel-trace.json').write_text(json.dumps(r))
    def test_original(self):self.assertEqual(author.calculate_bundle(self.p)['status'],'passed-under-model')
    def test_tamper_receiver_record(self):
        r=self.trace();g=next(g for g in r['groups'] if g['policy']=='closed-kernel');g['cases'][0]['receiver_rows'][0]['grant_sha256']='0'*64;self.write(r)
        with self.assertRaises(author.Invalid):author.calculate_bundle(self.p)
    def test_losing_grant_accepted_but_row_claims_rejection(self):
        r=self.trace();g=next(g for g in r['groups'] if g['policy']=='closed-kernel');c=next(c for c in g['cases'] if c['case'].startswith('race-'));c['wire'][3]['status']=200;self.write(r)
        with self.assertRaises(author.Invalid):author.calculate_bundle(self.p)
    def test_missing_trace(self):
        (self.p/'kernel-trace.json').unlink()
        with self.assertRaises(author.Invalid):author.calculate_bundle(self.p)
    def test_secret_not_masked(self):
        r=self.trace();r['private']='sk-'+'a'*32;self.write(r)
        with self.assertRaises(author.Invalid):author.check_public(self.p/'kernel-trace.json')
if __name__=='__main__':unittest.main()
