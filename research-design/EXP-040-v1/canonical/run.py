"""Cross-language property check on independent RFC8785 implementations."""
import argparse,hashlib,json,platform,subprocess,sys
from pathlib import Path
import hypothesis
from hypothesis import given,settings,strategies as st
import rfc8785
P=Path(__file__).resolve().parents[3]/'infrastructure';sys.path.insert(0,str(P))
from canonical_contract import parse,canonical,digest
parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);a=parser.parse_args()
vectors=[
 {"key":"é","emoji":"🌐"},
 {"\ue000":"BMP","😀":"astral","a":"ASCII"},
 {"offset":-0.0,"positive":1.0,"tiny":1e-7,"threshold":1e-6,"large":1e20},
 {"\r":"carriage","\n":"line","a":"quote\"\\\t"},
 {"terms":{"currency":"CAD","limit_minor":200},"b":[True,None,False]},
 {"a":1,"A":2},
 {"number":9007199254740991},
 {"é":"composed","é":"decomposed"},
]
text=st.text(alphabet=st.characters(blacklist_categories=('Cs',)),max_size=12)
leaf=st.none()|st.booleans()|st.integers(-(2**53-1),2**53-1)|st.floats(allow_nan=False,allow_infinity=False,width=64)|text
schema=st.recursive(leaf,lambda children:st.lists(children,max_size=5)|st.dictionaries(text,children,max_size=5),max_leaves=10)
generated=[]
@given(schema)
@settings(max_examples=200,derandomize=True,database=None,deadline=None)
def collect(x):generated.append(x)
collect()
data=vectors+generated
raw=json.dumps(data,ensure_ascii=True,allow_nan=False).encode()
node_result=json.loads(subprocess.check_output(['node',str(Path(__file__).with_name('compare.cjs'))],input=raw))
rows=[]
for i,(v,j) in enumerate(zip(data,node_result,strict=True)):
    py=canonical(v).hex();old=json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode().hex()
    rows.append({'case':i,'class':'fixed' if i<len(vectors) else 'generated','input':v,'python_hex':py,'node_hex':j,'legacy_hex':old,'agreement':py==j,'legacy_matches':old==py})
bad=[]
for x in ('{"a":1,"a":2}','{"x":NaN}','{"x":Infinity}','{"x":9007199254740992}','"\\ud800"'):
    try:canonical(parse(x));ok=False
    except (ValueError,rfc8785.CanonicalizationError):ok=True
    bad.append({'input':x,'rejected':ok})
a.output.mkdir()
r={'runtime':{'python':platform.python_version(),'node':subprocess.check_output(['node','--version'],text=True).strip(),'python_jcs':'0.1.4','js_jcs':'2.1.0','hypothesis':hypothesis.__version__},'rows':rows,'invalid':bad}
(a.output/'canonical-results.json').write_text(json.dumps(r,ensure_ascii=True,sort_keys=True,indent=2)+'\n')
print('JCS independent agreement',sum(x['agreement'] for x in rows),'/',len(rows),'legacy byte differences',sum(not x['legacy_matches'] for x in rows),'strict reject',sum(x['rejected'] for x in bad),'/',len(bad))
if not all(x['agreement'] for x in rows) or not all(x['rejected'] for x in bad):raise SystemExit(1)
