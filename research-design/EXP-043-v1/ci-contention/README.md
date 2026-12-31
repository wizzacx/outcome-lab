# CI-discovered concurrent reservation failure and correction

The initial EXP-044/045 release's [full workflow](https://github.com/wizzacx/outcome-lab/actions/runs/53025868257)
failed during actual EXP-043 PostgreSQL reservation contention. The HTTP request
ended with `RemoteDisconnected`; the original CI logs did not include the
server stderr, so the exact cause was not assumed. This follow-up reproduced
an identical class of failure and captured actual
`psycopg.errors.DeadlockDetected` errors in the old receiver.

Bounded real PostgreSQL test: forty independent four-party competing reservations
per arm; a disposable database cluster used a 50 ms deadlock detection timeout
to expose and capture contention promptly. Each recorded a single durable winner
per round. Before: 160 attempts, 40 winners, 114 explicit blocks, six HTTP
disconnects, six server deadlock exceptions. After: 160 attempts, 40 winners,
120 explicit blocks, no disconnects, no deadlock exceptions. No double effects.
The observed count of old deadlocks is scheduler-dependent, not a population estimate.
No claim of general deadlock elimination or production throughput.

Correction: transaction-scoped PostgreSQL advisory lock per resource serializes
cooperating writers across receiver processes; the original GiST exclusion
constraint remains the final authority for overlap. Recheck signed scope after
waiting for the lock; retry only rollback-class database failures in a bounded
transaction. Unknown database/connection state returns unresolved, never success.
The previous frozen evidence, source commit, and CI failure remain preserved.

[PostgreSQL serialization and rollback retry guidance](https://www.postgresql.org/docs/16/mvcc-serialization-failure-handling.html)
and [explicit locking](https://www.postgresql.org/docs/16/explicit-locking.html)
are established techniques, not inventions.

The actual pre-fix receiver snapshot, raw signed synthetic traces, independent
recomputed metrics and checksums are alongside this record.

```sh
python tools/reservation_contention_regression.py /tmp/contention-new.json --rounds 40
python tools/reservation_contention_regression.py --audit /tmp/contention-new.json
```

CI executes a smaller fresh comparison, validates the archived trace and reruns
the unchanged EXP-043 fixture. No assumption that the old error recurs every time.
