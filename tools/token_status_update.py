"""Generate evidence report and interactive replay from recorded status-list rows."""
import argparse
import html
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'research-design/token-status-list'
ARMS=('direct','live-list','fetch-ttl','iat-ttl')
LABELS=('Direct status','Live list','Fetch-relative cache','Issuance-relative cache')
SCENARIOS=(
 ('valid','01 · Permission valid','Before any revocation, both the current status and published list show valid.'),
 ('revoked-unpublished','02 · Revoke permission','Revocation is recorded by the issuer but the published list still says valid. Even fetching this list again cannot see the unpublished change.'),
 ('revoked-published-before-fetch-ttl','03 · Publish revocation','The new list contains the revocation. The issuance-relative cache refreshes because its original deadline has passed; the fetch-relative cache has one logical second left.'),
 ('revoked-after-ttl','04 · Cache expires','Both caches must fetch again. The published revocation is now visible to all four policies.'),
 ('outage-within-cache','05 · Issuer offline, cache fresh','This is a separate scenario with a valid credential. Within its signed deadline a cached list can still be used for bounded credential checks; direct and live-list requests hold.'),
 ('outage-after-ttl','06 · Issuer offline, cache expired','This separate outage scenario is after both deadlines. All four policies hold rather than trusting unavailable or stale status.'),
)
STATUS={0:'Valid',1:'Revoked',2:'Suspended'}
EPOCH=1893456000
def esc(v):return html.escape(str(v),quote=True)
def replay_data():
    datasets=[json.loads((D/r/'raw.json').read_text())['rows'] for r in ('results','results-repeat')]
    result=[]
    for key,title,note in SCENARIOS:
        pair=[[next(row for row in data if row['name']==key and row['arm']==arm) for arm in ARMS] for data in datasets]
        def normalize(row):
            f=row['final']
            return {'arm':row['arm'],'decision':row['decision'],'truth':row['truth'],'published':row['published'],'time':row['now']-EPOCH,
                    'cached':f.get('cached',False),'received':f['received']-EPOCH if 'received' in f else None,
                    'deadline':f['deadline']-EPOCH if 'deadline' in f else None}
        rows=[normalize(row) for row in pair[0]]
        assert rows==[normalize(row) for row in pair[1]],key
        assert len({(r['time'],r['truth'],r['published']) for r in rows})==1
        result.append({'key':key,'title':title,'note':note,'rows':rows})
    return result

