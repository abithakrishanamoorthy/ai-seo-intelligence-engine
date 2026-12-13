# Test results (13 December 2026, Windows 11, 8 GB RAM, no GPU)

| Suite | Result | Covers |
|---|---|---|
| `mvnw test` | 7 passed | extraction, robots.txt, JavaScript rendering, seeded faults, priority order, private-address blocking |
| `pytest` | 13 passed | intent, gap, fragment/brand filtering, each guardrail, regenerate loop, missing key, endpoints |

**Intent:** 20 of 20 correct on a hand-labelled set. The set is small and mostly clear-cut, so treat this as a
smoke test, not a real-world accuracy figure.

**End to end on the demo sites** (browser-driven): two-site analysis took about 20-30 s with the model already
downloaded; 7 pages crawled on the target; all seeded faults reported; marking an issue fixed raised the health
score from 47 to 52; a stuffed draft was flagged.

`start.ps1 -Demo -Memory` was run: all five ports came up and the UI reached the API.

**Evidence run:** screenshots, demo GIF, `docs/examples` and the sample report were captured from one run against
MongoDB and Gemini with `tests/capture_evidence.py`.

**Docker images and the production stack** are built and smoke-tested by GitHub Actions, not on the development machine.

**Not tested**
- Public websites: only the local demo sites were crawled.

**MongoDB 9.0 (tested after installation):** a run, its keywords and recommendations, and an issue marked fixed
all survived a backend restart; the status carried over to the next run and History listed both runs.

**Gemini (gemini-3.8-flash, one real brief):** structured output parsed; the first attempt failed a guardrail,
the regenerated brief passed all four checks on attempt 2.
