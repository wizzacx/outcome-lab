"""Local sandbox authority/resource HTTP service. Distinct stores and process keys."""
import argparse,base64,json,sqlite3,hashlib,time,urllib.request,urllib.error
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from pathlib import Path
import psycopg,rfc8785
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey,Ed25519PublicKey
def canon(b):return rfc8785.dumps(b)
def digest(b):return hashlib.sha256(canon(b)).hexdigest()
def signed(b,key):return {'body':b,'signature':key.sign(canon(b)).hex()}
def valid(x,pub):
 try:
  Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub)).verify(bytes.fromhex(x['signature']),canon(x['body']));return True
 except Exception:return False
def post(url,payload,timeout=2):
 start=time.monotonic_ns()
 try:
  with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(urllib.request.Request(url,data=canon(payload),headers={'Content-Type':'application/json'}),timeout=timeout) as r:
   return {'status':r.status,'body':json.load(r),'start_ns':start,'end_ns':time.monotonic_ns()}
 except (OSError,urllib.error.URLError) as e:return {'status':None,'error':type(e).__name__,'start_ns':start,'end_ns':time.monotonic_ns()}
def con(pt):return psycopg.connect(host='127.0.0.1',port=pt,user='postgres',dbname='postgres')
def resource(a,key,path,p):
 if path=='/install':
  g,m=p.get('grant'),p.get('merchant')
  if not valid(g,a.authority) or not valid(m,a.merchant):return {'state':'blocked','reason':'invalid-acceptance'}
  b=g['body'];c=b.get('contract')
  if m['body']!={'kind':'merchant-acceptance','tx':b['tx'],'grant_sha256':digest(g),'contract_sha256':digest(c)} or b.get('kind')!='grant' or c.get('tx')!=b['tx']:return {'state':'blocked','reason':'binding'}
  with con(a.pgport) as z:
   z.execute("INSERT INTO permits VALUES(%s,%s,%s,'open') ON CONFLICT DO NOTHING",(b['tx'],digest(c),digest(g)))
   row=z.execute("SELECT contract,grant_digest,state FROM permits WHERE tx=%s",(b['tx'],)).fetchone()
   if row[:2]!=(digest(c),digest(g)):return {'state':'blocked','reason':'conflict'}
  return {'state':'installed'}
 if path not in ('/consume','/revoke'):return {'state':'blocked','reason':'route'}
 g=p.get('grant');m=p.get('merchant');tx=p.get('tx');h=p.get('contract_sha256')
 if path=='/consume':
  if not valid(g,a.authority) or not valid(m,a.merchant):return {'state':'blocked','reason':'invalid-acceptance'}
  b=g['body']
  if b.get('kind')!='grant' or b.get('tx')!=tx or digest(b['contract'])!=h or m['body']!={'kind':'merchant-acceptance','tx':tx,'grant_sha256':digest(g),'contract_sha256':h}:return {'state':'blocked','reason':'binding'}
 else:
  rev=p.get('revocation')
  if not valid(rev,a.authority) or rev['body']!={'kind':'revoke','tx':tx,'contract_sha256':h}:return {'state':'blocked','reason':'invalid-revocation'}
 with con(a.pgport) as z:
  row=z.execute("SELECT contract,grant_digest,state FROM permits WHERE tx=%s FOR UPDATE",(tx,)).fetchone()
  if not row or row[0]!=h or (path=='/consume' and row[1]!=digest(g)):return {'state':'blocked','reason':'binding'}
  old=row[2];new=old;transition=None
  if old=='open':
   new='consumed' if path=='/consume' else 'revoked'
   z.execute("UPDATE permits SET state=%s WHERE tx=%s",(new,tx))
   if new=='consumed':z.execute("INSERT INTO effects VALUES(%s,%s)",(tx,h))
   transition=z.execute("INSERT INTO events(tx,operation,old_state,new_state) VALUES(%s,%s,%s,%s) RETURNING seq",(tx,path,old,new)).fetchone()[0]
  elif old=='consumed' and path=='/consume':pass
  z.commit()
  return signed({'kind':'resource-state','tx':tx,'contract_sha256':h,'state':new,'operation':path,'transition_seq':transition,'result':('consumed' if path=='/consume' else 'already-consumed') if new=='consumed' else ('blocked' if path=='/consume' else 'revoked')},key)
def authority(a,key,path,p):
 if path!='/request':return {'state':'blocked','reason':'route'}
 tx=p['tx'];h=p['contract_sha256'];arm=p['arm']
 if arm not in ('accepted','confirmed'):return {'state':'blocked'}
 rev=signed({'kind':'revoke','tx':tx,'contract_sha256':h},key)
 with sqlite3.connect(a.journal,timeout=5) as z:
  z.execute("CREATE TABLE IF NOT EXISTS outbox(tx TEXT PRIMARY KEY,contract TEXT,arm TEXT,request TEXT,result TEXT)")
  z.execute("BEGIN IMMEDIATE")
  old=z.execute("SELECT contract,arm,request,result FROM outbox WHERE tx=?",(tx,)).fetchone()
  if old:
   if old[:2]!=(h,arm):return {'state':'blocked','reason':'conflict'}
   if old[3]:return json.loads(old[3])
   rev=json.loads(old[2])
  else:z.execute("INSERT INTO outbox VALUES(?,?,?,?,NULL)",(tx,h,arm,json.dumps(rev)))
 # SQLite context committed before any network send.
 local_ack_ns=time.monotonic_ns()
 if arm=='accepted' and not p.get('deliver',False):
  return {'state':'request-accepted','tx':tx,'local_ack_ns':local_ack_ns,'remote':None}
 net=post(a.proxy+'/revoke',{'tx':tx,'contract_sha256':h,'revocation':rev})
 ack={'state':'unresolved','tx':tx,'local_ack_ns':local_ack_ns,'remote':net}
 if net['status']==200 and valid(net['body'],a.resource):
  b=net['body']['body']
  if b.get('kind')=='resource-state' and b.get('tx')==tx and b.get('contract_sha256')==h and b.get('operation')=='/revoke' and b.get('result') in ('revoked','already-consumed'):
   ack['state']='effective-revoked' if b['result']=='revoked' else 'already-consumed'
   with sqlite3.connect(a.journal,timeout=5) as z:z.execute("UPDATE outbox SET result=? WHERE tx=?",(json.dumps(ack),tx))
 return ack
def main():
 p=argparse.ArgumentParser()
 for k in ('role','keyfile','authority','merchant','resource','proxy','journal'):p.add_argument('--'+k)
 p.add_argument('--pgport',type=int);p.add_argument('--port',type=int,default=0)
 a=p.parse_args();key=Ed25519PrivateKey.from_private_bytes(Path(a.keyfile).read_bytes())
 class H(BaseHTTPRequestHandler):
  def log_message(self,*x):pass
  def do_POST(self):
   try:
    body=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
    result=resource(a,key,self.path,body) if a.role=='resource' else authority(a,key,self.path,body)
    raw=canon(result);self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
   except (ValueError,KeyError,TypeError):
    self.send_error(400)
 s=ThreadingHTTPServer(('127.0.0.1',a.port),H);print(s.server_port,flush=True);s.serve_forever()
if __name__=='__main__':main()
