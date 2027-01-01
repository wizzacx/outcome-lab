"""Shared external activities and competent durable SQLite reference.
No bearer token in queue/Temporal arguments, result or public event logs.
"""
import argparse,asyncio,json,os,sqlite3,sys,time
from pathlib import Path
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from authority_effect import CLIENT,canon,digest,valid,signed,post,http,th
def db(p):return sqlite3.connect(p,timeout=5)
def store_vault(conf,tx,contract,grant,merchant,token,mode):
    h=digest(contract);key=Path(conf['vault_key']).read_bytes()
    assert valid(grant,conf['authority_pub']) and valid(merchant,conf['merchant_pub'])
    assert grant['body']['contract']==contract and grant['body']['token_sha256']==th(token) and merchant['body']=={'kind':'merchant-acceptance','tx':tx,'contract_sha256':h,'grant_sha256':digest(grant)}
    with db(conf['vault']) as z:
        z.execute('CREATE TABLE IF NOT EXISTS vault(tx TEXT PRIMARY KEY,contract TEXT NOT NULL,grant TEXT NOT NULL,merchant TEXT NOT NULL,cipher BLOB NOT NULL,mode TEXT NOT NULL)')
        z.execute('INSERT INTO vault VALUES(?,?,?,?,?,?)',(tx,json.dumps(contract),json.dumps(grant),json.dumps(merchant),Fernet(key).encrypt(token.encode()),mode))
    return {'tx':tx,'contract_sha256':h}
def retrieve(conf,request):
    with db(conf['vault']) as z:v=z.execute('SELECT contract,grant,merchant,cipher,mode FROM vault WHERE tx=?',(request['tx'],)).fetchone()
    if not v:raise ValueError('vault reference missing')
    c,g,m=map(json.loads,v[:3]);t=Fernet(Path(conf['vault_key']).read_bytes()).decrypt(v[3]).decode()
    assert digest(c)==request['contract_sha256'] and c['tx']==request['tx'] and valid(g,conf['authority_pub']) and valid(m,conf['merchant_pub'])
    assert g['body']['contract']==c and g['body']['token_sha256']==th(t) and m['body']=={'kind':'merchant-acceptance','tx':c['tx'],'contract_sha256':digest(c),'grant_sha256':digest(g)}
    return c,t,v[4]
def event(conf,request,name,**fields):
    with open(conf['events'],'a') as f:
        f.write(json.dumps({'tx':request['tx'],'name':name,'ns':time.monotonic_ns(),**fields},sort_keys=True)+'\n');f.flush();os.fsync(f.fileno())
def crash_once(conf,request,mode,point):
    if mode!=point:return
    with db(conf['faults']) as z:
        z.execute('CREATE TABLE IF NOT EXISTS fault(tx TEXT PRIMARY KEY,point TEXT NOT NULL)')
        x=z.execute('INSERT INTO fault VALUES(?,?) ON CONFLICT DO NOTHING RETURNING tx',(request['tx'],point)).fetchone()
    if x:
        event(conf,request,'worker-exit',point=point)
        os._exit(77)
def issuer(conf,request):
    c,t,mode=retrieve(conf,request)
    crash_once(conf,request,mode,'crash-before-issuer')
    status,_=http(conf['hydra_public']+'/oauth2/revoke',{'token':t,'token_type_hint':'access_token'},CLIENT+':'+Path(conf['secret']).read_text())
    event(conf,request,'issuer-response',status=status,token_sha256=th(t))
    if status!=200:raise RuntimeError('issuer unavailable')
    crash_once(conf,request,mode,'crash-after-issuer')
    return {'issuer_status':status,'token_sha256':th(t)}
