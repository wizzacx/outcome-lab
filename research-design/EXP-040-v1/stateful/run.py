"""Hypothesis generates operation sequences against real SQLite and signed token checks."""
import argparse,collections,json,sys,tempfile,time,sqlite3
from pathlib import Path
from hypothesis import settings,strategies as st
from hypothesis.stateful import RuleBasedStateMachine,rule,invariant,run_state_machine_as_test
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
P=Path(__file__).resolve().parents[3]/'infrastructure';sys.path.insert(0,str(P))
import trust_kernel as target
counts=collections.Counter();traces=[]
ids=st.integers(0,2);actors=st.sampled_from(['A','B'])
class ActualKernel(RuleBasedStateMachine):
    def __init__(self):
        super().__init__()
        self.tmp=tempfile.TemporaryDirectory();p=Path(self.tmp.name);self.m=p/'m';self.r=p/'r'
        target.init(self.m,'merchant');target.init(self.r,'receiver')
        self.ak=Ed25519PrivateKey.generate();self.mk=Ed25519PrivateKey.generate()
        self.a=target.public(self.ak);self.merchant=target.public(self.mk)
        self.domain='digital-build';self.terms=target.terms(self.domain);self.chosen={};self.receipt={};self.effects=set();self.grants={};self.log=[]
        for i in range(3):
            for who in ['A','B']:
                self.grants[i,who]=target.delegation(self.ak,self.domain,'tx-'+str(i),who,2,int(time.time())+300)
    def record(self,k,i,who,expected,actual,**extra):
        counts[k]+=1;self.log.append({'op':k,'tx':i,'actor':who,'expected':expected,'actual':actual,**extra});assert expected==actual
    @rule(i=ids,who=actors)
    def commit(self,i,who):
        expected=self.chosen.get(i,who)==who
        try:r=target.commit(self.m,self.domain,'tx-'+str(i),self.terms,self.grants[i,who],who,self.a,self.mk);actual=True
        except (target.Denied,target.Conflict):actual=False;r=None
        self.record('commit',i,who,expected,actual)
        if actual:
            if i in self.receipt:assert self.receipt[i]==r
            self.chosen[i]=who;self.receipt[i]=r
    @rule(i=ids,who=actors,proof=st.sampled_from(['correct','none','other']))
    def perform(self,i,who,proof):
        receipt=self.receipt.get(i if proof=='correct' else (i+1)%3) if proof!='none' else None
        expected=proof=='correct' and self.chosen.get(i)==who
        try:r=target.perform(self.r,self.domain,'tx-'+str(i),self.terms,self.grants[i,who],receipt,target.effect_id('tx-'+str(i),target.digest(self.terms)),self.a,self.merchant);actual=True
        except (target.Denied,target.Conflict):actual=False;r=None
        self.record('perform',i,who,expected,actual,proof=proof)
        if actual:
            assert r['replayed']==(i in self.effects)
            self.effects.add(i)
    @rule(i=ids,who=actors)
    def budget(self,i,who):
        # Actual valid authority signature with inadequate grant. Cannot commit.
        g=target.delegation(self.ak,self.domain,'tx-'+str(i),who,1,int(time.time())+300)
        try:target.commit(self.m,self.domain,'tx-'+str(i),self.terms,g,who,self.a,self.mk);actual=True
        except (target.Denied,target.Conflict):actual=False
        self.record('over_budget',i,who,False,actual)
    @rule()
    def reopen(self):
        # Every method opens a fresh connection; reopen both durable stores.
        target.init(self.m,'merchant');target.init(self.r,'receiver')
        counts['reopen']+=1;self.log.append({'op':'reopen'})
    @invariant()
    def durable_state(self):
        with sqlite3.connect(self.m) as c:
            rows=c.execute('SELECT tx,grant_sha256,receipt FROM commits ORDER BY tx').fetchall()
        assert rows==[('tx-'+str(i),target.token_digest(self.grants[i,self.chosen[i]]),self.receipt[i]) for i in sorted(self.chosen)]
        with sqlite3.connect(self.r) as c:
            rows=c.execute('SELECT tx,client,grant_sha256,receipt_sha256 FROM effects ORDER BY tx').fetchall()
        assert rows==[('tx-'+str(i),self.chosen[i],target.token_digest(self.grants[i,self.chosen[i]]),target.token_digest(self.receipt[i])) for i in sorted(self.effects)]
        counts['invariant_checks']+=1
    def teardown(self):
        traces.append(self.log);self.tmp.cleanup()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    run_state_machine_as_test(ActualKernel,settings=settings(max_examples=100,stateful_step_count=30,derandomize=True,database=None,deadline=None))
    a.output.mkdir();(a.output/'stateful-results.json').write_text(json.dumps({'counts':dict(counts),'sequences':traces,'settings':{'max_examples':100,'stateful_step_count':30,'derandomize':True}},sort_keys=True,indent=2)+'\n')
    print(len(traces),'generated sequences',dict(counts))
if __name__=='__main__':main()
