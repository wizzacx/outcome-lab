"""Separate merchant and witness processes; observe actual loopback HTTP status and bytes."""
import json,sys,hashlib,urllib.request,urllib.error,importlib.util
from pathlib import Path
from lxml import etree
here=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('ubl',here.parent/'EXP-041-v1/ubl/run.py');ubl=importlib.util.module_from_spec(s);s.loader.exec_module(ubl)
def put(n,x):Path(n).write_text(json.dumps(x,sort_keys=True,separators=(',',':')))
def xml(n,doc):Path(n).write_bytes(etree.tostring(doc))
role,mode,url=sys.argv[1:]
c=json.loads(Path('contract.json').read_text());oid=c['order']
if role=='merchant':
    xml('response.xml',ubl.response('response', 'OTHER' if mode=='wrong-order' else oid, 'AP'))
    put('claim.json',{'order':oid,'claimed':'complete'})
    if mode not in ('no-show','not-due','canceled'):
        v={'normalized':sorted(x.strip().lower() for x in c['input'])} if c['domain']=='digital-normalization' else {'custody_token':c['token'],'order':oid}
        if mode=='wrong-artifact':v={'wrong':'artifact'}
        put('artifact.json',v)
else:
    try:
        with urllib.request.urlopen(url+'/artifact.json',timeout=5) as r:status=r.status;data=r.read()
    except urllib.error.HTTPError as e:
        if e.code!=404:raise
        status=404;data=b'null'
    Path('received.json').write_bytes(data)
    put('observation.json',{'order':oid,'status':status,'sha256':hashlib.sha256(data).hexdigest()})
    xml('receipt.xml',ubl.receipt('receipt',oid,0 if status==404 or mode=='contradictory' else 1))
