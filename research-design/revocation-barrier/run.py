import argparse,collections,concurrent.futures,json,os,platform,sqlite3,subprocess,sys,tempfile,time,threading,socket
from pathlib import Path
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
import pgserver,psycopg
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PublicFormat,PrivateFormat,NoEncryption
from server import canon,digest,signed,valid,post,con
P=Path(__file__).resolve().parent
PLAN=json.loads((P/'PLAN.json').read_text())
def pub(k):return k.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw).hex()
def start_pg(base):
 bins=Path(pgserver.__file__).parent/'pginstall'/'bin';db=base/'pgdata'
 subprocess.run([str(bins/'initdb'),'-D',str(db),'-U','postgres','-A','trust','--no-locale','--encoding=UTF8'],capture_output=True,check=True)
 with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
 log=(base/'pg.log').open('w');p=subprocess.Popen([str(bins/'postgres'),'-D',str(db),'-h','127.0.0.1','-p',str(port),'-k',''],stdout=log,stderr=log)
 for _ in range(200):
  if p.poll()!=None:raise RuntimeError('PG stopped')
  try:
   with con(port) as z:
    version=z.execute('SELECT version()').fetchone()[0]
    z.execute("CREATE TABLE permits(tx text PRIMARY KEY,contract text NOT NULL,grant_digest text NOT NULL,state text NOT NULL CHECK(state IN ('open','consumed','revoked')))")
    z.execute("CREATE TABLE effects(tx text PRIMARY KEY REFERENCES permits(tx),contract text NOT NULL)")
    z.execute("CREATE TABLE events(seq bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,tx text NOT NULL REFERENCES permits(tx),operation text,old_state text,new_state text)")
   return port,p,log,version
  except psycopg.OperationalError:time.sleep(.05)
 raise RuntimeError('PG startup')
def start(base,role,args):
 log=(base/(role+'.log')).open('a');p=subprocess.Popen([sys.executable,str(P/'server.py'),'--role',role,*args],stdout=subprocess.PIPE,stderr=log,text=True)
 url='http://127.0.0.1:'+p.stdout.readline().strip()
 assert url.rsplit(':',1)[-1].isdigit()
 return p,log,url
def stop(pair):
 p,log,_=pair
 if p.poll() is None:p.terminate();p.wait(timeout=10)
 log.close();p.stdout.close()
