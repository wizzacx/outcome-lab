"""Local extension of the frozen operator handoff for a synthetic reservation.
Shared existing mTLS, UBL and in-toto transport/evidence helpers; no production server.
"""
import argparse,datetime,hashlib,json,re,sys,tempfile
from pathlib import Path
from types import SimpleNamespace
from lxml import etree
from in_toto.models.metadata import Envelope
from in_toto.verifylib import in_toto_verify
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'infrastructure'))
import operator_handoff as h
from service_evidence import NS,M,P,W,verify_current,profile as base_profile
from contract_verifier import digest,canonical
from mapping import normalize,Hold,timestamp
DOMAIN='equipment-window-reservation'
SEMANTIC=('asset','start','end','interval')
def contract(c):
    names={'order','family','revision','previous','domain','state','asset','start','end','interval','catalog_sha256','crosswalk_sha256'}
    if type(c)!=dict or set(c)!=names or c['domain']!=DOMAIN or c['state']!='due':raise ValueError('invalid reservation contract')
    if not isinstance(c['family'],str) or not re.fullmatch(r'[A-Za-z0-9-]{1,60}',c['family']) or type(c['revision']) is not int or not 1<=c['revision']<=99 or c['order']!=f"{c['family']}-r{c['revision']}":raise ValueError('invalid agreement revision')
    validhash=lambda x:isinstance(x,str) and bool(re.fullmatch('[0-9a-f]{64}',x))
    if (c['revision']==1 and c['previous'] is not None) or (c['revision']>1 and not validhash(c['previous'])):raise ValueError('invalid parent')
    if not isinstance(c['asset'],str) or not re.fullmatch(r'urn:oc:asset:[a-z0-9-]+',c['asset']) or c['interval']!='[start,end)':raise ValueError('invalid asset or interval')
    if timestamp(c['start'],'offset')!=c['start'] or timestamp(c['end'],'offset')!=c['end'] or c['start']>=c['end']:raise ValueError('invalid canonical window')
    if type(c['catalog_sha256'])!=dict or set(c['catalog_sha256'])!={'buyer','merchant'} or not all(validhash(x) for x in c['catalog_sha256'].values()) or not validhash(c['crosswalk_sha256']):raise ValueError('invalid mapping provenance')
    return c
def profile(c,p,w,expiry):
    # Same actual upstream Layout structure; the old allowlist is kept unchanged in
    # the frozen module. This new domain is explicitly allowlisted here.
    contract(c)
    layout=base_profile({'domain':'local-custody-token'},p,w,expiry)
    layout.readme='agreed-contract:'+digest(c)
    return layout
def artifact(c,semantic=None):
    return {'reservation':semantic if semantic is not None else {k:c[k] for k in SEMANTIC},'order':c['order'],'revision':c['revision'],'contract_sha256':digest(c)}
def proposal(src,cross,arm,role,adapter_version=None):
    return {'role':role,'semantic':normalize(src,cross,arm,role,adapter_version),'source_sha256':digest(src),'crosswalk_sha256':digest(cross)}
def require_match(c,p):
    if p['role'] not in ('buyer','merchant') or p['semantic']!={k:c[k] for k in SEMANTIC} or p['source_sha256']!=c['catalog_sha256'][p['role']] or p['crosswalk_sha256']!=c['crosswalk_sha256']:raise Hold('role mapping differs from agreement')
def prior(a,b,m,xs):
    if bool(a.prior_request)!=bool(a.prior_response):raise Hold('incomplete prior acceptance')
    if not a.prior_request:return None
    with tempfile.TemporaryDirectory() as d:
        p=Path(d);h.copy(a.prior_request,p,M+['layout.json'])
        h.copy(a.prior_response,p,P+[h.linkname('merchant',h.key(m,'merchant'))])
        old,_,_=h.acceptance_checked(p,b,m,xs)
        return old
def check_parent(c,old):
    if c['revision']==1:
        if old is not None:raise ValueError('unexpected prior for initial agreement')
    elif old is None or old['family']!=c['family'] or old['revision']!=c['revision']-1 or digest(old)!=c['previous']:raise ValueError('prior agreement mismatch')
