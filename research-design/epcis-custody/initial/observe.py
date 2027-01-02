"""Separate process: retrieve actual local source response, preserve exact bytes."""
import hashlib,json,sys,urllib.request,urllib.error
from pathlib import Path
url,order=tuple(sys.argv[1:])
try:
    with urllib.request.urlopen(url,timeout=5) as r:status=r.status;data=r.read()
except urllib.error.HTTPError as e:
    if e.code!=404:raise
    status=404;data=b'null'
Path('received.bin').write_bytes(data)
Path('observation.json').write_text(json.dumps({'order':order,'status':status,'sha256':hashlib.sha256(data).hexdigest()},sort_keys=True))
import importlib.util
from lxml import etree
here=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('ubl',here.parent/'EXP-041-v1/ubl/run.py');ubl=importlib.util.module_from_spec(s);s.loader.exec_module(ubl)
Path('receipt.xml').write_bytes(etree.tostring(ubl.receipt('receipt',order,1 if status==200 else 0)))
