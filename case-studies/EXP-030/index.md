# EXP-030 — Missing witness reports
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.27.0 · **Original experiment status:** review  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates missing witness reports for the Outcome Lab research programme. Cross 312 shipments with nine timing/fault conditions and eight report subsets; compare all-three, fixed two and available-majority thresholds. Fixed two retained 120/168 on-time when one report missing, backup slow and at most one witness faulty; 74/168 clean; 0/144 late up to one fault, ten under two. Assumes distinct valid IDs and honest 250 ms bound; instantaneous snapshots do not model delivery order, duplicate/replay or late messages.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: missing witness reports.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Cross 312 shipments with nine timing/fault conditions and eight report subsets; compare all-three, fixed two and available-majority thresholds.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
[3] and [4] are relevant to evidence origin and correlated reports; no direct comparison was conducted. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Cross 312 shipments with nine timing/fault conditions and eight report subsets; compare all-three, fixed two and available-majority thresholds.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp030` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
Fixed two retained 120/168 on-time when one report missing, backup slow and at most one witness faulty; 74/168 clean; 0/144 late up to one fault, ten under two. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | review |
| Completed case evaluations (including repeats) | 936 |
| Dashboard pass/retention score (per its suite-specific definition) | 120 |
| Dashboard unsafe count (aggregated across repeats per suite) | 30 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | True |
| Total runtime (ms) | 726 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- Fixed two votes retained 120 with one absent under the slow backup. A lone vote can fail. Next test late arrivals and duplicate messages over time.

## 5. Limitations and threats to validity
Assumes distinct valid IDs and honest 250 ms bound; instantaneous snapshots do not model delivery order, duplicate/replay or late messages. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Hold promotion / review the failure cases. Test asynchronous delayed, duplicate and conflicting reports; then cross-domain outcome evidence. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- Release source-bundle HEAD: `269c4cf78dc991f3993b1e736b30d6731dcdf32f`.
- Reference JSON: `reference/availability.json`; SHA-256: `0e089d777d4de76b636c17899a6b7df7bb1634d10c526a240cfec65bfe1cafcb`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/availability/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-030, release 0.27.0; archived project design/results and local source records (inspected 2026-12-30).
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

Read workloads/availability/protocol.md. Recreate the inputs with python3 workloads/availability/build.py from the release folder. Each of the 312 shipments is replayed under nine timing conditions and eight report subsets. The three policies use the same backup decision and reports. The export lists decisions in order of old rule, fixed two, majority of available. A dash means no reports. Raw readings follow A, B, C order.

Linux recorded 120 of 168 on-time deliveries retained with one report missing under the slow backup and up to one witness fault. Waiting for three kept none. With a clean backup and one missing report the fixed rule retained 74. Under the slow backup a single faulty witness acting alone let ten late deliveries through under the flexible rule. The fixed rule deferred all singletons. With two faulty witnesses the fixed rule also allowed ten distinct late approvals. The overall status stays under review.

The old and new rule agree when all reports arrive. Any two distinct yes votes include at least one valid upper bound if at most one witness is faulty. The simulator assumes valid identities and a 250 ms bound for honest readings. These snapshots do not establish real independence, trustworthiness or behavior after delayed messages.
