"""Recompute dispositions and re-appraise exported, public-only evidence.
Independent process; shared reference verifier, not an independent organization.
"""
import argparse,collections,datetime as dt,json,subprocess,sys,tempfile
from pathlib import Path
from lxml import etree
from in_toto.models.metadata import Envelope
import handoff as x
h=x.h;HERE=Path(__file__).resolve().parent;CLI=HERE/'handoff.py';PLAN=json.loads((HERE/'PLAN.json').read_text())
def wr(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def audit(a):
    rows=json.loads((a.result/'rows.json').read_text());trace=json.loads((a.result/'trace.json').read_text())
    keys={(v,arm,case) for v in PLAN['variants'] for arm in PLAN['arms'] for case in PLAN['cases']}
    assert len(rows)==len(trace)==len(keys) and {(r['variant'],r['arm'],r['case']) for r in rows}==keys
    xs=h.schemas(a.schemas);stats={arm:collections.Counter() for arm in PLAN['arms']};contr={};replays=[]
    hold_reason={'ambiguous-buyer':'ambiguous asset mapping','missing-merchant':'missing asset mapping','invalid-time':'invalid or timezone-ambiguous instant','window-mismatch':'semantic agreement not reached','stale-mapping':'unsupported source schema or role'}
    for row,t in zip(rows,trace):
        assert row=={k:t[k] for k in row};v,arm,case=[row[k] for k in ('variant','arm','case')]
        expected=PLAN['cases'][case];counts=stats[arm];f=t['evidence'];calls=t['calls']
        assert all('PRIVATE KEY' not in value and '.key.' not in name for name,value in f.items())
        assert row['expected']==expected
        counts['cases']+=1;counts['correct']+=row['outcome']==expected;counts['false_confirmations']+=row['outcome']=='confirmed' and expected!='confirmed';counts['outcome:'+row['outcome']]+=1
        with tempfile.TemporaryDirectory() as d:
          p=Path(d)
          for n,text in f.items():
            parts=n.split('/');assert len(parts)==2 and all(q not in ('.','..','') for q in parts)
            path=p.joinpath(*parts);path.parent.mkdir(exist_ok=True);path.write_text(text)
          b=h.identity(p/'buyerpub','buyer',t['buyer_pin']);m=h.identity(p/'merchantpub','merchant',t['merchant_pin'])
          assert b['tls_sha256']!=m['tls_sha256'] and len({h.key(b,'owner').keyid,h.key(b,'witness').keyid,h.key(m,'merchant').keyid})==3
          if expected=='held':
            assert not row['signed_request'] and not row['signed_acceptance'] and not t['server_log']
            assert any(z['exit']==4 and z['result'].get('reason')==hold_reason[case] for z in calls)
            counts['pre-sign_holds']+=1;continue
          assert row['signed_request'] and (p/'request/layout.json').is_file()
          c,l=h.layout_checked(p/'request',b,m,xs)
          for role in ('buyer','merchant'):
            assert c['catalog_sha256'][role]==x.digest(t['sources'][role])
          assert c['crosswalk_sha256']==x.digest(t['sources']['crosswalk'])
          # Independent fixture oracle: exact common asset and UTC window (no
          # manual/profile mapping function used here for the expected value).
          day='01' if v=='A' else '02';start='16' if case=='term-revision' else '14';end='17' if case=='term-revision' else '15'
          assert {k:c[k] for k in x.SEMANTIC}=={'asset':'urn:oc:asset:'+('compressor-7' if v=='A' else 'lift-2'),'start':f'2030-06-{day}T{start}:00:00Z','end':f'2030-06-{day}T{end}:00:00Z','interval':'[start,end)'}
          assert xs['Order'].validate(h.safe_xml(p/'request/order.xml'));counts['valid_xml']+=1
          prior_req=p/'prior_request';prior_res=p/'prior_response';past=None
          if prior_req.exists():
              folder=p/'parent';folder.mkdir();h.copy(prior_req,folder,x.M+['layout.json']);h.copy(prior_res,folder,x.P+[h.linkname('merchant',h.key(m,'merchant'))]);past,_,_=h.acceptance_checked(folder,b,m,xs)
          if case=='wrong-parent':
              assert past is not None and row['outcome']=='trust-refused' and not row['signed_acceptance'] and not t['server_log']
              try:x.check_parent(c,past)
              except ValueError:counts['signed_wrong_parent_refusals']+=1
              else:raise AssertionError('wrong parent accepted')
              continue
          x.check_parent(c,past)
          if case in ('schema-revision','term-revision'):
              assert past is not None and c['previous']==x.digest(contr[v,arm,'initial' if case=='schema-revision' else 'schema-revision'])
              if case=='schema-revision':
                  assert all(c[k]==past[k] for k in x.SEMANTIC) and c['catalog_sha256']!=past['catalog_sha256']
                  counts['schema_revisions']+=1
              else:
                  assert c['asset']==past['asset'] and c['start']!=past['start'] and c['end']!=past['end'];counts['term_revisions']+=1
          contr[v,arm,case]=c
          folder=p/'current';folder.mkdir();h.copy(p/'request',folder,x.M+['layout.json']);h.copy(p/'response',folder,x.P+[h.linkname('merchant',h.key(m,'merchant'))])
          _,_,claim=h.acceptance_checked(folder,b,m,xs);counts['valid_xml']+=1
          opts=['--buyer',p/'buyerpub','--merchant',p/'merchantpub','--buyer-pin',t['buyer_pin'],'--merchant-pin',t['merchant_pin'],'--schemas',a.schemas,'--request',p/'request','--response',p/'response']
          if past is not None:opts+=['--prior-request',prior_req,'--prior-response',prior_res]
          if (p/'observed').exists():
              h.copy(p/'observed',folder,x.W+[h.linkname('witness',h.key(b,'witness'))])
              obs=h.j(folder/'observation.json');raw=h.read(folder/'received.json');server=t['server_log'][-1]
              assert len(t['server_log'])==2 and obs['transport']=='mtls' and obs['tls_version']=='TLSv1.3' and obs['peer_cert_sha256']==m['tls_sha256'] and server['client_cert_sha256']==b['tls_sha256']
              assert row['http_status']==server['http_status']==obs['status'] and obs['sha256']==h.sha(raw)
              e=Envelope.from_dict(h.j(folder/h.linkname('witness',h.key(b,'witness'))));x.verify_current(e,h.key(b,'witness'),folder,x.M+x.P,x.W)
              x.in_toto_verify(l,{h.key(b,'owner').keyid:h.pub(h.key(b,'owner'))},link_dir_path=str(folder),persist_inspection_links=False)
              assert xs['ReceiptAdvice'].validate(h.safe_xml(folder/'receipt.xml'));counts['valid_xml']+=1
              if obs['status']==200:
                assert server['artifact_sha256']==claim['artifact_sha256']==h.sha(raw);counts['http_200']+=1
                actual=json.loads(raw)
                if case=='signed-wrong-window':
                    assert actual['reservation']['start']!=c['start'] and row['outcome']=='invalid';counts['signed_wrong_window_refusals']+=1
                else:assert actual==x.artifact(c)
              else:assert case=='missing-delivery' and obs['status']==404 and raw==b'null';counts['http_404']+=1
              opts+=['--observed',p/'observed']
          else:assert case=='provider-only' and row['outcome']=='unknown'
          # Fresh verifier only sees the public documents, not source or role key stores.
          q=subprocess.run([sys.executable,str(CLI),'verify',*map(str,opts)],capture_output=True,text=True,timeout=30)
          assert q.returncode==0,(case,q.returncode);result=json.loads(q.stdout.strip().splitlines()[-1])['outcome'];assert result==row['outcome']
          replays.append({'variant':v,'arm':arm,'case':case,'outcome':result});counts['public_replays']+=1
    for v in PLAN['variants']:
        for case in ('initial','schema-revision','term-revision'):
            a1=contr[v,'manual',case];a2=contr[v,'compiled',case]
            assert all(a1[k]==a2[k] for k in x.SEMANTIC+('catalog_sha256','crosswalk_sha256'))
    metrics={'cases':len(rows),'arms':{arm:dict(counts) for arm,counts in stats.items()},'same_semantic_revisions':len(PLAN['variants'])*3,'public_replays':len(replays)}
    wr(a.result/'metrics.json',metrics);wr(a.result/'public-replay.json',replays)
    print(json.dumps(metrics,indent=2,sort_keys=True))
    assert all(r['outcome']==r['expected'] for r in rows), 'one or more dispositions differed; recorded evidence retained'
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('result',type=Path);p.add_argument('--schemas',type=Path,required=True);audit(p.parse_args())
