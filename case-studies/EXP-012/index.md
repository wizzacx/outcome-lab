# EXP-012 — Lineage tracing
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.9.0 · **Original experiment status:** review  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates lineage tracing for the Outcome Lab research programme. Compare immediate-edge and full graph tracing in 64 held-out synthetic networks after eight development cases. Correct relationship labels 36→40/64; false on-time 14→6/32; correct timing 21→9; deferrals 22→46. Aliases and collisions erase information; fixed balanced fixture, no physical provenance.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: lineage tracing.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Compare immediate-edge and full graph tracing in 64 held-out synthetic networks after eight development cases.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
[3] supplies a provenance vocabulary; [4] studies dependencies between sources. These were not executed as comparative baselines. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Compare immediate-edge and full graph tracing in 64 held-out synthetic networks after eight development cases.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp012` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
Correct relationship labels 36→40/64; false on-time 14→6/32; correct timing 21→9; deferrals 22→46. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | review |
| Completed case evaluations (including repeats) | 192 |
| Dashboard pass/retention score (per its suite-specific definition) | 40 |
| Dashboard unsafe count (aggregated across repeats per suite) | 18 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | True |
| Total runtime (ms) | 400 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- Tracing raised correct relationship calls from 36 to 40 of 64. False on-time decisions fell from 14 to 6 but correct timing decisions fell from 21 to 9. Next test whether independent source identifiers resolve aliases and collisions.
- Three repeats matched Linux. Full tracing got 40/64 relationships right. It deferred 46 times and made 6 false approvals.

## 5. Limitations and threats to validity
Aliases and collisions erase information; fixed balanced fixture, no physical provenance. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Hold promotion / review the failure cases. Compare source receipts and false identity declarations. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- Release source-bundle HEAD: `b71019f4f673303b0d9324f4ef8d00a6b8096827`.
- Reference JSON: `reference/lineage.json`; SHA-256: `d93a483aec80b2158ce98a03a8eda4a0245c4ace1f995576f0a2f1cc2e80acb5`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/lineage/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-012, release 0.9.0; archived project design/results and local source records (inspected 2026-12-30).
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

## Appendix A: Archived experiment description

The following technical detail is retained from the original project record [2], not a fresh test or independent result. It includes design decisions, stress conditions and limitations.

Read workloads/lineage/protocol.md for the frozen plan. Commit f23c7f6 contains both rules before fixture generation. Eight development cases preceded 64 synthetic test networks from seed 12012. Their families were planned in advance. The exact graphs were new. Treat them as regression examples after this release.

The worker shuffles graphs and passes only their edges and report IDs to a separate Python process. It loads gold.json after prediction. This separates inputs by convention. Local processes still have filesystem access. To regenerate fixtures, copy build_fixtures.py and C01.json into an empty folder and run python3 build_fixtures.py there.

Linux first run, immediate then full trace

- Correct relationships 36 → 40 of 64. Missed links 28 → 8 of 36 shared. False links 0 → 8 of 28 separate. Unresolved 0 → 8.
- Correct timing 21 → 9. False on-time 14 → 6 of 32 late. False late 7 → 3 of 32 on time. Deferred 22 → 46.
- Hold promotion. Both rules require matching elapsed seconds and separate sources. The inclusive deadline is 120 hours. The test deliberately balances unusual failures and repeats the same eight timing conditions per family. Results describe these fixtures only.
- L49–L56 split one observation across two names. L57–L64 merge different observations under one name. Following edges alone cannot recover facts lost in these records. Next compare independent origin receipts under the same distortions.

The older sections below describe previous experiments.
