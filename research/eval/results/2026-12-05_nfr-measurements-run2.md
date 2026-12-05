# Performance measurements (2026-12-05)

Machine: Windows 10, Intel64 Family 6 Model 154 Stepping 4, GenuineIntel, Python 3.11.4. Script: `research/eval/measure_nfr.py`; raw values in the JSON beside this file.

| Requirement | Target | Measured | Met? |
|---|---|---|---|
| NFR-01 checks, findings and attribution, 50-step trace, 11 checks, 200 repetitions | p95 at most 2 s | p50 1.45 ms, p95 2.94 ms, max 4.3 ms (top suspect s10) | Yes |
| NFR-02 VR-1 experiment, N = 5, M = 2, recorded mode, 10 experiments | within 3 min with a hosted model | p50 0.125 s, max 0.374 s | Granite's own overhead only; not measured with a hosted model |
