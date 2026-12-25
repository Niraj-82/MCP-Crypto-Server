# Stage 0 risks and unresolved issues

| Risk | Gate / next action |
|---|---|
| Cross-platform compatibility verified for current lock only | G1/G2 pass for CPython 3.12.16 Linux and 3.12.10 Windows in run 51724564079; repeat on changes. Initial CRLF discrepancy fixed. |
| Known baseline installation and async runner defects | G0 recorded, preserve v1. No repair in Stage 0. |
| v1 Docker build and Python 3.10 not run | No Docker engine. Reproduce separately if v1 release scope requires it. |
| Consumer inventory incomplete | Hold v1 retirement until migration decision. |
| SDK error projection, request-ID and pre-SDK boundary details | G5. Minimal harness proves feasibility, not full perimeter. |
| Native client hidden retries, authorization, clocks, cancellation and cache | G7–G9 remain blocked. Do not enable live requests. |
| Order book continuity, valuation, mutable writer | G10/G11 remain blocked. |
| Release license / data rights / public artifact | G12 and explicit authorization. Do not publish a separate repository. |
| Hosted deployment | G13 deferred. |
