"""Recompute preliminary prior-art observations and generate the public update.
Does not turn a supplemental test into a population estimate or a formal case.
"""
import argparse,collections,hashlib,html,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'research-design/EXP-041-v1/results'
def load(n):return json.loads((P/n).read_text())
def verified():
    for line in (P/'manifest.sha256').read_text().splitlines():
        sha,name=line.split(maxsplit=1);p=ROOT/name.strip()
        assert p.is_relative_to(P) and p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==sha,'result hash mismatch'
    rar=load('rar-results.json');assert len(rar)==11 and all(x['expected']==x['accepted'] for x in rar)
    portable=load('portable-results.json');rows=portable['rows'];assert len(rows)==256
    assert all(x['expected']==x['observed']==(not any(x['factors'].values())) for x in rows)
    assert portable['pairwise_covered']==portable['pairwise_feasible']==112
    odrl=load('odrl-results.json');narrow=load('odrl-narrow-results.json')
    def count(rows,tag):return sum(bool(x.get('active')) for x in rows if x['case']==tag)
    assert len(odrl)==len(narrow)==10 and count(odrl,'wrong_action')==2 and count(narrow,'wrong_action')==0 and count(narrow,'unproven_payment_duty')==2
    ubl=load('ubl-results.json');docs=[d for r in ubl for d in r['documents']];assert len(docs)==30 and all(d['schema_valid'] for d in docs) and all(x['verified_fulfillment']=='not-established' for x in ubl)
    scitt=load('scitt-results.json');assert len(scitt['rows'])==3 and all(x['receipt_signature_valid'] and x['issuer_signature_valid'] and x['returned_original'] and not x['tampered_payload_receipt_valid'] for x in scitt['rows'])
    assert len({x['root_hex'] for x in scitt['rows']})==1 and scitt['duplicate_payload_other_signer_status']==400
    a=load('assessment-results.json');assert len(a)==48
    counts=collections.Counter((x['assessment']['enforcement'],x['assessment']['evidence_binding'],x['assessment']['fulfillment']) for x in a)
    assert counts=={('approve','valid','verified-met'):12,('block','valid','verified-not-met'):12,('block','invalid','not-established'):18,('hold','missing','not-established'):6}
    return {'rar':len(rar),'rar_accept':sum(x['accepted'] for x in rar),'portable':len(rows),'portable_accept':sum(x['observed'] for x in rows),'pairwise':portable['pairwise_covered'],'odrl_broad':count(odrl,'wrong_action'),'odrl_narrow':count(narrow,'wrong_action'),'odrl_unpaid':count(narrow,'unproven_payment_duty'),'ubl_docs':len(docs),'scitt_verified':len(scitt['rows']),'scitt_conflicts':sum(x['claim']['kind']=='commitment' for x in scitt['rows']),'approved_met':counts[('approve','valid','verified-met')],'verified_not_met':counts[('block','valid','verified-not-met')],'binding_invalid_unknown':counts[('block','invalid','not-established')],'missing_unknown':counts[('hold','missing','not-established')]}
