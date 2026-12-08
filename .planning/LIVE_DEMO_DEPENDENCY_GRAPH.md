# Live Demo Engineering Dependency Graph

> **HISTORICAL dependency graph.** Active execution is M0 → (M1+M2) → (M3+M4) → (M5+M6), with independent milestone gates. See [Control Repository Index](../docs/capstone/CONTROL_REPO_INDEX.md) and [Remaining Vision Roadmap](../docs/capstone/HOMENET_AISS_REMAINING_VISION_ROADMAP.md). The B6 frozen 115-feature adapter is NO-GO; the separate 18-feature operational engineering path must not be conflated with it. M0 is currently IN PROGRESS.

```mermaid
graph TD
    B4[Phase B4: Completion Lock] --> B5[Phase B5: Ingestion & Device Discovery]
    B5 --> B6[Phase B6: Flow Builder & Detection Adapter]
    B4 --> B7[Phase B7: Network Action Executor]
    B4 --> B8[Phase B8: Deception Honeypot]
    B6 --> B9[Phase B9: Live Service & Dashboard Integration]
    B7 --> B9
    B8 --> B9
    B9 --> B10[Phase B10: Controlled Testbed Rehearsal]
    B10 --> B11[Phase B11: Demo Evidence Lock]
    B11 --> B12[Phase B12: Paper & Final Submission]
```
