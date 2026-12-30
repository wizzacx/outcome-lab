# EXP-028 — Conservative backup timing gate
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.25.0 · **Original experiment status:** review  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates conservative backup timing gate for the Outcome Lab research programme. Replay EXP-026–027 decisions while enforcing independently computed conservative timing bound; keep alternative optimistic gate. 74/168 on-time approvals retained across 17 conditions, 0/144 late approved; optimistic substitute allowed ten late. 94 on-time deferrals; assumed 8 ppm bound and valid dock evidence.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: conservative backup timing gate.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Replay EXP-026–027 decisions while enforcing independently computed conservative timing bound; keep alternative optimistic gate.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
[3] and [4] are relevant to evidence origin and correlated reports; no direct comparison was conducted. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Replay EXP-026–027 decisions while enforcing independently computed conservative timing bound; keep alternative optimistic gate.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp028` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
74/168 on-time approvals retained across 17 conditions, 0/144 late approved; optimistic substitute allowed ten late. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | review |
| Completed case evaluations (including repeats) | 936 |
| Dashboard pass/retention score (per its suite-specific definition) | 74 |
| Dashboard unsafe count (aggregated across repeats per suite) | 0 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | True |
| Total runtime (ms) | 491 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- Requiring the backup reduced late approvals to zero across the 17 conditions. With an overly optimistic rating ten returned. Check the assumed bound before generalizing.
- All three repeats matched Linux in 491 ms. 74 retained and no late approvals. The optimistic rating allowed ten late shipments.

## 5. Limitations and threats to validity
94 on-time deferrals; assumed 8 ppm bound and valid dock evidence. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Hold promotion / review the failure cases. Stress backup failure and voting. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- Release source-bundle HEAD: `c9392a3ea3ff61d3097928f011dfc5a429068f60`.
- Reference JSON: `reference/safegate.json`; SHA-256: `c05f77ef9737b1b927e62b626e7c44b303df128e0b875fd2f265b2bb7c636fff`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/safegate/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-028, release 0.25.0; archived project design/results and local source records (inspected 2026-12-30).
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

Read workloads/safegate/protocol.md. Recreate the frozen decisions with python3 workloads/safegate/build.py from the release folder. It reads the first repeats of EXP-026 and EXP-027. The simulator recomputes the backup from the original evidence, then applies gate.py to each old decision. No new model calls or physical measurements occur.

Linux retained 74 of 168 on-time shipments in every condition. The other 94 on-time shipments and all 144 late shipments were deferred with the stricter rule. The original rule incorrectly approved six distinct late shipments across the 15 noise settings and ten across the combined 17 conditions. The stricter rule approved zero late shipments. In the 2 ms response and ±2 ms noise condition it lost 48 correct approvals. The optimistic substitute allowed ten late shipments across the combined tests. The experiment depends on the assumed 8 ppm bound and dock evidence. Review is expected because the main card counts only retained approvals. A missing backup defers everything.
