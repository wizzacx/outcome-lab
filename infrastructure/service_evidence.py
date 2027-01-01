"""Bounded UBL plus in-toto service appraisal; no physical or legal claim."""
import datetime,hashlib,json
from pathlib import Path
from lxml import etree
from in_toto.models.layout import Layout,Step
from in_toto.models.metadata import Envelope
from in_toto.verifylib import in_toto_verify
from contract_verifier import digest

B='urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2'
A='urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2'
NS={'cbc':B,'cac':A}
M=['contract.json','order.xml']
P=['response.xml','claim.json']
W=['observation.json','received.json','receipt.xml']
def profile(c,provider,witness,expiry):
    if c['domain'] not in ('digital-normalization','local-custody-token') or provider.keyid==witness.keyid:raise ValueError('unsupported profile')
    def rules(names):return [['REQUIRE',n] for n in names]+[['ALLOW',n] for n in names]+[['DISALLOW','*']]
    def bind(names,kind):return [['MATCH',n,'WITH',kind,'FROM','merchant'] for n in names]
    return Layout(steps=[Step(name='merchant',pubkeys=[provider.keyid],threshold=1,expected_materials=rules(M),expected_products=rules(P)),Step(name='witness',pubkeys=[witness.keyid],threshold=1,expected_materials=[['REQUIRE',n] for n in M+P]+bind(M,'MATERIALS')+bind(P,'PRODUCTS')+[['DISALLOW','*']],expected_products=rules(W))],keys={k.keyid:{'keyid':k.keyid,**k.to_dict()} for k in (provider,witness)},expires=expiry,readme='agreed-contract:'+digest(c))
def verify_current(link,public_key,folder,materials,products):
    link.verify_signature({ 'keyid':public_key.keyid,**public_key.to_dict()})
    payload=link.get_payload()
    for observed,names in ((payload.materials,materials),(payload.products,products)):
        if set(observed)!=set(names):raise ValueError('unexpected artifact set')
        for n in names:
            if observed[n].get('sha256')!=hashlib.sha256((folder/n).read_bytes()).hexdigest():raise ValueError('artifact binding')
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
        expected={'normalized':sorted(x.strip().lower() for x in c['input'])} if c['domain']=='digital-normalization' else {'custody_token':c['token'],'order':oid}
        if received!=expected:raise ValueError('domain predicate')
        return 'confirmed'
    except Exception as exc:
        # Unexpected programming/infrastructure failures must abort, not be scored as invalid.
        from securesystemslib.exceptions import VerificationError
        from in_toto.exceptions import SignatureVerificationError,RuleVerificationError,ThresholdVerificationError,LinkNotFoundError,LayoutExpiredError
        if isinstance(exc,(ValueError,VerificationError,SignatureVerificationError,RuleVerificationError,ThresholdVerificationError,LinkNotFoundError,LayoutExpiredError)):return 'invalid'
        raise
