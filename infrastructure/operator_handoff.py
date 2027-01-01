"""A bounded two-operator rehearsal using existing UBL, in-toto and mutual TLS.
Not a public production server, identity PKI or payment authorization.
"""
import argparse,datetime,hashlib,http.client,http.server,importlib.util,ipaddress,json,os,re,shutil,ssl,sys,tempfile
from pathlib import Path
from urllib.parse import urlsplit
from cryptography import x509
from cryptography.x509.oid import NameOID,ExtendedKeyUsageOID
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PublicFormat,PrivateFormat,NoEncryption,load_pem_private_key
from securesystemslib.signer import CryptoSigner,SSlibKey
from in_toto.models.metadata import Envelope
from in_toto.models.link import Link
from lxml import etree
from service_evidence import M,P,W,NS,profile,appraise,verify_current
from contract_verifier import digest,canonical
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('ubl',ROOT/'research-design/EXP-041-v1/ubl/run.py');ubl=importlib.util.module_from_spec(spec);spec.loader.exec_module(ubl)
MAX=1024*1024
def sha(v):return hashlib.sha256(v).hexdigest()
def read(p):
    if p.is_symlink() or not p.is_file() or p.stat().st_size>MAX:raise ValueError('missing, unsafe or oversized file')
    return p.read_bytes()
def j(p):return json.loads(read(p))
def put(p,x):p.write_bytes(canonical(x))
def keyfile(path,k):
    with os.fdopen(os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'wb') as f:f.write(k.private_bytes(Encoding.PEM,PrivateFormat.PKCS8,NoEncryption()))
def signer(d,name):return CryptoSigner(load_pem_private_key(read(d/(name+'.key.pem')),password=None))
def pub(k):return {'keyid':k.keyid,**k.to_dict()}
def key(i,name):
    v=dict(i['signers'][name]);kid=v.pop('keyid');return SSlibKey.from_dict(kid,v)
def fingerprint(i):return sha(canonical(i))
def cert_der(p):return x509.load_pem_x509_certificate(read(p)).public_bytes(Encoding.DER)
def init(a):
    d=a.private;d.mkdir(mode=0o700);a.public.mkdir()
    roles=('owner','witness') if a.role=='buyer' else ('merchant',)
    keys={}
    for name in roles:
        k=Ed25519PrivateKey.generate();keyfile(d/(name+'.key.pem'),k);keys[name]=pub(CryptoSigner(k).public_key)
    tls=Ed25519PrivateKey.generate();keyfile(d/'tls.key.pem',tls)
    n=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,a.host)])
    try:san=x509.IPAddress(ipaddress.ip_address(a.host))
    except ValueError:san=x509.DNSName(a.host)
    now=datetime.datetime.now(datetime.timezone.utc)
    cert=x509.CertificateBuilder().subject_name(n).issuer_name(n).public_key(tls.public_key()).serial_number(x509.random_serial_number()).not_valid_before(now-datetime.timedelta(minutes=5)).not_valid_after(now+datetime.timedelta(days=30)).add_extension(x509.BasicConstraints(ca=True,path_length=0),critical=True).add_extension(x509.SubjectAlternativeName([san]),critical=False).add_extension(x509.KeyUsage(digital_signature=True,content_commitment=False,key_encipherment=False,data_encipherment=False,key_agreement=False,key_cert_sign=True,crl_sign=True,encipher_only=False,decipher_only=False),critical=True).add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.CLIENT_AUTH if a.role=='buyer' else ExtendedKeyUsageOID.SERVER_AUTH]),critical=False).sign(tls,algorithm=None)
    raw=cert.public_bytes(Encoding.PEM)
    for f in (d/'tls.cert.pem',a.public/'tls.cert.pem'):f.write_bytes(raw)
    identity={'version':1,'role':a.role,'signers':keys,'tls_sha256':sha(cert.public_bytes(Encoding.DER))}
    for f in (d/'identity.json',a.public/'identity.json'):put(f,identity)
    print(json.dumps({'fingerprint':fingerprint(identity),'role':a.role}))
def identity(d,role,pin=None):
    i=j(d/'identity.json')
    if i['version']!=1 or i['role']!=role or set(i['signers'])!=({'owner','witness'} if role=='buyer' else {'merchant'}):raise ValueError('role identity')
    if pin is not None and fingerprint(i)!=pin:raise ValueError('public identity fingerprint mismatch')
    if i['tls_sha256']!=sha(cert_der(d/'tls.cert.pem')):raise ValueError('TLS certificate mismatch')
    for name in i['signers']:key(i,name)
    return i
