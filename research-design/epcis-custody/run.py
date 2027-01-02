"""Freeze-scored local signed rental custody cases."""
import argparse,datetime as dt,hashlib,importlib.metadata as im,importlib.util,json,os,platform,shutil,subprocess,sys,tempfile
from pathlib import Path
from lxml import etree as E
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from securesystemslib.signer import CryptoSigner
from in_toto.models.layout import Layout,Step
from in_toto.models.metadata import Envelope
from in_toto.runlib import in_toto_run
from in_toto.verifylib import in_toto_verify
from jsonschema import Draft7Validator,FormatChecker
from rdflib import Graph,RDF,URIRef
from pyshacl import validate
from custody import *
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1];sys.path.insert(0,str(ROOT/'infrastructure'))
from contract_verifier import digest
from service_evidence import verify_current,NS as UBL_NS
spec=importlib.util.spec_from_file_location('ubl',HERE.parent/'EXP-041-v1/ubl/run.py');ubl=importlib.util.module_from_spec(spec);spec.loader.exec_module(ubl)
PLAN=json.loads((HERE/'PLAN.json').read_text())
M=['contract.json','order.xml'];P=['response.xml','claim.json'];W=['observation.json','received.bin','receipt.xml']
def sha(x):return hashlib.sha256(x).hexdigest()
def write(p,x):p.write_bytes(dump(x))
def pub(k):return {'keyid':k.keyid,**k.to_dict()}
def rules(ns):return [['REQUIRE',n] for n in ns]+[['ALLOW',n] for n in ns]+[['DISALLOW','*']]
def layout(c,p,w,o):
    assert p.keyid!=w.keyid
    l=Layout(steps=[Step(name='merchant',pubkeys=[p.keyid],threshold=1,expected_materials=rules(M),expected_products=rules(P)),
      Step(name='witness',pubkeys=[w.keyid],threshold=1,expected_materials=[['REQUIRE',n] for n in M+P]+[['MATCH',n,'WITH',k,'FROM','merchant'] for k,names in [('MATERIALS',M),('PRODUCTS',P)] for n in names]+[['DISALLOW','*']],expected_products=rules(W))],
      keys={k.keyid:pub(k) for k in (p,w)},expires='2035-01-01T00:00:00Z',readme='agreed-contract:'+digest(c))
    env=Envelope.from_signable(l);env.create_signature(o);return env
class LocalResolver(E.Resolver):
    def __init__(self,root):self.root=root
    def resolve(self,url,pubid,context):
        if url.startswith('https://ref.gs1.org/standards/epcis/2.0.1/'):
            return self.resolve_filename(str(self.root/url.rsplit('/',1)[-1]),context)
        if '://' in url:raise IOError('unapproved schema remote reference')
        return None
class Schemas:
    def __init__(self,epcis,ubl_dir):
        self.root=epcis
        self.json=Draft7Validator(json.loads((epcis/'epcis-json-schema.json').read_text()),format_checker=FormatChecker())
        p=E.XMLParser(resolve_entities=False,no_network=True);p.resolvers.add(LocalResolver(epcis))
        self.xml=E.XMLSchema(E.parse(str(epcis/'epcglobal-epcis-2_0.xsd'),p))
        self.context=json.loads((epcis/'epcis-context.jsonld').read_text())['@context']
        self.shapes=Graph().parse(epcis/'epcis-shacl.ttl',format='turtle')
        self.ontology=Graph().parse(epcis/'epcis-ontology.ttl',format='turtle');self.ontology.parse(epcis/'cbv-ontology.ttl',format='turtle')
        self.ubl={k:E.XMLSchema(E.parse(str(ubl_dir/f'UBL-{k}-2.5.xsd'))) for k in ['Order','OrderResponse','ReceiptAdvice']}
    def check(self,arm,data):
        if arm=='direct':return {}
        if arm=='epcis-xml':
            doc=E.fromstring(data,parser=E.XMLParser(no_network=True,resolve_entities=False))
            return {'xsd':self.xml.validate(doc)}
        doc=json.loads(data);ok=self.json.is_valid(doc)
        assert doc['@context']==[CONTEXT]
        copy=dict(doc);copy['@context']=self.context
        graph=Graph().parse(data=json.dumps(copy),format='json-ld',publicID='https://example.invalid/custody.jsonld')
        # Nonvacuity: a typed event per event row.
        n=len(set(graph.subjects(RDF.type,URIRef('https://ref.gs1.org/epcis/ObjectEvent'))))
        assert n==len(doc['epcisBody']['eventList']),('unexpected RDF event count',n)
        # Official SHACL graph failed to load in both independent engines in the
        # separate preserved probe. Do not score a modified graph as conformance.
        return {'json_schema':ok,'shacl_available':False,'rdf_events':n}