def mapped(a):
    p=proposal(h.j(a.source),h.j(a.crosswalk),a.arm,a.role,a.adapter_version)
    h.put(a.out,p);print(json.dumps({'state':'mapped','proposal':p}))
def request(a):
    buyer=h.identity(a.private,'buyer');merchant=h.identity(a.peer,'merchant',a.pin);xs=h.schemas(a.schemas)
    bp=proposal(h.j(a.source),h.j(a.crosswalk),a.arm,'buyer');mp=h.j(a.merchant_proposal)
    if mp.get('role')!='merchant' or mp.get('semantic')!=bp['semantic'] or mp.get('crosswalk_sha256')!=bp['crosswalk_sha256']:raise Hold('semantic agreement not reached')
    old=prior(a,buyer,merchant,xs)
    c=contract({'domain':DOMAIN,'state':'due','family':a.family,'order':f'{a.family}-r{a.revision}','revision':a.revision,'previous':digest(old) if old else None,**bp['semantic'],'catalog_sha256':{'buyer':bp['source_sha256'],'merchant':mp['source_sha256']},'crosswalk_sha256':bp['crosswalk_sha256']})
    require_match(c,bp);check_parent(c,old)
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'contract.json';h.put(path,c)
        h.request(SimpleNamespace(private=a.private,peer=a.peer,pin=a.pin,schemas=a.schemas,contract=path,out=a.out,policy=a.arm))
def accept(a):
    merchant=h.identity(a.private,'merchant');buyer=h.identity(a.peer,'buyer',a.pin);xs=h.schemas(a.schemas)
    c,l=h.layout_checked(a.request,buyer,merchant,xs)
    check_parent(c,prior(a,buyer,merchant,xs))
    mp=proposal(h.j(a.source),h.j(a.crosswalk),a.arm,'merchant');require_match(c,mp)
    a.out.mkdir();a.delivery.mkdir(mode=0o700)
    with tempfile.TemporaryDirectory() as d:
        p=Path(d);h.copy(a.request,p,M+['layout.json'])
        h.put(a.delivery/'artifact.json',artifact(c,mp['semantic']))
        (p/'response.xml').write_bytes(etree.tostring(h.ubl.response('response-'+c['order'],c['order'],'AP')))
        h.put(p/'claim.json',{'order':c['order'],'artifact_sha256':h.sha(h.read(a.delivery/'artifact.json'))})
        h.attest(p,'merchant',M,P,h.signer(a.private,'merchant'),p)
        h.acceptance_checked(p,buyer,merchant,xs)
        h.copy(p,a.out,P+[h.linkname('merchant',h.key(merchant,'merchant'))])
    print(json.dumps({'state':'accepted','order':c['order'],'artifact_sha256':h.sha(h.read(a.delivery/'artifact.json'))}))
def verify(a):
    buyer=h.identity(a.buyer,'buyer',a.buyer_pin);merchant=h.identity(a.merchant,'merchant',a.merchant_pin);xs=h.schemas(a.schemas)
    c,l=h.layout_checked(a.request,buyer,merchant,xs)
    if c['revision']>1 and not a.prior_request:
        print(json.dumps({'outcome':'unknown','reason':'prior acceptance unavailable'}));return
    check_parent(c,prior(a,buyer,merchant,xs))
    h.verify(a)

