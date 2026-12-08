# M5 systems evaluation

## Supported conclusions

- The rootless operational pipeline accepted every packet in the declared
  100/500/1,000-observation synthetic sweep with no application or extractor
  drops.
- The verified operational IF artifact loaded in about 40 ms cold and scored
  warm vectors at about 13 ms p50 in this environment.
- Policy and simulated receipt dispatch were small relative to detector and
  ingestion costs; SQLite commits were durable and measurable.
- Read-only operational API paths completed bounded 100-request batches with
  endpoint-specific p50/p95/p99 values recorded above.
- Loopback deception startup, interaction evidence hashing and shutdown were
  repeatable under five repetitions.
- The lifecycle ledger recovered one persisted event after process restart in
  every resilience repetition.

## Not demonstrated by M5-001

Real namespace capture capacity, kernel capture loss, S8 request-to-rule timing,
tc policing capacity, namespace DNAT timing, public-network behavior and
detector effectiveness were not inferred from rootless measurements. The prior
Stage-A/B/C and S8 evidence remains separately scoped. The production worker is
inactive and the canonical B6-B2 path remains NO-GO.