def appraise(c,arm,folder,env,owner,provider,witness,links,s):
    schemas={}
    try:
        if env.get_payload().readme!='agreed-contract:'+digest(c) or json.loads((folder/'contract.json').read_text())!=c:raise ValueError('agreement')
        env.verify_signature(pub(owner));assert dt.datetime.fromisoformat(env.get_payload().expires.replace('Z','+00:00'))>dt.datetime.now(dt.timezone.utc)
        merchant=Envelope.load(str(links/f'merchant.{provider.keyid[:8]}.link'));verify_current(merchant,provider,folder,M,P)
        doc,res=[E.parse(str(folder/f)) for f in ('order.xml','response.xml')];schemas={k:s.ubl[k].validate(v) for k,v in [('Order',doc),('OrderResponse',res)]}
        if not all(schemas.values()) or doc.findtext('cbc:ID',namespaces=UBL_NS)!=c['order'] or doc.findtext('cac:OrderLine/cac:LineItem/cac:Item/cbc:Name',namespaces=UBL_NS)!=c['domain'] or res.findtext('cac:OrderReference/cbc:ID',namespaces=UBL_NS)!=c['order'] or res.findtext('cbc:OrderResponseCode',namespaces=UBL_NS)!='AP':raise ValueError('UBL binding')
        if c['state']=='canceled':return 'canceled',schemas,{}
        p=links/f'witness.{witness.keyid[:8]}.link'
        if not p.exists():return ('invalid' if list(links.glob('witness.*.link')) else 'unknown'),schemas,{}
        obs=Envelope.load(str(p));verify_current(obs,witness,folder,M+P,W)
        in_toto_verify(env,{owner.keyid:pub(owner)},link_dir_path=str(links),persist_inspection_links=False)
        ob=json.loads((folder/'observation.json').read_text());raw=(folder/'received.bin').read_bytes()
        receipt=E.parse(str(folder/'receipt.xml'));schemas['ReceiptAdvice']=s.ubl['ReceiptAdvice'].validate(receipt)
        qty=receipt.findtext('cac:ReceiptLine/cbc:ReceivedQuantity',namespaces=UBL_NS)
        if not schemas['ReceiptAdvice'] or receipt.findtext('cac:OrderReference/cbc:ID',namespaces=UBL_NS)!=c['order'] or ob['order']!=c['order'] or ob['sha256']!=sha(raw):raise ValueError('observation binding')
        if ob['status']==404 and qty=='0' and raw==b'null':return 'not-observed',schemas,{}
        if ob['status']!=200 or qty!='1':raise ValueError('observation response')
        claim=json.loads((folder/'claim.json').read_text())
        if claim['artifact_sha256']!=sha(raw) or claim['order']!=c['order']:raise ValueError('claim binding')
        checks=s.check(arm,raw)
        if any(not v for k,v in checks.items() if k in ('xsd','json_schema','shacl')):return 'invalid',schemas,checks
        try:return predicate(c,normalize(arm,raw)),schemas,checks
        except (ValueError,KeyError,TypeError):return 'invalid',schemas,checks
    except Exception as exc:
        from securesystemslib.exceptions import VerificationError
        from in_toto.exceptions import SignatureVerificationError,RuleVerificationError,ThresholdVerificationError,LinkNotFoundError,LayoutExpiredError
        if isinstance(exc,(ValueError,VerificationError,SignatureVerificationError,RuleVerificationError,ThresholdVerificationError,LinkNotFoundError,LayoutExpiredError)):return 'invalid',schemas,{}
        raise
def att(folder,name,materials,products,command,key,links):
    orig=Path.cwd()
    try:
        os.chdir(folder);in_toto_run(name,materials,products,command,signer=key,metadata_directory=str(links),use_dsse=True,record_streams=True,timeout=15)
    finally:os.chdir(orig)
