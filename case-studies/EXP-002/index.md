# EXP-002 — Local model semantic matching
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** early experiment · **Original experiment status:** exploratory / historical evidence  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates local model semantic matching for the Outcome Lab research programme. Use Qwen 3.5 4B via Ollama to classify two service-description pairs. 2/2 expected labels matched, with explanations. Two hand-written examples; local result reported, no repeat or model digest.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: local model semantic matching.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Use Qwen 3.5 4B via Ollama to classify two service-description pairs.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
The project tests a narrow component of interoperable meaning or commitments. No external baseline was executed; novelty remains unestablished. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Use Qwen 3.5 4B via Ollama to classify two service-description pairs.

Local/local-reference evidence as identified in the source records; complete hardware and model parameters were not archived in the extracted summary.

From the original project: `python3 experiments/EXP-002-ollama-semantic-match/run_exp002.py` with local Qwen model.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
2/2 expected labels matched, with explanations. [1,2]

No comparable database aggregate was available for this historical experiment. See the result and cited artifacts; do not infer other scores.

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

## 5. Limitations and threats to validity
Two hand-written examples; local result reported, no repeat or model digest. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Retain the early experiment as a limited baseline. Expand the fixed evaluation. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- `experiments/EXP-002-ollama-semantic-match/README.md` — SHA-256 `27caa641ca7850833deb4489295ef5b62f90762c5431b60b151f11e961d7f6ce` (local inspected artifact; not yet public).
- `experiments/EXP-002-ollama-semantic-match/RESULTS.md` — SHA-256 `87b7abb30449e18a7dca1decda41eb7a958e53ebfa84d60a50215f8778ec298f` (local inspected artifact; not yet public).

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-002, release early experiment; archived project design/results and local source records (inspected 2026-12-30).
2. Outcome Lab, v0.27.0 archive, `README.md` and `docs/project.json` (internal source records).
3. W3C, [PROV-DM: The PROV Data Model](https://www.w3.org/TR/prov-dm/), 2013.
4. Dong and Srivastava, [Data Fusion: Resolving Conflicts from Multiple Sources](https://arxiv.org/abs/1503.00310), 2015.
5. Xu et al., [Architecture for Agentic Overlay Networks](https://datatracker.ietf.org/doc/draft-xu-agentic-overlay-network-architecture/), Internet-Draft, accessed 2026-12-30.
6. Outcome Lab, [PAPER_SPEC](../../PAPER_SPEC.md), v1.0, 2026.

## 10. Artifact checklist
| Criterion | Status / reason |
|---|---|
| Scoped question and result | Yes, bounded to archived evidence |
| Frozen protocol and primary metrics | Partial; original design record cited where available |
| Baselines and comparison to existing systems | Partial; internal comparison only, separate prior-art benchmarking needed |
| Raw data and source availability | Partial; originals remain local, hash where verified |
| Software/environment and reproduction | Partial; historical report/command, some environment metadata missing |
| Uncertainty, repeats and limitations | Partial; repeat evidence and scope disclosed, no population inference |
| Independent implementation or replication | No |
| Public release clearance and human review | Pending |
| Authorship and assistance | AI-assisted retrospective drafting; human review not yet recorded |
