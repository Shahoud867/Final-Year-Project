# Performance measurements (2026-12-05)

Machine: Windows 11 laptop (Python reports "Windows 10"), Intel64 Family 6 Model 154 Stepping 4, GenuineIntel, Python 3.11.4. Script: `research/eval/measure_nfr.py`; raw values in the JSON beside this file.

| Requirement | Target | Measured | Met? |
|---|---|---|---|
| NFR-01 checks, findings and attribution, 50-step trace, 11 checks, 200 repetitions | p95 at most 2 s | p50 4.01 ms, p95 6.77 ms, max 13.24 ms (top suspect s49) | Yes |
| NFR-02 VR-1 experiment, N = 5, M = 2, recorded mode, 10 experiments | within 3 min with a hosted model | p50 0.182 s, max 0.27 s | Granite's own overhead only; not measured with a hosted model |
| NFR-03 first contentful paint, built interface, local server, fresh context, 10 loads (`measure_fcp.mjs`) | within 3 s after the server wakes | median 312 ms, max 836 ms (the first load) | Yes, locally; the free hosting tier adds about 50 s when the server is asleep |

**Found while measuring (not a timing result).** The fault is at s10 and its step check fails, yet the ranking put s49 first. The provenance score decays by 0.9 per step of distance, so a failed step check (weight 0.8) more than about 14 steps upstream of the symptom scores below an unchecked step (weight 0.2) next to it. Refund Desk and Math Crew have 4 to 5 steps, so the benchmarks never reach this case; long workflows need the ranking to put any failed step check above unchecked steps (FYP-2).

**Fixed the same day.** The ranking now gives direct evidence a floor above every unchecked step's score. `2026-12-05_nfr-measurements-run2.md` is the measurement repeated with that change: the top suspect is s10, and the timings stay far below the target. This file is left as measured.
