# EXP-004 — Hybrid outcome compatibility
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** early experiment · **Original experiment status:** exploratory / historical evidence  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates hybrid outcome compatibility for the Outcome Lab research programme. Parse offers to structured facts with a local model, then check typed requirements with Python rules; compare with deterministic inputs. Offline Python: 40/40 and 15/15 unit tests. Project record: local Qwen 33/40 complete checks, 0/30 false approvals; seven labels matched through fallback. Fixed shipping vocabulary, restricted extraction grammar, no independent validation; deterministic checks already solve the golden cases.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: hybrid outcome compatibility.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Parse offers to structured facts with a local model, then check typed requirements with Python rules; compare with deterministic inputs.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
The project tests a narrow component of interoperable meaning or commitments. No external baseline was executed; novelty remains unestablished. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Parse offers to structured facts with a local model, then check typed requirements with Python rules; compare with deterministic inputs.

Local/local-reference evidence as identified in the source records; complete hardware and model parameters were not archived in the extracted summary.

From the EXP-004 directory: `python3 run_exp004.py`, `python3 -m unittest discover -s tests -v`, then `python3 run_exp004.py --ollama` for the optional model extraction run.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
Offline Python: 40/40 and 15/15 unit tests. Project record: local Qwen 33/40 complete checks, 0/30 false approvals; seven labels matched through fallback. [1,2]

No comparable database aggregate was available for this historical experiment. See the result and cited artifacts; do not infer other scores.

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- The original Python checks passed 40/40. Qwen passed 33/40 complete checks, with 0/30 false approvals. Seven displayed labels matched through a fallback. Three conflicting facts were missing and four real lines fell outside the grammar.
- Numbering lines improved retention of conflicting facts from 4/10 to 10/10 on selected inputs. Across the original 40 offers both methods passed 33. On 12 new offers quotes passed 12 and numbered lines passed 6. Only one of four eligible new offers passed the numbered method.
- 31 of 80 arrangements were entirely correct. Of 49 false destination labels, 48 appeared first in the requested and actual response. Since these orders always matched, their effects remain unresolved. These were 10 selected offers repeated in 8 arrangements.

## 5. Limitations and threats to validity
Fixed shipping vocabulary, restricted extraction grammar, no independent validation; deterministic checks already solve the golden cases. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Retain the early experiment as a limited baseline. Evaluate extraction failure modes and require explicit terms. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- `experiments/EXP-004-hybrid-outcome-compatibility/README.md` — SHA-256 `886fae99a033d38f172ee3aba74e9c66485eb80c6396c6238832671376b8257c` (local inspected artifact; not yet public).
- `experiments/EXP-004-hybrid-outcome-compatibility/VERSIONED-RECORD.md` — SHA-256 `bcdfbd994bc5d80df401013faef6f1389503005b31980788784b9aa0f735d080` (local inspected artifact; not yet public).
- `experiments/EXP-004-hybrid-outcome-compatibility/offline-reference.txt` — SHA-256 `c1b8d5ada04d514d2c9b1b9a28d888473f51a97adeb5fc98f3d2b5854e4bfc4f` (local inspected artifact; not yet public).

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-004, release early experiment; archived project design/results and local source records (inspected 2026-12-30).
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
