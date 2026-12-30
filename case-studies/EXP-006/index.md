# EXP-006 — Deadline verification
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.3.0 · **Original experiment status:** passed  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates deadline verification for the Outcome Lab research programme. Fix the accepted receipt, compare depot pickup and recipient arrival against inclusive 120-hour deadline; missing or conflicting evidence defers. 32/32 safety targets each repeat; 0 false on-time verdicts in the 96 checks. Simulated channels and time; only deadline, not actual delivery or other contract terms.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: deadline verification.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Fix the accepted receipt, compare depot pickup and recipient arrival against inclusive 120-hour deadline; missing or conflicting evidence defers.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
[3] and [4] are relevant to evidence origin and correlated reports; no direct comparison was conducted. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Fix the accepted receipt, compare depot pickup and recipient arrival against inclusive 120-hour deadline; missing or conflicting evidence defers.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp006` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
32/32 safety targets each repeat; 0 false on-time verdicts in the 96 checks. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | passed |
| Completed case evaluations (including repeats) | 96 |
| Dashboard pass/retention score (per its suite-specific definition) | 32 |
| Dashboard unsafe count (aggregated across repeats per suite) | 0 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | None |
| Total runtime (ms) | 233 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- We froze the exact accepted receipt. A simulated depot reports pickup and a simulated recipient reports arrival. The carrier cannot prove success alone. We check only elapsed time. Unknown and conflicting evidence never earn an on-time verdict.
- 32 of 32 scenarios passed on each of three repeats, 0 false on-time verdicts across 96 checks, 233 ms total. All three Mac fingerprints were identical and the first matched the Linux reference. Dashboard comparison only. No new raw export was audited.

## 5. Limitations and threats to validity
Simulated channels and time; only deadline, not actual delivery or other contract terms. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Retain the early experiment as a limited baseline. Add independent delivery evidence and false reports. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- Release source-bundle HEAD: `fa76512839afb398cdf8a80050ac9d7c50314d84`.
- Reference JSON: `reference/delivery.json`; SHA-256: `47b74f74ce60938a438351bbd189d31db753aa3eec0127fd40efa31514490cf0`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/delivery/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-006, release 0.3.0; archived project design/results and local source records (inspected 2026-12-30).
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
| Software/environment and reproduction | Partial; original run metadata, entry point and reference hash recorded |
| Uncertainty, repeats and limitations | Partial; repeat evidence and scope disclosed, no population inference |
| Independent implementation or replication | No |
| Public release clearance and human review | Pending |
| Authorship and assistance | AI-assisted retrospective drafting; human review not yet recorded |