def contract(c):
    if type(c)!=dict or c.get('state')!='due' or not isinstance(c.get('order'),str) or not re.fullmatch('[a-zA-Z0-9-]{1,80}',c['order']):raise ValueError('invalid contract')
    if c.get('domain')=='digital-normalization':
        if set(c)!={'order','state','domain','input'} or not isinstance(c['input'],list) or not 1<=len(c['input'])<=100 or not all(isinstance(v,str) and len(v)<=200 for v in c['input']):raise ValueError('invalid input')
    elif c.get('domain')=='local-custody-token':
        if set(c)!={'order','state','domain','token'} or not isinstance(c['token'],str) or not re.fullmatch('[a-zA-Z0-9-]{1,100}',c['token']):raise ValueError('invalid token')
    else:raise ValueError('unsupported contract domain')
    return c
def schemas(d):return {k:etree.XMLSchema(etree.parse(str(d/f'UBL-{k}-2.5.xsd'))) for k in ('Order','OrderResponse','ReceiptAdvice')}
def safe_xml(p):
    data=read(p);root=etree.fromstring(data,parser=etree.XMLParser(resolve_entities=False,no_network=True,load_dtd=False))
    if root.getroottree().docinfo.doctype:raise ValueError('DTD not allowed')
    return root
def copy(src,dst,names):
    for n in names:(dst/n).write_bytes(read(src/n))
def linkname(role,k):return f'{role}.{k.keyid[:8]}.link'
def attest(folder,role,materials,products,s,output):
    hashes=lambda ns:{n:{'sha256':sha(read(folder/n))} for n in ns}
    l=Link(name=role,materials=hashes(materials),products=hashes(products),command=[],byproducts={},environment={})
    e=Envelope.from_signable(l);e.create_signature(s);e.dump(str(output/linkname(role,s.public_key)))
def layout_checked(d,buyer,merchant,xs):
    values=[i['keyval']['public'] for i in [buyer['signers']['owner'],buyer['signers']['witness'],merchant['signers']['merchant']]]
    if len(set(values))!=3 or buyer['tls_sha256']==merchant['tls_sha256']:raise ValueError('distinct role keys required')
    c=contract(j(d/'contract.json'));l=Envelope.from_dict(j(d/'layout.json'))
    l.verify_signature(pub(key(buyer,'owner')))
    p=l.get_payload();expiry=p.expires
    if datetime.datetime.fromisoformat(expiry.replace('Z','+00:00'))<=datetime.datetime.now(datetime.timezone.utc):raise ValueError('expired layout')
    # Exact locally reproduced policy: prevents arbitrary signed inspection commands.
    if l.payload!=Envelope.from_signable(profile(c,key(merchant,'merchant'),key(buyer,'witness'),expiry)).payload:raise ValueError('unexpected layout')
    xml=safe_xml(d/'order.xml')
    if not xs['Order'].validate(xml) or xml.findtext('cbc:ID',namespaces=NS)!=c['order'] or xml.findtext('cac:OrderLine/cac:LineItem/cac:Item/cbc:Name',namespaces=NS)!=c['domain']:raise ValueError('order mismatch')
    return c,l