# Frozen service appraisal with only the domain predicate changed.
def appraise(c,folder,layout,owner,provider,witness,links,schemas):
    try:
        if layout.get_payload().readme!='agreed-contract:'+digest(c) or json.loads((folder/'contract.json').read_text())!=c:raise ValueError('wrong agreement')
        if datetime.datetime.fromisoformat(layout.get_payload().expires.replace('Z','+00:00'))<=datetime.datetime.now(datetime.timezone.utc):raise ValueError('expired agreement')
        layout.verify_signature({'keyid':owner.keyid,**owner.to_dict()})
        merchant=Envelope.load(str(links/f'merchant.{provider.keyid[:8]}.link'))
        verify_current(merchant,provider,folder,M,P)
        root=etree.parse(str(folder/'order.xml'));res=etree.parse(str(folder/'response.xml'))
        if not schemas['Order'].validate(root) or not schemas['OrderResponse'].validate(res):raise ValueError('invalid UBL')
        oid=root.findtext('cbc:ID',namespaces=NS)
        service=root.findtext('cac:OrderLine/cac:LineItem/cac:Item/cbc:Name',namespaces=NS)
        if oid!=c['order'] or service!=c['domain'] or res.findtext('cac:OrderReference/cbc:ID',namespaces=NS)!=oid or res.findtext('cbc:OrderResponseCode',namespaces=NS)!='AP':raise ValueError('order/response binding')
        if c['state'] in ('not-due','canceled'):return c['state']
        path=links/f'witness.{witness.keyid[:8]}.link'
        if not path.exists():return 'invalid' if list(links.glob('witness.*.link')) else 'unknown'
        obs=Envelope.load(str(path))
        verify_current(obs,witness,folder,M+P,W)
        in_toto_verify(layout,{owner.keyid:{'keyid':owner.keyid,**owner.to_dict()}},link_dir_path=str(links),persist_inspection_links=False)
        actual=json.loads((folder/'observation.json').read_text())
        received=json.loads((folder/'received.json').read_text())
        receipt=etree.parse(str(folder/'receipt.xml'))
        if not schemas['ReceiptAdvice'].validate(receipt):raise ValueError('invalid receipt')
        qty=receipt.findtext('cac:ReceiptLine/cbc:ReceivedQuantity',namespaces=NS)
        if receipt.findtext('cac:OrderReference/cbc:ID',namespaces=NS)!=oid or actual['order']!=oid:raise ValueError('wrong receipt')
        if actual['status']==404 and qty=='0' and received is None:return 'not-observed'
        if actual['status']!=200 or qty!='1' or actual['sha256']!=hashlib.sha256((folder/'received.json').read_bytes()).hexdigest():raise ValueError('contradictory observation')
        expected=artifact(contract(c))
        if received!=expected:raise ValueError('domain predicate')
        return 'confirmed'
    except Exception as exc:
        # Unexpected programming/infrastructure failures must abort, not be scored as invalid.
        from securesystemslib.exceptions import VerificationError
        from in_toto.exceptions import SignatureVerificationError,RuleVerificationError,ThresholdVerificationError,LinkNotFoundError,LayoutExpiredError
        if isinstance(exc,(ValueError,VerificationError,SignatureVerificationError,RuleVerificationError,ThresholdVerificationError,LinkNotFoundError,LayoutExpiredError)):return 'invalid'
        raise

# Apply the explicit extension only in this executable. The frozen stock CLI is
# unchanged; original signing, TLS, UBL and witness-byte checks still run.
h.contract=contract;h.profile=profile;h.appraise=appraise
def main():
    if len(sys.argv)>1 and sys.argv[1] in ('init','serve','observe'):return h.main()
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='cmd',required=True)
    def opts(name,paths,strs=()):
        q=sub.add_parser(name)
        for k in paths:q.add_argument('--'+k,type=Path,required=True)
        for k in strs:q.add_argument('--'+k,required=True)
        return q
    def arm(q):q.add_argument('--arm',choices=('manual','compiled'),required=True)
    def parents(q):
        q.add_argument('--prior-request',type=Path);q.add_argument('--prior-response',type=Path)
    q=opts('map',('source','crosswalk','out'),('role',));arm(q);q.add_argument('--adapter-version',type=int)
    q=opts('request',('private','peer','schemas','source','crosswalk','merchant-proposal','out'),('pin','family'));arm(q);parents(q);q.add_argument('--revision',type=int,required=True)
    q=opts('accept',('private','peer','schemas','source','crosswalk','request','out','delivery'),('pin',));arm(q);parents(q)
    q=opts('verify',('buyer','merchant','schemas','request','response'),('buyer-pin','merchant-pin'));parents(q);q.add_argument('--observed',type=Path)
    a=p.parse_args()
    try:return {'map':mapped,'request':request,'accept':accept,'verify':verify}[a.cmd](a)
    except Hold as e:print(json.dumps({'state':'held','reason':str(e)}));return 4
    except (ValueError,FileNotFoundError) as e:print(json.dumps({'state':'trust-refused','reason':str(e)}));return 2
if __name__=='__main__':raise SystemExit(main())
