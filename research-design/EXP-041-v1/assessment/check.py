import collections,json,sys
from pathlib import Path
r=json.loads((Path(sys.argv[1])/'assessment-results.json').read_text());c=collections.Counter(tuple(x['assessment'][k] for k in ('enforcement','evidence_binding','fulfillment')) for x in r)
assert len(r)==48 and c=={('approve','valid','verified-met'):12,('block','valid','verified-not-met'):12,('block','invalid','not-established'):18,('hold','missing','not-established'):6},c
print(c)
