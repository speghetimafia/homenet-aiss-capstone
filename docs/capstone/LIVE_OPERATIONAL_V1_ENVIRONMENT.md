# Environment repair report

The verification interpreter was `/tmp/homenet-aiss-venv.6utcwd/bin/python`
(Python 3.14.10) with the non-Torch runtime dependencies installed. The
repository lockfile contains `torch==2.13.0`, but that wheel was not present in
the environment. A targeted `pip install torch==2.13.0` was attempted in the
temporary environment and cancelled after the large wheel download stalled; no
repository or system installation was changed.

The smallest code repair was import-boundary isolation:

* governed device/seed constants moved to `demo.constants`;
* `service` and `demo` package exports became lazy;
* the operational API is Torch-free and has its own ASGI app;
* the legacy offline API still imports and loads Torch when explicitly used;
* no model artifact, threshold, or research module was rewritten.

Results:

```text
Operational/B5/simulator/API/B6/PCAP focused suite: 79 passed
Full suite: 142 collected, 22 collection errors
Remaining errors: all missing Torch in frozen model, evaluation, portability,
                 benchmark, and research-runner modules
```

The 22 remaining failures are artifact-environment prerequisites, not
operational runtime failures. A supported release environment must install the
exact lockfile-compatible Torch build before claiming the historical offline
demo suite is complete.