CSS="""<style>
.status-replay-page .hero{padding:24px 0 6px;max-width:900px}.status-replay-page .hero h1{font-size:clamp(35px,5.2vw,64px);margin:10px 0 12px}.status-replay-page .hero p{font-size:clamp(16px,1.6vw,20px);margin:10px 0}.status-replay-page .hero .callout{margin:16px 0 2px;padding:12px 16px;font-size:.95rem}.status-lab{border:1px solid #d7dfd8;border-radius:12px;background:#fff;padding:clamp(1rem,3vw,2rem);margin:1.5rem 0 2rem;color:#172823}
.status-lab *{box-sizing:border-box}.status-lab h2,.status-lab h3{margin:0 0 .5rem;color:#172823;line-height:1.2}.status-lab p{margin:.4rem 0 1rem;color:#526a60;line-height:1.55}
.status-lab .lab-kicker{font-size:.74rem;font-weight:750;letter-spacing:.1em;color:#195841;text-transform:uppercase}
.status-lab .lab-intro{max-width:66ch}.status-lab .scenario-controls{display:flex;align-items:end;flex-wrap:wrap;gap:.65rem;margin:1.2rem 0}.status-lab .scenario-controls[hidden],.status-lab [hidden]{display:none!important}
.status-lab label{font-size:.83rem;font-weight:700;display:block;margin-bottom:.35rem}.status-lab select,.status-lab button{font:inherit;color:#172823;background:#fff;border:1px solid #a7b9ad;border-radius:7px;min-height:44px;padding:.55rem .7rem;max-width:100%}.status-lab select{width:100%}.status-lab .select-wrap{flex:1;min-width:min(100%,15rem)}.status-lab button{cursor:pointer}.status-lab button:disabled{opacity:.45;cursor:default}.status-lab button:focus-visible,.status-lab select:focus-visible{outline:3px solid #22654a;outline-offset:2px}
.status-lab .primary{color:white;background:#195841;border-color:#195841}.status-lab .facts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1px;background:#d7dfd8;border:1px solid #d7dfd8;border-radius:8px;overflow:hidden;margin:1rem 0}.status-lab .fact{padding:.8rem;background:#f7f8f6}.status-lab .fact span{display:block;color:#526a60;font-size:.77rem}.status-lab .fact strong{display:block;font-size:1.05rem;margin-top:.25rem}
.status-lab .policies{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.7rem;margin:1rem 0}.status-lab .policy{border:1px solid #d7dfd8;border-radius:8px;padding:.85rem;min-width:0}.status-lab .preferred{border:2px solid #195841;background:#edf4ef}.status-lab .policy h4{font-size:.91rem;line-height:1.3;margin:0 0 .55rem;color:#172823}.status-lab .tag{display:block;font-size:.69rem;color:#195841;font-weight:750;margin-bottom:.25rem}.status-lab .decision{display:inline-block;border-radius:5px;padding:.2rem .4rem;font-weight:750;font-size:.82rem;margin-bottom:.5rem}.status-lab .allow{background:#e5eee7;color:#195841}.status-lab .deny{background:#f1e6e1;color:#8c2c20}.status-lab .hold,.status-lab .stale{background:#f6efda;color:#6b5112}.status-lab .policy p{font-size:.82rem;margin:0;color:#526a60}.status-lab .boundary{border-left:4px solid #195841;background:#edf4ef;padding:.85rem 1rem;margin-top:1rem}.status-lab .boundary p{margin:0;font-size:.88rem;color:#172823}
.status-lab .workload{display:grid;gap:.75rem;margin:1rem 0}.status-lab .bar-line{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:.35rem}.status-lab .bar-line b{font-variant-numeric:tabular-nums}.status-lab .track{grid-column:1/-1;height:.65rem;border-radius:4px;background:#e5eee7;overflow:hidden}.status-lab .track i{display:block;background:#195841;height:100%;border-radius:4px}.status-lab .table-scroll{overflow-x:auto}.status-lab table{min-width:0;table-layout:fixed}.status-lab th,.status-lab td{overflow-wrap:anywhere}.status-lab .measurement-note{font-size:.82rem}.status-lab h2{border:0;padding-top:0}.status-lab .scenario{border-top:1px solid #d7dfd8;padding-top:1.1rem;margin-top:1rem}.status-lab .sr-only{position:absolute;width:1px;height:1px;padding:0;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
@media(max-width:480px){.status-lab .facts{grid-template-columns:repeat(3,minmax(0,1fr))}.status-lab .fact{padding:.55rem}.status-lab .fact span{font-size:.7rem}.status-lab .fact strong{font-size:.89rem}.status-lab th,.status-lab td{padding:.45rem .3rem;font-size:.75rem}.status-lab .policies{grid-template-columns:1fr}.status-lab .scenario-controls button{flex:1}.status-lab .select-wrap{flex-basis:100%}}
@media(prefers-reduced-motion:reduce){.status-lab *{scroll-behavior:auto!important;transition:none!important;animation:none!important}}
</style>"""
SCRIPT="""<script>
(()=>{const controls=document.getElementById('replay-controls'), select=document.getElementById('scenario-choice'), panels=Array.from(document.querySelectorAll('.status-lab .scenario')), previous=document.getElementById('replay-prev'), next=document.getElementById('replay-next'), announcement=document.getElementById('replay-announcement');
if(!controls||!select||!panels.length)return;
function show(index){const i=Math.max(0,Math.min(panels.length-1,index));select.selectedIndex=i;panels.forEach((p,j)=>p.hidden=j!==i);previous.disabled=i===0;next.disabled=i===panels.length-1;announcement.textContent='Showing '+select.options[i].text;}
select.addEventListener('change',()=>show(select.selectedIndex));previous.addEventListener('click',()=>show(select.selectedIndex-1));next.addEventListener('click',()=>show(select.selectedIndex+1));controls.hidden=false;show(0);})();
</script>"""