def request(a):
    buyer=identity(a.private,'buyer');merchant=identity(a.peer,'merchant',a.pin);c=contract(j(a.contract));a.out.mkdir()
    put(a.out/'contract.json',c);(a.out/'order.xml').write_bytes(etree.tostring(ubl.order(c['order'],c['domain'])))
    expiry=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(days=1)).strftime('%Y-%m-%dT%H:%M:%SZ')
    if a.policy=='manual':
        spec=importlib.util.spec_from_file_location('manual_layout',ROOT/'research-design/service-evidence/run.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v);layout=v.manual(c,key(merchant,'merchant'),key(buyer,'witness'),expiry)
    else:layout=profile(c,key(merchant,'merchant'),key(buyer,'witness'),expiry)
    envelope=Envelope.from_signable(layout);envelope.create_signature(signer(a.private,'owner'));envelope.dump(str(a.out/'layout.json'))
    layout_checked(a.out,buyer,merchant,schemas(a.schemas));print(json.dumps({'state':'request-ready','order':c['order']}))
def acceptance_checked(folder,buyer,merchant,xs):
    c,l=layout_checked(folder,buyer,merchant,xs);p=key(merchant,'merchant')
    e=Envelope.from_dict(j(folder/linkname('merchant',p)));verify_current(e,p,folder,M,P)
    xml=safe_xml(folder/'response.xml');claim=j(folder/'claim.json')
    if not xs['OrderResponse'].validate(xml) or xml.findtext('cac:OrderReference/cbc:ID',namespaces=NS)!=c['order'] or xml.findtext('cbc:OrderResponseCode',namespaces=NS)!='AP' or set(claim)!={'order','artifact_sha256'} or claim['order']!=c['order'] or not re.fullmatch('[0-9a-f]{64}',claim['artifact_sha256']):raise ValueError('merchant response mismatch')
    return c,l,claim
def accept(a):
    merchant=identity(a.private,'merchant');buyer=identity(a.peer,'buyer',a.pin);xs=schemas(a.schemas)
    c,l=layout_checked(a.request,buyer,merchant,xs)
    a.out.mkdir();a.delivery.mkdir(mode=0o700)
    with tempfile.TemporaryDirectory() as d:
        folder=Path(d);copy(a.request,folder,M+['layout.json'])
        artifact={'normalized':sorted(v.strip().lower() for v in c['input'])} if c['domain']=='digital-normalization' else {'custody_token':c['token'],'order':c['order']}
        put(a.delivery/'artifact.json',artifact)
        (folder/'response.xml').write_bytes(etree.tostring(ubl.response('response-'+c['order'],c['order'],'AP')))
        put(folder/'claim.json',{'order':c['order'],'artifact_sha256':sha(read(a.delivery/'artifact.json'))})
        attest(folder,'merchant',M,P,signer(a.private,'merchant'),folder)
        acceptance_checked(folder,buyer,merchant,xs);copy(folder,a.out,P+[linkname('merchant',key(merchant,'merchant'))])
    print(json.dumps({'state':'accepted','order':c['order'],'artifact_sha256':sha(read(a.delivery/'artifact.json'))}))
def tls_context(private,peer,server):
    ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER if server else ssl.PROTOCOL_TLS_CLIENT);ctx.minimum_version=ssl.TLSVersion.TLSv1_3
    ctx.verify_mode=ssl.CERT_REQUIRED
    ctx.load_verify_locations(cadata=read(peer/'tls.cert.pem').decode());ctx.load_cert_chain(str(private/'tls.cert.pem'),str(private/'tls.key.pem'))
    return ctx
def serve(a):
    merchant=identity(a.private,'merchant');buyer=identity(a.peer,'buyer',a.pin)
    if not re.fullmatch('[a-zA-Z0-9-]{1,80}',a.order):raise ValueError('invalid order')
    # Private authenticated testing only. Loopback default; nonloopback requires explicit opt-in.
    if a.bind!='127.0.0.1' and not a.private_network:raise ValueError('nonloopback requires explicit private-network flag')
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self,*_):pass
        def do_GET(self):
            if sha(self.connection.getpeercert(binary_form=True))!=buyer['tls_sha256']:self.send_error(403);return
            if self.path!='/artifact/'+a.order:self.send_error(404);return
            try:data=read(a.delivery/'artifact.json');status=200
            except ValueError:data=b'';status=404
            self.send_response(status);self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
            print(json.dumps({'order':a.order,'http_status':status,'client_cert_sha256':buyer['tls_sha256'],'artifact_sha256':sha(data)}),flush=True)
    s=http.server.ThreadingHTTPServer((a.bind,a.port),Handler);s.socket=tls_context(a.private,a.peer,True).wrap_socket(s.socket,server_side=True)
    print(json.dumps({'port':s.server_port,'tls':'TLSv1.3-or-newer'}),flush=True);s.serve_forever()
def fetch(a,c,merchant):
    u=urlsplit(a.url)
    if u.scheme!='https' or u.username or u.password or u.path not in ('','/') or u.query or u.fragment or not u.hostname:raise ValueError('HTTPS origin required')
    con=http.client.HTTPSConnection(u.hostname,u.port or 443,context=tls_context(a.private,a.peer,False),timeout=5)
    try:
        con.connect()
        if sha(con.sock.getpeercert(binary_form=True))!=merchant['tls_sha256']:raise ssl.SSLError('wrong merchant TLS certificate')
        tls=con.sock.version();con.request('GET','/artifact/'+c['order']);r=con.getresponse();raw=r.read(MAX+1)
        if len(raw)>MAX or r.status not in (200,404):raise ValueError('unsupported delivery response')
        return r.status,raw if r.status==200 else b'null',tls
    finally:con.close()
