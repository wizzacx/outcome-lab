"""Actual RDF/SHACL and independent relational buyer model, loopback PG booking."""
import argparse,collections,concurrent.futures,hashlib,importlib.metadata,json,os,platform,socket,sqlite3,subprocess,sys,tempfile,time,urllib.request,urllib.error
from pathlib import Path
from rdflib import Graph,Literal,RDF,XSD
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PrivateFormat,NoEncryption
import jwt,psycopg
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'infrastructure'))
from semantic_boundary import S,NODE,negotiate
from reservation_resource import merchant_commit,packet,observed_ok
from portable_lifecycle import ISSUER,RESOURCE,merchant_token
from portable_authority import DETAIL_TYPE
from canonical_contract import canonical,digest
from sdk_agency import pub
HERE=Path(__file__).resolve().parent
MODES=("equivalent","adjacent","other-resource","retry","overlap","tentative","pickup-intent","unknown-profile","missing-field","duplicate-field","currency","minor-unit","resource","interval","naive-time","tampered-mapping","missing-merchant","wrong-receipt","over-budget","missing-observation","false-pickup","tampered-observation")
def port():
    with socket.socket() as s:s.bind(("127.0.0.1",0));return s.getsockname()[1]
def start_pg(base):
    import pgserver
    bins=Path(pgserver.__file__).parent/"pginstall"/"bin";db=base/"pgdata"
    subprocess.run([str(bins/"initdb"),"-D",str(db),"-U","postgres","-A","trust","--no-locale","--encoding=UTF8"],capture_output=True,check=True)
    pt=port();log=(base/"postgres.log").open("w");proc=subprocess.Popen([str(bins/"postgres"),"-D",str(db),"-h","127.0.0.1","-p",str(pt),"-k",""],stdout=log,stderr=log)
    for _ in range(200):
        if proc.poll() is not None:raise RuntimeError("PG startup failed")
        try:
            c=connect(pt);c.close();return pt,proc,log
        except psycopg.OperationalError:time.sleep(.05)
    raise RuntimeError("PG timeout")
def connect(pt,autocommit=False):return psycopg.connect(host="127.0.0.1",port=pt,user="postgres",dbname="postgres",autocommit=autocommit)
def init(pt):
    with connect(pt,True) as z:
        for t in ("manual","profile"):
            z.execute(f"""CREATE TABLE {t}(tx text PRIMARY KEY, resource bigint NOT NULL CHECK(resource>=0 AND resource<9223372036854775807), resource_span int8range GENERATED ALWAYS AS(int8range(resource,resource+1,'[)')) STORED, slot tstzrange NOT NULL CHECK(NOT isempty(slot) AND NOT lower_inf(slot) AND NOT upper_inf(slot)), contract text NOT NULL,grant_hash text NOT NULL,receipt_hash text NOT NULL,start_iso text NOT NULL,end_iso text NOT NULL,active boolean NOT NULL DEFAULT true, EXCLUDE USING GIST(resource_span WITH &&,slot WITH &&) WHERE(active))""")
def fixture(tx,resource,mode):
    b={"tx":tx,"equipment":resource,"customer":"buyer-a","from":"2030-01-01T05:00:00-05:00","until":"2030-01-01T06:00:00-05:00","fee_cents":2000,"currency":"CAD","intent":"reserve","version":"buyer-json-v1"}
    g=Graph();g.add((NODE,RDF.type,S.ReservationOffer))
    s={"txId":Literal(tx),"assetId":Literal(resource+1 if mode=="resource" else resource,datatype=XSD.integer),"customer":Literal("buyer-a"),"beginsAt":Literal("2030-01-01T10:00:00" if mode=="naive-time" else "2030-01-01T10:00:00Z",datatype=XSD.dateTime,normalize=False),"endsBefore":Literal("2030-01-01T12:00:00Z" if mode=="interval" else "2030-01-01T11:00:00Z",datatype=XSD.dateTime,normalize=False),"quotedAmount":Literal("2000.00" if mode=="minor-unit" else "20.00",datatype=XSD.decimal),"quotedCurrency":Literal("USD" if mode=="currency" else "CAD"),"requestedAction":S.TentativeHold if mode=="tentative" else S.CollectEquipment if mode=="pickup-intent" else S.ConfirmReservation,"profileVersion":Literal("seller-rdf-v2" if mode=="unknown-profile" else "seller-rdf-v1")}
    for k,v in s.items():
        if mode=="missing-field" and k=="quotedAmount":continue
        g.add((NODE,S[k],v))
    if mode=="duplicate-field":g.add((NODE,S.quotedAmount,Literal("99.00",datatype=XSD.decimal)))
    return b,"\n".join(sorted(g.serialize(format="nt").strip().splitlines()))+"\n"
