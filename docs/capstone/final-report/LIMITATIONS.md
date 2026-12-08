# Limitations

- The operational 18-feature model is an engineering baseline and explicitly
  not an N-BaIoT reproduction.
- Benign/suspicious/held-out operational sessions are not independently sealed;
  detector effectiveness is `NOT_VALIDATED`.
- Genuine detector-triggered containment has not been accepted.
- The canonical B6-B2 115-feature compatibility gate remains NO-GO.
- BLOCK watchdog recovery mechanics passed, but its short containment probe was
  1/3 rather than a clean 0/3.
- Kernel packet/drop counters are `UNKNOWN` when the backend does not expose
  them; API responses never coerce unsupported values to zero.
- Deployment is Linux x86_64 laptop-only. Jetson and physical IoT/hotspot
  validation are deferred.
- Namespace enforcement is restricted to the reviewed disposable topology.
- Historical research tests require sealed model/workload artifacts that are
  not present in this checkout. The baseline CPU-only Torch run was 475 passed,
  41 failed (36 artifact/workload, 5 version pin); a separate compatible
  scikit-learn 1.9.0 rerun resolved the five version failures and produced 486
  passed, 33 artifact/workload failures on the final committed branch. See `FULL_SUITE_RESULTS.md` and
  `FROZEN_ARTIFACT_INVENTORY.md`.
- No permanent service, host firewall change, Wi-Fi/VPN/DNS change or default
  route mutation is part of the P0 service.

