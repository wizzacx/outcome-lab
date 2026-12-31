"""Synthetic local merchant and downstream operation; public fixture authentication."""
import sqlite3, sys, json, hashlib, hmac, os
from pathlib import Path
def canonical(x): return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True)
def digest(x): return hashlib.sha256(canonical(x).encode()).hexdigest()
def tag(role,x): return hmac.new(("public-fixture-tag-"+role).encode(),canonical(x).encode(),"sha256").hexdigest()
def signed(role,x): return {"body":x,"tag":tag(role,x)}
def valid(role,p):
    return isinstance(p,dict) and set(p)=={"body","tag"} and isinstance(p["tag"],str) and hmac.compare_digest(tag(role,p["body"]),p["tag"])
def open_ledgers(folder):
    m=sqlite3.connect(folder/"merchant.db");s=sqlite3.connect(folder/"sink.db")
    m.execute("CREATE TABLE IF NOT EXISTS tx (id TEXT PRIMARY KEY, terms TEXT NOT NULL, expiry INTEGER NOT NULL, revoked INTEGER NOT NULL DEFAULT 0, cooperative INTEGER NOT NULL, state TEXT NOT NULL, attempts INTEGER NOT NULL DEFAULT 0, receipt TEXT)")
    s.execute("CREATE TABLE IF NOT EXISTS effects (effect_id TEXT PRIMARY KEY, tx TEXT NOT NULL, terms TEXT NOT NULL)")
    m.commit();s.commit();return m,s
def commit(m,p):
    a=p["auth"];terms=p["terms"];tx=p["tx"];finger=digest(terms)
    if not valid("client",a) or a["body"]!={"tx":tx,"terms":finger,"expiry":p["expiry"]} or p["now"]>=p["expiry"]:
        return {"status":"denied"}
    old=m.execute("SELECT terms,expiry,cooperative FROM tx WHERE id=?",(tx,)).fetchone()
    if old:return {"status":"existing" if old==(finger,p["expiry"],int(p["cooperative"])) else "conflict"}
    m.execute("INSERT INTO tx(id,terms,expiry,cooperative,state) VALUES(?,?,?,?,?)",(tx,finger,p["expiry"],int(p["cooperative"]),"accepted"));m.commit();return {"status":"accepted"}
def execute(m,s,p,policy):
    tx=p["tx"];r=m.execute("SELECT terms,expiry,revoked,cooperative,state,attempts,receipt FROM tx WHERE id=?",(tx,)).fetchone()
    if not r:return {"status":"denied"}
    terms,expiry,revoked,cooperative,state,attempts,receipt=r
    if state=="completed":return {"status":"cached","receipt":json.loads(receipt)}
    if state=="blocked":return {"status":"blocked"}
    if state=="uncertain":return {"status":"unknown"}
    if revoked or p["now"]>=expiry:
        new="uncertain" if state=="started" else "blocked"
        m.execute("UPDATE tx SET state=? WHERE id=?",(new,tx));m.commit()
        return {"status":"unknown" if new=="uncertain" else "blocked"}
    candidate=policy=="bound-idempotent-sink"
    if candidate and state=="started" and not cooperative:
        m.execute("UPDATE tx SET state='uncertain' WHERE id=?",(tx,));m.commit();return {"status":"unknown"}
    attempts+=1
    m.execute("UPDATE tx SET state='started',attempts=? WHERE id=?",(attempts,tx));m.commit()
    if p["failure"]=="before":os._exit(71)
    key=digest({"tx":tx,"terms":terms}) if candidate and cooperative else digest({"tx":tx,"attempt":attempts,"terms":terms})
    # Sink atomically commits the effect under this key. The baseline uses fresh IDs for retries.
    s.execute("INSERT OR IGNORE INTO effects VALUES(?,?,?)",(key,tx,terms));s.commit()
    if s.execute("SELECT tx,terms FROM effects WHERE effect_id=?",(key,)).fetchone()!=(tx,terms):raise ValueError("sink key conflict")
    if p["failure"]=="after":os._exit(72)
    rec=signed("merchant",{"tx":tx,"terms":terms,"effect":key,"claim":"complete"})
    m.execute("UPDATE tx SET state='completed',receipt=? WHERE id=?",(canonical(rec),tx));m.commit()
    return {"status":"completed","receipt":rec}
def verify(m,p):
    tx=p["tx"];r=m.execute("SELECT terms,state,receipt FROM tx WHERE id=?",(tx,)).fetchone()
    if not r:return {"decision":"reject"}
    terms,state,rec=r
    if state=="blocked":return {"decision":"reject"}
    if state!="completed" or not rec:return {"decision":"defer"}
    rc=json.loads(rec)
    if not valid("merchant",rc) or rc["body"]["tx"]!=tx or rc["body"]["terms"]!=terms:return {"decision":"defer"}
    vals=[]
    for ob in p["observations"]:
        if not valid("observer",ob):continue
        b=ob["body"]
        if b["tx"]==tx and b["terms"]==terms:vals.append(b["assertion"])
    # Observation says whether the desired result exists, not whether a duplicate effect exists.
    return {"decision":"approve" if vals and set(vals)=={"met"} else "defer"}
def main():
    folder=Path(sys.argv[1]);policy=sys.argv[2];op=sys.argv[3];p=json.loads(sys.stdin.read())
    m,s=open_ledgers(folder)
    if op=="commit":r=commit(m,p)
    elif op=="execute":r=execute(m,s,p,policy)
    elif op=="revoke":
        m.execute("UPDATE tx SET revoked=1 WHERE id=?",(p["tx"],));m.commit();r={"status":"revoked"}
    elif op=="verify":r=verify(m,p)
    else:raise ValueError(op)
    print(canonical(r));m.close();s.close()
if __name__=="__main__":main()
