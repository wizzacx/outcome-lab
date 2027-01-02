import importlib.util,json,sys
from pathlib import Path
from lxml import etree
here=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('ubl',here.parent/'EXP-041-v1/ubl/run.py');ubl=importlib.util.module_from_spec(s);s.loader.exec_module(ubl)
c=json.loads(Path('contract.json').read_text())
Path('response.xml').write_bytes(etree.tostring(ubl.response('response',c['order'],'AP')))
Path('claim.json').write_text(json.dumps({'order':c['order'],'assertion':sys.argv[1],'artifact_sha256':sys.argv[2] or None},sort_keys=True))