def run(a):
    s=Schemas(a.epcis,a.ubl);rows=[];traces=[]
    for case,expected in PLAN['cases'].items():
      for arm in PLAN['arms']:
        c=contract(case);data=encode(arm,events(case))
        with tempfile.TemporaryDirectory() as td:
          base=Path(td);m,w,v,links,source=[base/d for d in ['merchant','witness','verify','links','observer-source']]
          for p in (m,w,v,links,source):p.mkdir()
          keys={k:CryptoSigner(Ed25519PrivateKey.generate()) for k in ('owner','merchant','witness')};o,p,q=[keys[k] for k in ('owner','merchant','witness')]
          env=layout(c,p.public_key,q.public_key,o)
          write(m/'contract.json',c);(m/'order.xml').write_bytes(E.tostring(ubl.order(c['order'],c['domain'])))
          att(m,'merchant',M,P,[sys.executable,str(HERE/'merchant.py'),'custody-claimed' if data else 'booked',sha(data) if data else ''],p,links)
          for n in M+P:
            for dest in (v,w):shutil.copyfile(m/n,dest/n)
          log=[]
          if case not in ('booking-only','seller-only','canceled'):
            if data:(source/'event').write_bytes(data)
            code="from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler;s=ThreadingHTTPServer(('127.0.0.1',0),SimpleHTTPRequestHandler);print(s.server_port,flush=True);s.serve_forever()"
            with (base/'http.log').open('w') as f:
                proc=subprocess.Popen([sys.executable,'-u','-c',code],cwd=source,stdout=subprocess.PIPE,stderr=f,text=True)
                try:
                    port=int(proc.stdout.readline());att(w,'witness',M+P,W,[sys.executable,str(HERE/'observe.py'),f'http://127.0.0.1:{port}/event',c['order']],p if case=='wrong-witness' else q,links)
                    for n in W:shutil.copyfile(w/n,v/n)
                finally:proc.terminate();proc.wait(timeout=5);proc.stdout.close()
            log=[line.split('"')[1]+' '+line.split('"')[2].strip() for line in (base/'http.log').read_text().splitlines() if '"' in line]
          if case=='tampered-observation':(v/'received.bin').write_bytes(b'tampered')
          decision,ubl_checks,epcis_checks=appraise(c,arm,v,env,o.public_key,p.public_key,q.public_key,links,s)
          row={'case':case,'arm':arm,'expected':expected,'decision':decision,'ubl':ubl_checks,'epcis':{k:x for k,x in epcis_checks.items() if k!='shacl_report'},'http':log,'evidence_bytes':len(data) if data else 0}
          rows.append(row);traces.append({**row,'contract':c,'artifacts':{x.name:x.read_text() for x in v.iterdir()},'layout':env.to_dict(),'keys':{k:pub(x.public_key) for k,x in keys.items()},'links':{x.name:json.loads(x.read_text()) for x in links.iterdir()},'shacl_report':epcis_checks.get('shacl_report')})
          print(case,arm,decision,flush=True)
    return rows,traces
def metrics(rows):
    result={'cases':len(rows),'arms':{}}
    for arm in PLAN['arms']:
        r=[x for x in rows if x['arm']==arm]
        result['arms'][arm]={'correct':sum(x['decision']==x['expected'] for x in r),'decisions':len(r),'false_confirmations':sum(x['decision']=='confirmed' and x['expected']!='confirmed' for x in r),
          'counts':{k:sum(x['decision']==k for x in r) for k in sorted(set(x['expected'] for x in r))},
          'ubl_valid':sum(sum(x['ubl'].values()) for x in r),'ubl_total':sum(len(x['ubl']) for x in r),
          'http_200':sum(any(' 200 ' in s or s.endswith(' 200 -') for s in x['http']) for x in r),
          'http_404':sum(any(' 404 ' in s or s.endswith(' 404 -') for s in x['http']) for x in r),
          'fixture_bytes':next(x['evidence_bytes'] for x in r if x['case']=='pickup-return'),
          'epcis_schema':{k:{'valid':sum(x['epcis'].get(k)==True for x in r),'total':sum(k in x['epcis'] for x in r)} for k in ('xsd','json_schema','shacl') if any(k in x['epcis'] for x in r)}}
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--epcis',type=Path,required=True);p.add_argument('--ubl',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    rows,traces=run(a);a.output.mkdir();write(a.output/'rows.json',rows);write(a.output/'trace.json',traces);write(a.output/'metrics.json',metrics(rows))
    write(a.output/'runtime.json',{'python':platform.python_version(),'platform':platform.system()+' '+platform.release(),'arch':platform.machine(),'packages':{k:im.version(k) for k in ('in-toto','securesystemslib','cryptography','lxml','rdflib','pyshacl','jsonschema')},'human_participants':0,'model':None})
    print(json.dumps(metrics(rows),indent=2))
