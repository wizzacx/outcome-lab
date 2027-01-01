"""Compare stable non-race metrics and validate invariants; race winners are not prescribed."""
import json,sys,statistics
from pathlib import Path
from audit import audit
def compare(old,new):
    a,b=audit(old),audit(new)
    for m in (a,b):
        assert m['cases']==60 and m['duplicate_effects']==m['post_effective_revocation_effects']==0
    assert [g for g in a['groups'] if g['case']!='race']==[g for g in b['groups'] if g['case']!='race']
    print("All non-race counts equal; concurrent winner deliberately unconstrained. Both histories audited.")
def timing(p):
    rows=json.loads((p/'rows.json').read_text())
    d=[]
    for arm in ('accepted','confirmed'):
        for op in ('accept','confirmation','delivery','reconcile'):
            t=sorted((c['end_ns']-c['start_ns'])/1e6 for r in rows if r['arm']==arm for c in r['calls'] if c['name']==op)
            if t:d.append({'arm':arm,'operation':op,'n':len(t),'median_ms':round(statistics.median(t),3),'max_ms':round(max(t),3)})
    (p/'timing.json').write_text(json.dumps(d,indent=2)+'\n')
if __name__=='__main__':
    a,b=map(Path,sys.argv[1:]);compare(a,b);timing(a);timing(b)