def panel(s):
    first=s['rows'][0]
    cards=[]
    for label,row in zip(LABELS,s['rows']):
        decision=row['decision'];stale=decision=='allow' and row['truth']!=0
        tag='Recommended for routine checks' if row['arm']=='iat-ttl' else ''
        class_name='stale' if stale else decision
        title='Stale allow' if stale else {'allow':'Status valid','deny':'Status invalid','hold':'Hold: unknown','reject':'Invalid credential'}[decision]
        timing=('Cached copy' if row['cached'] else 'Fresh response')+f" · received +{row['received']} · deadline +{row['deadline']}" if row['received'] is not None else ('Current per-credential status' if row['arm']=='direct' and decision!='hold' else 'No usable response')
        cards.append(f'<article class="policy{" preferred" if tag else ""}" data-arm="{esc(row["arm"])}"><h4>{esc(label)}</h4>{f"<span class=tag>{tag}</span>" if tag else ""}<span class="decision {class_name}" data-decision="{esc(decision)}">{title}</span><p>{esc(timing)}</p></article>')
    guard='Current permission is revoked. Do not proceed with a business effect, even if a cached status says valid.' if first['truth']==1 else ('The service is unavailable. A valid cached credential does not authorize a transaction by itself; hold if live transaction authority is unavailable.' if s['key'].startswith('outage') else 'A valid credential may continue to negotiation. A business effect still requires exact live authority, merchant commitment and resource ordering.')
    return f'<section class="scenario" data-scenario="{esc(s["key"])}" aria-labelledby="scenario-{esc(s["key"])}"><h3 id="scenario-{esc(s["key"])}">{esc(s["title"])}</h3><p>{esc(s["note"])}</p><div class="facts"><div class="fact"><span>Logical clock</span><strong>+{first["time"]} s</strong></div><div class="fact"><span>Issuer’s actual status</span><strong>{STATUS[first["truth"]]}</strong></div><div class="fact"><span>Latest published list</span><strong>{STATUS[first["published"]]}</strong></div></div><div class="policies">{"".join(cards)}</div><div class="boundary"><strong>Transaction boundary · design rule</strong><p>{esc(guard)}</p></div></section>'

