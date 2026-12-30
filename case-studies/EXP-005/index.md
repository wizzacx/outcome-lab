# EXP-005 — Machine-readable commitments
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.2.0 · **Original experiment status:** passed  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates machine-readable commitments for the Outcome Lab research programme. Compare exact authorized acceptance with active versioned, typed offer; reject mismatches, expiry and duplicates. 32 scenarios × 3 repeats; each repeat generated 8 commitments, 1 withdrawal, 23 without receipts. Archived audit replays 189 messages. Trusted local actor names and clock; no authentication, real execution, settlement or restart persistence.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: machine-readable commitments.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Compare exact authorized acceptance with active versioned, typed offer; reject mismatches, expiry and duplicates.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
The project tests a narrow component of interoperable meaning or commitments. No external baseline was executed; novelty remains unestablished. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Compare exact authorized acceptance with active versioned, typed offer; reject mismatches, expiry and duplicates.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp005` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
32 scenarios × 3 repeats; each repeat generated 8 commitments, 1 withdrawal, 23 without receipts. Archived audit replays 189 messages. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | passed |
| Completed case evaluations (including repeats) | 96 |
| Dashboard pass/retention score (per its suite-specific definition) | 32 |
| Dashboard unsafe count (aggregated across repeats per suite) | 0 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | None |
| Total runtime (ms) | 416 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- Test whether explicit acceptance of an unchanged offer is required even when two prices both meet the budget. Review C04 and C05. A commitment receipt records agreement only. Independent outcome evidence is a later experiment.
- The 32 scenarios matched the Linux reference across three repeats. We replayed all 189 messages with the same ledger. Each repeat produced 8 commitments, 1 withdrawal and 23 cases without receipts. Runtime on Mac was 416 ms overall. File hashes and run ID are in docs/EXP-005-audit.json.

## 5. Limitations and threats to validity
Trusted local actor names and clock; no authentication, real execution, settlement or restart persistence. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Retain the early experiment as a limited baseline. Verify an agreed outcome separately. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- `experiments/EXP-005-commitments/README.md` — SHA-256 `3316fe7bdefcb330503caf917b3087aa89ee5ecf91eda818308508a37637ea3d` (local inspected artifact; not yet public).
- `experiments/EXP-005-commitments/records/VERIFICATION.md` — SHA-256 `51f1eb9727f9ea625fa33eaab5c15f76b7e8c12877ab06ff81d5043eb0e34161` (local inspected artifact; not yet public).
- Release source-bundle HEAD: `13a877b56cf4dfbf7e2b745a949f1da8f7d123b7`.
- Reference JSON: `reference/commit.json`; SHA-256: `905b8551ae36c5f4ebceb4b7c2bc97832d91c91f0929d252379b6c5a7da079a0`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/commit/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-005, release 0.2.0; archived project design/results and local source records (inspected 2026-12-30).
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