def build(a,folder,buyer,merchant):
    copy(a.request,folder,M+['layout.json'])
    copy(a.response,folder,P+[linkname('merchant',key(merchant,'merchant'))])
def observe(a):
    buyer=identity(a.private,'buyer');merchant=identity(a.peer,'merchant',a.pin);xs=schemas(a.schemas)
    with tempfile.TemporaryDirectory() as d:
        folder=Path(d);build(a,folder,buyer,merchant);c,l,claim=acceptance_checked(folder,buyer,merchant,xs)
        try:status,raw,tls=fetch(a,c,merchant)
        except (OSError,http.client.HTTPException):
            print(json.dumps({'state':'transport-refused'}));return 3
        (folder/'received.json').write_bytes(raw)
        put(folder/'observation.json',{'order':c['order'],'status':status,'sha256':sha(raw),'transport':'mtls','peer_cert_sha256':merchant['tls_sha256'],'tls_version':tls})
        (folder/'receipt.xml').write_bytes(etree.tostring(ubl.receipt('receipt-'+c['order'],c['order'],1 if status==200 else 0)))
        attest(folder,'witness',M+P,W,signer(a.private,'witness'),folder)
        a.out.mkdir();copy(folder,a.out,W+[linkname('witness',key(buyer,'witness'))])
        print(json.dumps({'state':'observed','http_status':status,'sha256':sha(raw),'tls_version':tls}))
def verify(a):
    buyer=identity(a.buyer,'buyer',a.buyer_pin);merchant=identity(a.merchant,'merchant',a.merchant_pin);xs=schemas(a.schemas)
    with tempfile.TemporaryDirectory() as d:
        folder=Path(d)
        try:
            build(a,folder,buyer,merchant);c,l,claim=acceptance_checked(folder,buyer,merchant,xs)
            if a.observed:
                copy(a.observed,folder,W+[linkname('witness',key(buyer,'witness'))])
                safe_xml(folder/'receipt.xml')
                v=j(folder/'observation.json')
                if v.get('transport')!='mtls' or v.get('peer_cert_sha256')!=merchant['tls_sha256'] or v.get('tls_version')!='TLSv1.3':raise ValueError('unbound transport observation')
                if v['status']==200 and claim['artifact_sha256']!=sha(read(folder/'received.json')):raise ValueError('merchant-delivery digest mismatch')
            outcome=appraise(c,folder,l,key(buyer,'owner'),key(merchant,'merchant'),key(buyer,'witness'),folder,xs)
        except Exception as e:
            from securesystemslib.exceptions import VerificationError
            from in_toto.exceptions import SignatureVerificationError
            if not isinstance(e,(ValueError,FileNotFoundError,KeyError,VerificationError,SignatureVerificationError,etree.XMLSyntaxError)):raise
            outcome='invalid'
        print(json.dumps({'outcome':outcome}))
def main():
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='cmd',required=True)
    def opts(name,paths,strs=()):
        q=sub.add_parser(name)
        for k in paths:q.add_argument('--'+k,type=Path,required=True)
        for k in strs:q.add_argument('--'+k,required=True)
        return q
    q=opts('init',('private','public'),('role','host'))
    q=opts('request',('private','peer','schemas','contract','out'),('pin',));q.add_argument('--policy',choices=('manual','compiled'),default='compiled')
    q=opts('accept',('private','peer','schemas','request','out','delivery'),('pin',))
    q=opts('serve',('private','peer','delivery'),('pin','order'));q.add_argument('--bind',default='127.0.0.1');q.add_argument('--port',type=int,default=0);q.add_argument('--private-network',action='store_true')
    q=opts('observe',('private','peer','schemas','request','response','out'),('pin','url'))
    q=opts('verify',('buyer','merchant','schemas','request','response'),('buyer-pin','merchant-pin'));q.add_argument('--observed',type=Path)
    a=p.parse_args()
    if a.cmd=='init' and a.role not in ('buyer','merchant'):p.error('invalid role')
    try:return globals()[a.cmd](a)
    except (ValueError,FileNotFoundError) as e:print(json.dumps({'state':'trust-refused','reason':str(e)}));return 2
if __name__=='__main__':raise SystemExit(main())
