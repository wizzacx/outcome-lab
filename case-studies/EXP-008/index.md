# EXP-008 — Evidence provenance
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.5.0 · **Original experiment status:** review  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates evidence provenance for the Outcome Lab research programme. Compare archived reports, origin tracing and separate gate pickup against prior policy on 32 old and 16 new stress cases. 43/48 safety targets; 3 false on-time, 2 false late, 6 correct definite, 37 deferred. Hand-authored cases; authority and archive simulated; identical visible records may conceal different truth.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: evidence provenance.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Compare archived reports, origin tracing and separate gate pickup against prior policy on 32 old and 16 new stress cases.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
[3] supplies a provenance vocabulary; [4] studies dependencies between sources. These were not executed as comparative baselines. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Compare archived reports, origin tracing and separate gate pickup against prior policy on 32 old and 16 new stress cases.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp008` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
43/48 safety targets; 3 false on-time, 2 false late, 6 correct definite, 37 deferred. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | review |
| Completed case evaluations (including repeats) | 144 |
| Dashboard pass/retention score (per its suite-specific definition) | 43 |
| Dashboard unsafe count (aggregated across repeats per suite) | 9 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | None |
| Total runtime (ms) | 366 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- Compare the existing rule, then add comparison to an archived original and trace sources, then require separate gate evidence. Keep 32 earlier cases separate from the 16 new stress tests. Review false on-time, false late, correct decisions and deferrals separately.
- 43/48 each repeat, 3 false approvals per repeat, 366 ms. The three Mac fingerprints agreed and matched the Linux reference. W28 was deferred. W05, W10, W27, P13 and P14 missed their safety targets. Checked via dashboard, no raw export.

## 5. Limitations and threats to validity
Hand-authored cases; authority and archive simulated; identical visible records may conceal different truth. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Hold promotion / review the failure cases. Add independent arrival observation. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- Release source-bundle HEAD: `8df1b620b5aafca10f25f284e4890968df2588be`.
- Reference JSON: `reference/provenance.json`; SHA-256: `3c8b766ae40e8102006d48aa704707f366cbbf8421584ab34c2339665e6a4707`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/provenance/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-008, release 0.5.0; archived project design/results and local source records (inspected 2026-12-30).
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

The launch flag runs three repeats automatically. Omit the flag to reopen the dashboard without launching a job. An older lab can stay open. Wait for Local Python beside Results. The bundled Linux reference is labelled separately. Open Run details and compare the local run with the reference. Save a private backup from Run history.

**Review is expected.** The software passed 42 automated tests on Linux. The decision rule met 43/48 simulation targets in each repeat. It missed W05, W10, W27, P13 and P14. Three were false on-time verdicts and two were false late verdicts per repeat. A correct deferral can meet a safety target. Only six of 48 cases received a correct definitive answer. There were 37 deferrals. Repeating the fixtures measures consistency.

### Three rules on the same input

1. EXP-007 uses a depot pickup with matching recipient and scanner reports for delivery. The original code, commitment and original 32 event lists are unchanged.
2. For definitive calls, compare each relevant envelope including the channel and original values with a simulated archive. Check separate owners and follow each registered parent chain for shared sources, cycles or unresolved links. Keep prior deferrals. An authority assigned by the simulator supplies these facts.
3. Require a separately archived pickup from a gate, with a distinct controller and upstream feed. Missing gate evidence gives UNKNOWN. Disagreement gives REVIEW. A second pickup never substitutes for an absent depot report. All comparisons require exact UTC seconds.

| Set and rule | False on time | False late | Correct definite | Deferred |
|---|---:|---:|---:|---:|
| Original 32 · EXP-007 | 3 | 1 | 3 | 25 |
| Original 32 · add archive and source checks | 3 | 1 | 3 | 25 |
| Original 32 · also add gate | 2 | 1 | 3 | 26 |
| New 16 · EXP-007 | 10 | 1 | 5 | 0 |
| New 16 · add archive and source checks | 2 | 1 | 5 | 8 |
| New 16 · also add gate | 1 | 1 | 3 | 11 |

These are hand-authored stress cases. The original set gets a simulated archive of the presented records and a fixed gate pickup at 10:00:00 UTC. The 16 new cases deliberately include edited reports, common sources and missing evidence. They are separate diagnostic sets. Neither is a random sample. The worker computes all three answers before opening the targets. Inspect workloads/provenance/inputs.json, gold.json and evidence.py. The model is deterministic Python.

### What the test shows

- W28 and P03 present the same pickup one second after the simulated actual pickup. P03 has a different archive entry, so the second rule catches the edit. In W28 the original entry was already wrong. Only the gate flags a conflict. It cannot determine who lied.
- P13 shifts both pickup clocks. W10 and W27 have the exact same visible records as W01 despite different outcomes. P02 and P14 are likewise indistinguishable to the rule. Additional checks on those same inputs cannot separate them.
- P11 and P15 show the cost. An absent gate record and a faulty gate clock block two previously correct decisions.
- The archive, registry, gate and real outcome are simulated. This release provides no source authentication, protected audit storage or proof of actual delivery. Shared sources outside the declared lineage are invisible. No real authority is assigned.
- Next test whether an additional arrival observation can improve correct decisions at a fixed false-approval limit on new cases. Include missing sensors, shared upstream feeds and faulty clocks.