def token(c,key,under=False):
    now=int(time.time())
    return jwt.encode({"iss":ISSUER,"aud":RESOURCE,"sub":c["buyer"],"iat":now,"nbf":now,"exp":now+300,"authorization_details":[{"type":DETAIL_TYPE,"locations":[RESOURCE],"actions":["commit","execute"],"identifier":c["transaction"],"terms_sha256":digest(c),"currency":c["currency"],"max_minor":c["price_minor"]-int(under)}]},key,algorithm="EdDSA",headers={"typ":"at+jwt"})
def call(url,path,obj=None):
    at=time.monotonic_ns();q=urllib.request.Request(url+path,method="GET" if obj is None else "POST",data=None if obj is None else canonical(obj),headers={"Content-Type":"application/json"} if obj is not None else {})
    try:
        with urllib.request.urlopen(q,timeout=15) as r:code=r.status;body=json.load(r)
    except urllib.error.HTTPError as e:code=e.code;body=json.load(e)
    return {"path":path,"request":obj,"status":code,"response":body,"invoke_ns":at,"return_ns":time.monotonic_ns()}
def seed(pt,style,tx,res,mode):
    if mode not in ("overlap","adjacent","other-resource"):return
    start="2030-01-01T09:00:00Z" if mode=="adjacent" else "2030-01-01T10:30:00Z";end="2030-01-01T10:00:00Z" if mode=="adjacent" else "2030-01-01T11:30:00Z"
    with connect(pt) as z:z.execute(f"INSERT INTO {style}(tx,resource,slot,contract,grant_hash,receipt_hash,start_iso,end_iso) VALUES (%s,%s,tstzrange(%s,%s,'[)'),'seed','seed','seed',%s,%s)",("seed-"+tx,res+1 if mode=="other-resource" else res,start,end,start,end))