def render():
    a,b=[json.loads((D/r/'metrics.json').read_text()) for r in ('results','results-repeat')];assert a==b
    replay=replay_data()
    rows=''.join(f'<tr><th scope="row">{esc(label)}</th><td>{a["batch"][arm]["body_bytes"]:,}</td><td>{a["batch"][arm]["unique_credential_ids_visible"]}</td><td>{a["arms"][arm]["allowed_when_revoked"]+b["arms"][arm]["allowed_when_revoked"]}</td></tr>' for arm,label in zip(ARMS,LABELS))
    options=''.join(f'<option value="{esc(s["key"])}">{esc(s["title"])}</option>' for s in replay)
    bars=''.join(f'<div class="bar-line"><span>{esc(label)}</span><b>{a["batch"][arm]["requests"]} requests</b><div class="track" aria-hidden="true"><i style="width:{a["batch"][arm]["requests"]/max(a["batch"][k]["requests"] for k in ARMS)*100:.4f}%"></i></div></div>' for arm,label in zip(ARMS,LABELS))
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Credential status and freshness — Outcome Commons</title><link rel="stylesheet" href="style.css"><link rel="stylesheet" href="landing.css">{CSS}</head><body class="oc-landing status-replay-page"><header class="oc-header"><nav><a class="wordmark" href="index.html">Outcome Commons.</a><div class="navlinks"><a href="study-scope.html">Acceptance gates</a><a href="archive.html">Archive</a></div></nav></header><main class="wrap oc-wrap"><section class="hero"><span class="oc-kicker">JAN 1 2027 · RECORDED LOCAL EXPERIMENT</span><h1>What happens when you revoke permission?</h1><p>Explore six recorded scenarios. Cached credential checks use fewer requests, but they may miss a revocation until the list refreshes.</p><div class="callout"><b>Our choice: cached status lists for routine checks.</b> Live transaction authority and resource ordering remain separate.</div></section>
<section class="status-lab" aria-labelledby="replay-heading"><span class="lab-kicker">Interactive evidence replay</span><h2 id="replay-heading">Try a revocation.</h2><p class="lab-intro">The original signed list was issued at +0, fetched at +2, and had a 5-second freshness interval. Move through the recorded scenarios. These are separate local tests using a logical clock, not actual elapsed latency, live transactions or a new simulation.</p><div class="scenario-controls" id="replay-controls" hidden><div class="select-wrap"><label for="scenario-choice">Choose a recorded scenario</label><select id="scenario-choice">{options}</select></div><button type="button" id="replay-prev">Previous</button><button type="button" class="primary" id="replay-next">Next scenario</button></div><p class="sr-only" id="replay-announcement" aria-live="polite"></p><noscript><p>JavaScript is disabled. All six recorded scenarios are shown below.</p></noscript>{"".join(panel(s) for s in replay)}</section>
<section class="status-lab" aria-labelledby="workload-heading"><span class="lab-kicker">Measured results · per workload run</span><h2 id="workload-heading">128 checks. Two shared requests.</h2><p>Both caches checked 128 valid credentials across two shared lists. The bars show actual HTTP request counts. Individual credential IDs were not sent to the list endpoint, but traffic and URI/index may still be linkable.</p><div class="workload">{bars}</div><h3>Efficiency and stale permissions</h3><p class="measurement-note">Body bytes and IDs: per 128-check workload. Stale allows: across both 16-case matrix runs per policy.</p><div class="table-scroll" role="region" aria-label="Workload and stale allowances comparison" tabindex="0"><table><thead><tr><th scope="col">Policy</th><th scope="col">Body bytes</th><th scope="col">IDs sent</th><th scope="col">Stale allows</th></tr></thead><tbody>{rows}</tbody></table></div><p>All recorded policy dispositions matched the frozen plan, including stale allows. A stale allow is not successful current authorization. 128 matrix decisions and 1,024 workload decisions across two local runs; replay selects six matrix scenarios, not additional trials. No actual business effect, independent operators or anonymity established.</p></section><section class="oc-section"><h2>What changed in the architecture?</h2><p>Use signed status lists with a freshness deadline based on the issuer's signed issuance time, not how recently a verifier happened to download the list. Reject or hold when the credential, list, freshness or refresh is invalid. Keep the transaction authority and durable commit gate separate.</p><p><a class="btn" href="https://github.com/wizzacx/outcome-lab/tree/main/research-design/token-status-list">Technical case and raw evidence</a></p><p>Prior art: <a href="https://www.rfc-editor.org/rfc/rfc10100.html">RFC 10100 (Token Status List)</a> · <a href="https://github.com/openwallet-foundation-labs/identity-common-ts/tree/main/packages/token-status-list">OpenWallet Foundation implementation</a>.</p></section></main><footer>Outcome Commons · Open research, bounded evidence.</footer>{SCRIPT}</body></html>\n'''
if __name__=='__main__':
 p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True);g.add_argument('--publish',action='store_true');g.add_argument('--check',action='store_true');a=p.parse_args();f=ROOT/'site/update-token-status-2027-01-01.html';v=render()
 if a.publish:f.write_text(v)
 else:assert f.read_text()==v
