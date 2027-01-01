"""Generate an evidence-led local minimum disclosure update."""
import argparse,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'research-design/selective-evidence'
def render():
    m=json.loads((D/'summary.json').read_text());a=m['arms'];order=('full','projected','sd')
    rows=[]
    for label,k in [('Correct local dispositions','correct'),('Plaintext business fields','valid_business_claims'),('Extraneous fields','valid_extraneous_claims'),('Median compact bytes','median_valid_wire_bytes')]:
        cells=[]
        for arm in order:
            v=a[arm][k];v=v[0] if isinstance(v,list) else v
            if k=='correct':v=f"{v}/{a[arm]['cases']}"
            cells.append(f'<td>{v}</td>')
        rows.append(f'<tr><th scope="row">{label}</th>{"".join(cells)}</tr>')
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Minimum disclosure — Outcome Commons</title><link rel="stylesheet" href="style.css"><link rel="stylesheet" href="landing.css"></head><body class="oc-landing"><header class="oc-header"><nav><a class="wordmark" href="index.html">Outcome Commons.</a><div class="navlinks"><a href="study-scope.html">Acceptance gates</a><a href="archive.html">Archive</a></div></nav></header><main class="wrap oc-wrap"><section class="hero"><span class="oc-kicker">JAN 1 2027 · LOCAL PRIVACY BOUNDARY</span><h1>Share only the facts needed to verify the outcome.</h1><p>Existing selective-disclosure credentials and issuer-projected signed facts both reduce unnecessary plaintext. A verifier must still see or independently prove the facts its agreed predicate needs.</p><div class="callout"><b>Existing standards already support selective disclosure.</b> A signed statement is not proof that an observer told the truth.</div></section><section class="oc-section"><h2>{m['cases']} matched local decisions</h2><table><thead><tr><th scope="col">Metric</th><th scope="col">Full</th><th scope="col">Projection</th><th scope="col">SD-JWT</th></tr></thead><tbody>{"".join(rows)}</tbody></table><p>Projection is smaller in this bounded case. SD-JWT provides holder-chosen revelation without a fresh issuer signature; repeated presentations can remain linkable. {m['public_replays']} fresh public-key reappraisals reproduced the original decisions.</p></section><section class="oc-section"><h2>What signatures cannot prove</h2><p>In {m['postscore']['dishonest_witness_controls']} separate dishonest trusted-witness controls, all {m['postscore']['dishonest_witness_false_relative_to_actual']} signed false claims were confirmed despite an actually observed wrong result. An independently controlled evidence source is essential.</p><a class="btn" href="https://github.com/wizzacx/outcome-lab/tree/main/research-design/selective-evidence">Technical case and raw evidence</a></section><section class="oc-section"><h2>Still open</h2><p>Independent witnesses and businesses, actual privacy needs, durable challenge/status lifecycle and proof for necessary hidden inputs. No new foundational gap established.</p></section></main><footer>Outcome Commons · Open research, bounded evidence.</footer></body></html>\n'''
if __name__=='__main__':
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True);g.add_argument('--publish',action='store_true');g.add_argument('--check',action='store_true');a=p.parse_args();f=ROOT/'site/update-selective-evidence-2027-01-01.html';s=render()
    if a.publish:f.write_text(s)
    else:assert f.read_text()==s