def render():
 v=verified();title='Research update: which existing standards solve the problem?'
 sections=[
 ('Authorization is already a solved building block, within a profile',f'Actual Authelia OAuth RAR type-handler tests: {v["rar_accept"]}/{v["rar"]} requests assigned, including a narrower action; the remaining were refused. Generic type-specific amount members are exact-match, not automatic numeric narrowing. Our separate RAR-shaped receiver adapter checked {v["portable"]} signed cases with {v["portable_accept"]} approved, and all {v["pairwise"]} feasible pairwise factor combinations covered. Use these primitives, not model judgment; a merchant commitment is still independently required.'),
 ('Policy vocabulary is not a fulfillment oracle',f'The actual open-source ODRL evaluator activated delete under broad use for {v["odrl_broad"]} test domains and {v["odrl_narrow"]} under explicit read. Unpaid or unproven payment duties still activated permission in {v["odrl_unpaid"]} narrow-policy examples; its published support notes explicitly exclude duty evaluation. Use narrow action names and reuse supported policy semantics, but do not treat a policy report as evidence of payment or work.'),
 ('Orders and receipts already have interoperable formats',f'All {v["ubl_docs"]} generated documents passed the official UBL 2.5 XSD, including deliberately wrong references and inadequate receipt claims. Existing procurement semantics are useful and should not be reinvented. XSD validity does not establish cross-document consistency or physical pickup. Peppol Ordering is a separate profile; full Peppol validation remains to test.'),
 ('Transparency is accountability, not exclusivity or truth',f'Actual Scittles API registered and the client verified {v["scitt_verified"]} signed COSE receipts, including {v["scitt_conflicts"]} conflicting commitments and an unsupported fulfillment claim. Every tampered-payload proof failed. A dependency incompatibility was reproduced and the compatible version pinned. Transparency receipts do not choose the merchant commitment or prove fulfillment.'),
 ('Two examples of the corrected interpretation',f'Example A: a valid signature on an incorrect digital result can be independently checked against its agreed predicate. The assessment identifies {v["verified_not_met"]} authenticated but not fulfilled cases. Example B: a wrong signer or changed contract blocks acceptance, but is not evidence work failed; {v["binding_invalid_unknown"]} such cases remain unestablished. Another {v["missing_unknown"]} lack witness evidence and are held. {v["approved_met"]} valid cases are verified met by the existing in-toto gate. For a reservation, confirmation is not evidence of pickup.'),
 ('Is the gap real?', 'The experiments reject the claim that discovery, generic authorization, order formats, canonicalization, audit signatures or digital artifact verification need reinvention. They establish specific fit boundaries in the tested implementations. The remaining hypothesis is a portable commitment-to-fulfillment profile: independently operated firms interpret exact obligations and independently sourced evidence consistently across service types, retain authority and recover safely. We have not yet shown that existing interoperable compositions cannot already do it. An independent operator trial and strong integration comparison are required before declaring a foundational gap.')]
 md='# '+title+'\n\n**December 31, 2026 | Actual controlled prior-art checks; preliminary, not proof of novelty**\n\n'+'\n\n'.join('## '+a+'\n\n'+b for a,b in sections)+'\n\n[Runnable test cases, pinned sources, and external-operator acceptance kit](../research-design/EXP-041-v1/README.md) · [Previous update](UPDATE-2026-12-31-COMMITMENT.md)\n'
 e=html.escape
 page='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+e(title)+'</title><link rel="stylesheet" href="style.css"><link rel="stylesheet" href="landing.css"></head><body class="oc-landing"><header class="oc-header"><nav><a class="wordmark" href="index.html">Outcome Commons.</a><div class="navlinks"><a href="architecture.html">Architecture</a><a href="knowledge.html">Sources</a><a href="update-2026-12-31.html">Previous update</a></div></nav></header><main class="wrap oc-wrap"><section class="hero"><span class="oc-kicker">RESEARCH UPDATE · FIT-GAP TESTS</span><h1>'+e(title)+'</h1><p>Actual comparison with existing public implementations, not a novelty claim.</p></section>'+''.join('<section class="oc-section"><h2>'+e(a)+'</h2><p class="oc-lead">'+e(b)+'</p></section>' for a,b in sections)+'<section class="oc-section"><a class="oc-primary" href="https://github.com/wizzacx/outcome-lab/tree/main/research-design/EXP-041-v1">Inspect and run the tests ↗</a></section></main></body></html>\n'
 return md,page
if __name__=='__main__':
 p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True);g.add_argument('--check',action='store_true');g.add_argument('--publish',action='store_true');a=p.parse_args()
 for name,data in zip(('docs/UPDATE-2026-12-31-STANDARDS.md','site/update-standards-2026-12-31.html'),render()):
    target=ROOT/name
    if a.publish:target.write_text(data)
    else:assert target.read_text()==data,name
 print(json.dumps(verified(),sort_keys=True))
