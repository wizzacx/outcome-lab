#!/usr/bin/env python3
"""Recompute manuscript tables from both archived runs; optionally typeset."""
import argparse
import json
from pathlib import Path
import statistics
import subprocess
import tempfile

D=Path(__file__).resolve().parent
ROOT=D.parents[1]

def runs(name):
    src=ROOT/'research-design'/name
    return [json.loads((src/p/'metrics.json').read_text()) for p in ('results','results-repeat')]

def total(data, arm, key):
    return sum(r['arms'][arm][key] for r in data)

def count(data, arm, key):
    return sum(r['arms'][arm]['counts'][key] for r in data)

def ratio(data, arm, num, den):
    return f"{total(data,arm,num)}/{total(data,arm,den)}"

def table(headers, rows):
    return '\n'.join(['| '+' | '.join(headers)+' |', '| '+' | '.join(['---']+['---:']*(len(headers)-1))+' |']+
                     ['| '+' | '.join(map(str,row))+' |' for row in rows])

def render():
    service=runs('service-evidence')
    mapping=runs('held-out-vocab')
    authority=runs('authority-effect-integration')
    status=runs('token-status-list')
    private=runs('selective-evidence')
    for pair in [service,mapping,authority,status,private]:
        assert pair[0]==pair[1], "archived repeated metrics differ"
    mc=('manual','compiled')
    sl=('direct','live-list','fetch-ttl','iat-ttl')
    pe=('full','projected','sd')
    assert ratio(service,'manual','correct','decisions')=='96/96'
    assert ratio(mapping,'manual','correct','cases')=='48/48'
    assert total(authority,'lease','post_oauth_revoke_effects')==8
    assert total(status,'iat-ttl','allowed_when_revoked')==2
    st=table(['Experiment / outcome','Manual','Compiled / pointer'],[
        ['Service: correct decisions',*[ratio(service,a,'correct','decisions') for a in mc]],
        ['Service: confirmed',*[count(service,a,'confirmed') for a in mc]],
        ['Service: invalid',*[count(service,a,'invalid') for a in mc]],
        ['Service: unknown / not observed',*[f"{count(service,a,'unknown')} / {count(service,a,'not-observed')}" for a in mc]],
        ['Service: not due / canceled',*[f"{count(service,a,'not-due')} / {count(service,a,'canceled')}" for a in mc]],
        ['Service: false confirmation',*[total(service,a,'false_confirmations') for a in mc]],
        ['Mapping: correct decisions',*[ratio(mapping,a,'correct','cases') for a in mc]],
        ['Mapping: confirmed',*[total(mapping,a,'outcome:confirmed') for a in mc]],
        ['Mapping: held before signing',*[total(mapping,a,'pre-sign_holds') for a in mc]],
        ['Mapping: wrong parent / window',*[f"{total(mapping,a,'signed_wrong_parent_refusals')} / {total(mapping,a,'signed_wrong_window_refusals')}" for a in mc]],
        ['Mapping: unknown / not observed',*[f"{total(mapping,a,'outcome:unknown')} / {total(mapping,a,'outcome:not-observed')}" for a in mc]],
        ['Mapping: false confirmation',*[total(mapping,a,'false_confirmations') for a in mc]],
    ])
    au=table(['Resource effect metric','Live','Lease'],[[label,*[total(authority,a,key) for a in ('live','lease')]] for label,key in [
        ('Cases','cases'),('Durable effects','effects'),('Effects after issuer revocation','post_oauth_revoke_effects'),('Effects during issuer outage','outage_effects'),('Outage unresolved','outage_unresolved'),('Effective revocation before consumption','confirmed_before_consume'),('Fault reconciled','fault_reconciled'),('Short lease expiry denied','short_lease_expiry_denied'),('JWT expiry denied','actual_token_expiry_denied')]]+
        [['Effects after effective revocation (both arms)',sum(r['after_effective_revoke_effects'] for r in authority),'combined'],['Duplicates (both arms)',sum(r['duplicate_effects'] for r in authority),'combined']])
    sm=table(['Disposition','Direct','Live list','Fetch TTL','Issued TTL'],[
        ['Planned decisions',*[ratio(status,a,'correct','decisions') for a in sl]],
        *[[label,*[total(status,a,key) for a in sl]] for label,key in [('Stale revoked allows','allowed_when_revoked'),('Holds','holds'),('Precheck rejects','precheck_rejects'),('Final HTTP requests','final_requests')]]])
    sw=table(['Workload measure','Direct','Live list','Fetch TTL','Issued TTL'],[[label,*[status[0]['batch'][a][key] for a in sl]] for label,key in [
        ('Checks','decisions'),('Allows','allows'),('HTTP requests','requests'),('Response body bytes','body_bytes'),('Individual IDs visible','unique_credential_ids_visible')]])
    pt=table(['Decision or measure','Full','Projected','SD-JWT'],[
        ['Correct decisions',*[ratio(private,a,'correct','cases') for a in pe]],
        *[[label,*[sum(r['arms'][a]['dispositions'][key] for r in private) for a in pe]] for label,key in [('Confirmed','confirmed'),('Held','held'),('Invalid','invalid'),('Rejected','rejected')]],
        ['False confirmations',*[total(private,a,'false_confirmations') for a in pe]],
        ['Plaintext business claims',*[private[0]['arms'][a]['valid_business_claims'][0] for a in pe]],
        ['Median valid compact bytes',*[statistics.median([v for r in private for v in r['arms'][a]['valid_wire_bytes']]) for a in pe]],
    ])
    out=(D/'manuscript.template.md').read_text()
    for key,value in [('SERVICE_TABLE',st),('AUTHORITY_TABLE',au),('STATUS_MATRIX',sm),('STATUS_WORKLOAD',sw),('PRIVACY_TABLE',pt)]:
        out=out.replace('{{'+key+'}}',value)
    return out

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--check',action='store_true')
    p.add_argument('--pdf',action='store_true')
    args=p.parse_args()
    md=D/'outcome-commons-manuscript.md'
    rendered=render()
    if args.check:
        assert md.read_text()==rendered,'manuscript differs from generated source'
        print('Manuscript matches archived metrics.')
    else:
        md.write_text(rendered)
    if args.pdf:
        from weasyprint import HTML, CSS
        with tempfile.TemporaryDirectory() as tmp:
            t=Path(tmp)
            # Use the embedded local diagram, not a remotely fetched image. All
            # evidence links in the PDF target the public repository paths.
            text=rendered.replace('](../../', '](https://github.com/wizzacx/outcome-lab/blob/main/')
            inp=t/'manuscript.md'
            inp.write_text(text)
            html=subprocess.check_output(['pandoc',str(inp),'--from=markdown','--to=html5',
                                          '--standalone','--metadata=lang:en'],text=True)
            css=CSS(string='''@page { size: A4; margin: 19mm 20mm 20mm;
              @top-left { content: "OUTCOME COMMONS  /  REPOSITORY MANUSCRIPT"; font: 8pt sans-serif; color: #46635c; }
              @bottom-right { content: counter(page) " / " counter(pages); font: 9pt sans-serif; color: #46635c; } }
              body {max-width:none; margin:0; padding:0; font: 10pt Georgia, "DejaVu Serif", serif; color:#172823; line-height:1.5;}
              header {text-align:left; border-bottom:2px solid #195841; margin:0 0 12pt; padding:0 0 12pt;}
              h1.title {font: bold 23pt/1.15 "DejaVu Sans",sans-serif; text-align:left; color: #172823; margin:6pt 0;}
              .author,.date {font:9pt sans-serif; color:#526a60; margin:5pt 0;}
              h2 {font: bold 15pt/1.15 "DejaVu Sans",sans-serif; color:#195841; margin:17pt 0 8pt; break-after:avoid;}
              h3 {font: bold 11pt sans-serif; color:#195841; margin:13pt 0 7pt; break-after:avoid;}
              p {margin:0 0 8pt; orphans:3; widows:3;}
              a {color:#195841; text-decoration:underline; overflow-wrap:anywhere;}
              table {width:100%; font:9pt sans-serif; border-collapse:collapse; margin:9pt 0; break-inside:avoid;}
              th {background:#e5eee7; font-weight:bold; color:#195841;}
              td, th {padding:6pt 5pt; border-bottom:0.6pt solid #c7d4ca; vertical-align:top;}
              th:first-child,td:first-child {text-align:left !important;}
              figure {margin:10pt 0; break-inside:avoid;}
              figure img {display:block; width:76% !important; max-width:80%; max-height:175mm; margin:0 auto;}
              figcaption {font:9pt/1.4 sans-serif; color:#526a60; margin:8pt 10pt;}
              code {font:8pt monospace; overflow-wrap:anywhere;}
              ol,ul {margin:4pt 0 8pt; padding-left:17pt;}
              li {margin:4pt 0;}
            ''')
            HTML(string=html,base_url=str(D)+'/').write_pdf(str(D/'outcome-commons-manuscript.pdf'),stylesheets=[css])
if __name__=='__main__':main()