def ledger(pt,style):
    with connect(pt) as z:return [list(r) for r in z.execute(f"SELECT tx,resource,contract,grant_hash,receipt_hash,start_iso,end_iso,active FROM {style} ORDER BY tx")]
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);ap.add_argument("--smoke",action="store_true");a=ap.parse_args()
    os.environ.update({"NO_PROXY":"127.0.0.1,localhost","no_proxy":"127.0.0.1,localhost"})
    mapping=(HERE/"mapping.ttl").read_text();mh=hashlib.sha256(mapping.encode()).hexdigest()
    authority,merchant,scheduler=[Ed25519PrivateKey.generate() for _ in range(3)];start=time.monotonic_ns();groups=[]
    with tempfile.TemporaryDirectory() as td:
        base=Path(td);pt,pg,lg=start_pg(base)
        try:
            with connect(pt) as z:version=z.execute("SELECT version()").fetchone()[0];version=version.decode() if isinstance(version,bytes) else version
            init(pt);kf=base/"scheduler.key";kf.write_bytes(scheduler.private_bytes(Encoding.PEM,PrivateFormat.PKCS8,NoEncryption()));kf.chmod(0o600)
            for style in ("manual","profile"):
                mdb=base/(style+"-merchant.db");buyerdb=base/(style+"-buyer.db")
                with sqlite3.connect(buyerdb) as z:z.execute("CREATE TABLE requests(tx TEXT PRIMARY KEY, payload TEXT)")
                proc=subprocess.Popen([sys.executable,str(ROOT/"infrastructure"/"reservation_resource.py"),"--pgport",str(pt),"--table",style,"--keyfile",str(kf),"--authority",pub(authority),"--merchant",pub(merchant)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
                url="http://127.0.0.1:"+proc.stdout.readline().strip();rows=[];pairs=[]
                try:
                    for rep in range(1 if a.smoke else 3):
                        for idx,mode in enumerate(("equivalent","overlap","pickup-intent","missing-observation") if a.smoke else MODES):
                            tx=f"reservation-{rep}-{mode}";resource=10000+rep*1000+idx*10;b,rdf=fixture(tx,resource,mode);seed(pt,style,tx,resource,mode)
                            with sqlite3.connect(buyerdb) as z:
                                z.execute("INSERT INTO requests VALUES(?,?)",(tx,json.dumps(b)));local=json.loads(z.execute("SELECT payload FROM requests WHERE tx=?",(tx,)).fetchone()[0])
                            m=mapping.replace("skos:exactMatch c:reserve","skos:closeMatch c:reserve") if mode=="tampered-mapping" else mapping
                            n=negotiate(local,rdf,m,mh,HERE/"seller-shape.ttl",style);wire=[];commit=None;g=None;r=None;proof=None
                            if n["state"]!="agreed":assessment={"enforcement":"hold","booking":"not-established","pickup":"not-established","reason":n["reason"]};outcome="semantic-hold"
                            else:
                                c=n["contract"];g=token(c,authority,mode=="over-budget")
                                if mode=="missing-merchant":r=""
                                elif mode=="wrong-receipt":r=merchant_token(c,g,authority)
                                elif mode=="over-budget":commit=merchant_commit(mdb,c,g,pub(authority),merchant);r=merchant_token(c,g,merchant)
                                else:commit=merchant_commit(mdb,c,g,pub(authority),merchant);r=commit["receipt"]
                                req={"contract":c,"grant":g,"receipt":r};w=call(url,"/reserve",req);wire.append(w)
                                if mode=="retry":wire.append(call(url,"/reserve",req))
                                if w["response"]["state"]!="reserved":assessment={"enforcement":"block","booking":"not-established","pickup":"not-established","reason":w["response"]["reason"]};outcome="blocked"
                                else:
                                    outcome="reserved"
                                    if mode!="missing-observation":
                                        ow=call(url,"/booking/"+tx);wire.append(ow);proof=ow["response"]
                                        if mode=="false-pickup":proof=packet({**proof["body"],"kind":"pickup-confirmed"},scheduler)
                                        if mode=="tampered-observation":proof={**proof,"signature":"0"*128}
                                    assessment=observed_ok(c,r,proof,pub(scheduler))
                            rows.append({"style":style,"repeat":rep,"mode":mode,"tx":tx,"buyer":local,"seller_rdf":rdf,"mapping_sha256":hashlib.sha256(m.encode()).hexdigest(),"negotiation":n,"grant":g,"receipt":r,"commitment":commit,"wire":wire,"delivered_proof":proof,"assessment":assessment,"outcome":outcome})
                        if not a.smoke:
                            resource=90000+rep;reqs=[]
                            for k in ("a","b"):
                                tx=f"race-{rep}-{k}";b,rdf=fixture(tx,resource,"equivalent");n=negotiate(b,rdf,mapping,mh,HERE/"seller-shape.ttl",style);assert n["state"]=="agreed";c=n["contract"];g=token(c,authority);r=merchant_commit(mdb,c,g,pub(authority),merchant)["receipt"];reqs.append({"contract":c,"grant":g,"receipt":r})
                            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:w=list(pool.map(lambda req:call(url,"/reserve",req),reqs))
                            pairs.append({"repeat":rep,"requests":reqs,"wire":w})
                    groups.append({"style":style,"rows":rows,"race_pairs":pairs,"scheduler_rows":ledger(pt,style)})
                finally:proc.terminate();proc.wait(timeout=10);proc.stdout.close();proc.stderr.close()
        finally:pg.terminate();pg.wait(timeout=16);lg.close()
    a.output.mkdir();result={"schema":"semantic-reservation-v1","mapping":mapping,"mapping_sha256":mh,"shape":(HERE/"seller-shape.ttl").read_text(),"roles":{"authority":pub(authority),"merchant":pub(merchant),"scheduler":pub(scheduler)},"groups":groups,"runtime":{"os":platform.platform(),"python":platform.python_version(),"postgres":version,"packages":{k:importlib.metadata.version(k) for k in ("rdflib","pyshacl","pgserver","psycopg","rfc8785","PyJWT")},"elapsed_ms":(time.monotonic_ns()-start)//1000000}}
    (a.output/"trace.json").write_text(json.dumps(result,sort_keys=True,separators=(",",":"))+"\n")
    for g in groups:print(g["style"],len(g["rows"]),collections.Counter(x["assessment"]["enforcement"] for x in g["rows"]),len(g["race_pairs"]))
if __name__=="__main__":main()
