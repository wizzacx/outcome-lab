import json,sys,collections
from pathlib import Path
p=Path(sys.argv[1]);r=json.loads((p/'history-results.json').read_text())
assert len(r)==408 and len({(v['policy'],v['tx']) for v in r})==408
for pol in ('legacy-fixture','closed-kernel'):
    rows=[v for v in r if v['policy']==pol]
    assert len(rows)==204
    exp='Illegal' if pol=='legacy-fixture' else 'Ok'
    assert all(v['result']==exp for v in rows),collections.Counter(v['result'] for v in rows)
print('204 legacy histories illegal; 204 hardened histories linearizable under the sequential contract model')
