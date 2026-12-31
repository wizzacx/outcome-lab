# Post-score cancellation expiry under actual lock contention

The frozen EXP-046 sequence validates cancellation scope, but the initial implementation
checked expiration only before acquiring the advisory lock. A real PostgreSQL
transaction held the resource lock; a separate child attempted cancellation while
its grant was active. An independent query of pg_stat_activity confirmed an advisory
lock waiter. Release occurred after the grant expired. The initial code changed the
booking to inactive anyway. The current code rechecks expiration after acquiring
the resource lock and reading the original booking, before the write; it also bounds
the lock wait (five seconds).

Both the initial fault trial and a repeat with a longer four-second grant lifetime
are preserved as actual signed traces. Each before/after pair observed one unauthorized
expired cancellation before and zero after; resource remained active after refusal.
These are bounded regression trials, not probability estimates. The frozen formal
EXP-046 source and trace are not altered. The pre-fix source is stored here and in
the design commit. Current CI reruns the main study and the actual expiry regression.

```sh
python tools/cancellation_expiry_regression.py /tmp/new-cancellation-expiry.json
python tools/cancellation_expiry_regression.py --audit /tmp/new-cancellation-expiry.json
```
