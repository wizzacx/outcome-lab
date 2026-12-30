# EXP-030 · Missing witnesses

Freeze before scoring. Use the first EXP-029 reference repeat. Replay each shipment under the clean condition and all eight slow-backup fault subsets. For each use every possible subset of the three reports, including none. Keep the old backup prerequisite. Reports absent at decision time are missing. Malformed reports invalidate the set. The policy sees no fault labels or ground truth.

Compare EXP-029 majority with three reports required, a fixed threshold of two distinct approvals, and a majority of available reports (one yes suffices when alone). All require the same upstream decision. A witness approves only when its reading plus 250 ms is within the deadline.

Primary measure is the intersection of correct approvals under a slow backup, exactly one report absent, and at most one faulty witness, including an absent faulty witness. Require at least 74 correct approvals, no late approvals with up to one witness fault, no approvals with fewer than two reports and exact agreement with EXP-029 on complete sets. Keep clean outcomes separate. Count distinct late approvals under two or three witness faults separately. Missing identities may be selected adversarially. These are synthetic snapshots, without real identity checks, arrival timing or authentication.