def resource(conf,request):
    c,t,mode=retrieve(conf,request)
    rev=signed({'kind':'revoke','tx':request['tx'],'contract_sha256':request['contract_sha256']},Ed25519PrivateKey.from_private_bytes(Path(conf['authority_key']).read_bytes()))
    response=post(conf['proxy']+'/revoke',{**request,'revocation':rev})
    event(conf,request,'resource-response',response=response,revocation=rev)
    if response['status']!=200:raise RuntimeError('resource ack unavailable')
    b=response['body']
    if not valid(b,conf['resource_pub']) or b['body'].get('tx')!=request['tx'] or b['body'].get('contract_sha256')!=request['contract_sha256'] or b['body'].get('operation')!='/revoke' or b['body'].get('result') not in ('revoked','already-consumed'):raise RuntimeError('unverified resource response')
    crash_once(conf,request,mode,'crash-after-resource')
    return b
def enqueue(conf,request):
    with db(conf['queue']) as z:
        z.execute('CREATE TABLE IF NOT EXISTS intents(tx TEXT PRIMARY KEY,contract TEXT NOT NULL,phase TEXT NOT NULL,receipt TEXT)')
        z.execute('INSERT INTO intents VALUES(?,?,\'pending\',NULL) ON CONFLICT DO NOTHING',(request['tx'],request['contract_sha256']))
        row=z.execute('SELECT contract,phase FROM intents WHERE tx=?',(request['tx'],)).fetchone()
        if row[0]!=request['contract_sha256']:raise ValueError('conflicting durable intent')
    return row[1]
def checkpoint(conf,request,phase,result=None):
    with db(conf['queue']) as z:z.execute('UPDATE intents SET phase=?,receipt=? WHERE tx=? AND contract=?',(phase,json.dumps(result) if result else None,request['tx'],request['contract_sha256']))
def sqlite_worker(conf,tx):
    with db(conf['queue']) as z:
        z.execute('CREATE TABLE IF NOT EXISTS intents(tx TEXT PRIMARY KEY,contract TEXT NOT NULL,phase TEXT NOT NULL,receipt TEXT)')
        row=z.execute('SELECT contract,phase,receipt FROM intents WHERE tx=?',(tx,)).fetchone()
    if not row:return
    req={'tx':tx,'contract_sha256':row[0]}
    if row[1]=='complete':return
    for attempt in range(5):
        try:
            if row[1]=='pending':
                issuer(conf,req);checkpoint(conf,req,'issuer-done');row=(row[0],'issuer-done',None)
            r=resource(conf,req);checkpoint(conf,req,'complete',r);return
        except RuntimeError:
            time.sleep(.15)
    raise RuntimeError('retry limit exhausted')
def legacy_worker(conf,tx):
    with db(conf['vault']) as z:c=json.loads(z.execute('SELECT contract FROM vault WHERE tx=?',(tx,)).fetchone()[0])
    req={'tx':tx,'contract_sha256':digest(c)}
    issuer(conf,req) # actual worker exits here, before legacy queue enqueue
    enqueue(conf,req);checkpoint(conf,req,'issuer-done');sqlite_worker(conf,tx)
async def temporal_worker(conf):
    from temporalio.client import Client
    from temporalio.worker import Worker
    from temporalio import activity
    from concurrent.futures import ThreadPoolExecutor
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'research-design/durable-revocation-workflow'))
    from workflow import Revocation
    @activity.defn(name='issuer_revoke')
    def ia(req:dict)->dict:return issuer(conf,req)
    @activity.defn(name='resource_revoke')
    def ra(req:dict)->dict:return resource(conf,req)
    client=await Client.connect(conf['temporal_addr'],identity='outcome-lab-worker')
    with ThreadPoolExecutor(max_workers=4) as executor:
        async with Worker(client,task_queue=conf['task_queue'],workflows=[Revocation],activities=[ia,ra],activity_executor=executor):
            print('ready',flush=True)
            await asyncio.Event().wait()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=('sqlite','temporal','legacy'));p.add_argument('config',type=Path);p.add_argument('--tx');a=p.parse_args();conf=json.loads(a.config.read_text())
    if a.mode=='temporal':asyncio.run(temporal_worker(conf))
    elif a.mode=='sqlite':sqlite_worker(conf,a.tx)
    else:legacy_worker(conf,a.tx)
