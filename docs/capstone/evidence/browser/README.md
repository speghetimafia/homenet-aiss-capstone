# Browser engineering evidence

The current successful run is [`20261129-sprint-07`](20261129-sprint-07/metadata.json), captured from the actual local FastAPI service with a temporary SQLite database, Playwright 1.65.2 and Chromium 159.0.8154.6 on Linux x86_64. Its metadata records the baseline commit, source hashes, viewport dimensions, correlation IDs, image sizes and SHA-256 hashes. Screenshots are engineering verification artifacts, not research evidence.

| Evidence | Screenshot |
|---|---|
| Empty and loading states | [empty](20261129-sprint-07/01-desktop-empty.png), [loading](20261129-sprint-07/00-loading.png) |
| Desktop and genuine benign inference | [overview](20261129-sprint-07/01-desktop-overview.png), [detectors](20261129-sprint-07/02-benign-inference.png) |
| Correlated stages and simulated action | [stages](20261129-sprint-07/03-stage-correlation.png), [receipt](20261129-sprint-07/04-simulated-receipt.png) |
| Hypothetical policy comparison | [policy simulation](20261129-sprint-07/05-policy-simulation.png) |
| Controlled SQLite write failure and recovery | [failure](20261129-sprint-07/06-controlled-failure.png), [recovery](20261129-sprint-07/07-recovery.png) |
| Mobile and tablet | [390×844](20261129-sprint-07/08-mobile.png), [768×1024](20261129-sprint-07/09-tablet.png) |
| Service and database availability | [disconnected](20261129-sprint-07/10-disconnected.png), [reconnected](20261129-sprint-07/11-reconnected.png), [database degraded](20261129-sprint-07/12-database-degraded.png), [database recovered](20261129-sprint-07/13-database-recovered.png) |

The earlier numbered sprint directories are preserved preceding engineering runs. No screenshot represents live detection, an actual attack, or firewall enforcement. Reproduce with `python tests/browser_acceptance.py --output docs/capstone/evidence/browser/<new-unique-run>` after installing the browser extra and Chromium; the command refuses to overwrite an existing evidence directory.
