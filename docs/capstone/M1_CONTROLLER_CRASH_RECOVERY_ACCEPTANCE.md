# M1 controller-crash recovery acceptance

**Decision:** `INCONCLUSIVE / NOT_VALIDATED`

The prior sealed Stage-B evidence qualified independent watchdog expiry and
owned-object rollback, but its controller-death interval observed only 1/3
connectivity probes. That result is preserved as inconclusive; it is not a
PASS. No retry was executed in this closeout because the operational detector
has no authorized bridge to the independently supervised real worker.

Rootless tests do cover worker failure/recovery, durable lifecycle recovery,
fake watchdog expiry, foreign-object protection and repeated rollback. Those
tests cannot establish a real kernel controller-death interval.

Required future qualification:

1. Fresh action-specific approval bound to current commit, host/receiver
   inodes, worker identity, exact BLOCK scope, TTL and rollback.
2. Independent watchdog armed and evidenced before apply.
3. Baseline, controller termination timestamp, packet probes during the
   interval, watchdog cleanup, object absence, connectivity recovery and host
   digest equality.

Until that run exists, controller-crash recovery remains unvalidated.