def run(out):
 keys={r:Ed25519PrivateKey.generate() for r in ('authority','merchant','resource')};public={r:pub(k) for r,k in keys.items()}
 rows=[];proxy_rows=[]
 with tempfile.TemporaryDirectory() as t:
  base=Path(t)
  for r,k in keys.items():
   f=base/(r+'.key');f.write_bytes(k.private_bytes(Encoding.Raw,PrivateFormat.Raw,NoEncryption()));f.chmod(0o600)
  pt,pg,pglog,version=start_pg(base)
  resource=start(base,'resource',['--keyfile',str(base/'resource.key'),'--authority',public['authority'],'--merchant',public['merchant'],'--pgport',str(pt)])
  mode={'fault':'pass'}
  class Proxy(BaseHTTPRequestHandler):
   def log_message(self,*x):pass
   def do_POST(self):
    b=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
    f=mode['fault'];row={'tx':b['tx'],'fault':f,'start_ns':time.monotonic_ns(),'forward':None}
    if f!='drop-before':
     x=post(resource[2]+self.path,b);row['forward']=x
    proxy_rows.append(row);row['end_ns']=time.monotonic_ns()
    if f in ('drop-before','lost-after'):
     self.close_connection=True;self.connection.shutdown(socket.SHUT_RDWR);return
    raw=canon(x['body']);self.send_response(x['status']);self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
  proxy=ThreadingHTTPServer(('127.0.0.1',0),Proxy);threading.Thread(target=proxy.serve_forever,daemon=True).start()
  args=['--keyfile',str(base/'authority.key'),'--resource',public['resource'],'--proxy',f'http://127.0.0.1:{proxy.server_port}','--journal',str(base/'authority.sqlite')]
  authority=start(base,'authority',args)
  try:
   for rep in range(1,PLAN['repeats']+1):
    for case in PLAN['modes']:
     for arm in ('accepted','confirmed'):
      tx=f'{rep}-{case}-{arm}';c={'tx':tx,'service':'equipment-reservation','resource':len(rows)+100,'terms':'one synthetic booking','currency':'CAD','price_minor':2000}
      h=digest(c);g=signed({'kind':'grant','tx':tx,'contract':c},keys['authority']);m=signed({'kind':'merchant-acceptance','tx':tx,'grant_sha256':digest(g),'contract_sha256':h},keys['merchant'])
      payload={'tx':tx,'contract_sha256':h,'grant':g,'merchant':m}
      calls=[];mode['fault']='pass'
      def req(deliver=False):
       return post(authority[2]+'/request',{'tx':tx,'contract_sha256':h,'arm':arm,'deliver':deliver})
      def consume(p=None):return post(resource[2]+'/consume',p or payload)
      def record(name,x):calls.append({'name':name,**x});return x
      record('install',post(resource[2]+'/install',{'grant':g,'merchant':m}))
      assert calls[-1]['body']['state']=='installed'
      # Request-accepted arm receives a local durable enqueue acknowledgment before explicit delivery.
      def revoke():
       if arm=='accepted':record('accept',req(False));return record('delivery',req(True))
       return record('confirmation',req(True))
      if case=='revoke-first':
       revoke();record('consume',consume())
      elif case=='consume-first':
       record('consume',consume());revoke()
      elif case in ('partition-before','response-lost-after-commit','authority-restart-pending'):
       mode['fault']='lost-after' if case=='response-lost-after-commit' else 'drop-before'
       revoke()
       if case=='authority-restart-pending':
        stop(authority);authority=start(base,'authority',args)
       record('consume',consume());mode['fault']='pass';record('reconcile',req(True))
       record('retry-consume',consume())
      elif case=='duplicate-consume':
       record('consume',consume());record('retry-consume',consume());revoke()
      elif case=='wrong-contract':
       record('wrong-contract',consume({**payload,'contract_sha256':'f'*64}));record('consume',consume())
      elif case=='missing-commitment':
       record('missing-commitment',consume({**payload,'merchant':None}));record('consume',consume())
      elif case=='forged-revoke':
       rev=signed({'kind':'revoke','tx':tx,'contract_sha256':h},keys['merchant'])
       record('forged-revoke',post(resource[2]+'/revoke',{'tx':tx,'contract_sha256':h,'revocation':rev}));record('consume',consume())
      elif case=='race':
       if arm=='accepted':record('accept',req(False))
       with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        f=ex.submit(req,True);hnd=ex.submit(consume)
        record('race-revoke',f.result());record('race-consume',hnd.result())
       record('retry-consume',consume())
      with con(pt) as z:
       state=z.execute('SELECT state FROM permits WHERE tx=%s',(tx,)).fetchone()[0]
       effects=z.execute('SELECT tx,contract FROM effects WHERE tx=%s',(tx,)).fetchall()
       history=z.execute('SELECT seq,operation,old_state,new_state FROM events WHERE tx=%s ORDER BY seq',(tx,)).fetchall()
      with sqlite3.connect(base/'authority.sqlite') as z:
       v=z.execute('SELECT contract,arm,request,result FROM outbox WHERE tx=?',(tx,)).fetchone()
      journal=None if not v else {'contract':v[0],'arm':v[1],'request':json.loads(v[2]),'result':json.loads(v[3]) if v[3] else None}
      rows.append({'tx':tx,'repeat':rep,'case':case,'arm':arm,'contract':c,'grant':g,'merchant':m,'calls':calls,'state':state,'effects':effects,'history':history,'journal':journal})
  finally:
   stop(authority);proxy.shutdown();proxy.server_close();stop(resource);pg.terminate();pg.wait(timeout=10);pglog.close()
 out.mkdir(exist_ok=False)
 for n,v in [('rows.json',rows),('proxy.json',proxy_rows),('runtime.json',{'python':sys.version,'platform':platform.platform(),'postgres':version,'keys':public,'packages':{k:__import__('importlib.metadata',fromlist=['version']).version(k) for k in ('cryptography','rfc8785','pgserver','psycopg')}})]:
  (out/n).write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
 print('executed',len(rows),'cases')
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('out',type=Path);run(a.parse_args().out)
