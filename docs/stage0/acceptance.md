# Stage 0 acceptance

**PASSED for Stage 0 scope.** 25 December 2026. All required FZ1 Stage 0 gates have
executed evidence. The initial lockfile byte mismatch has been corrected and verified.

| Gate | Disposition |
|---|---|
| G0 baseline | Pass. Pinned source verified, original dependencies installed and missing-Pandas failure reproduced. Diagnostic 11 tests pass with isolated missing dependencies. v1 bugs preserved, Docker unavailable. |
| G1 build | Pass. Lock check, byte equality, frozen core-only and protocol installs on Linux and Windows, dependency audit, format/lint/type checks. |
| G2 feasibility | Pass. Official SDK clients over stdio and loopback HTTP, typed outputs, cancellation, startup rollback and wire boundary probes pass on both OSes. |

Verified executable commit: b5062a557b354142b3641549d4e395885c9983e5.
[Final CI run](https://github.com/Niraj-82/MCP-Crypto-Server/actions/runs/51724564079).
Documentation-only acceptance commit follows. Original main remains at
1ea6c3d7481e2a335ea9f37bd9e8a3d6458c2e81.

Stage 1 is eligible **only after owner approval**. This verdict does not approve
production protocol, live traffic, release or hosting. G3–G13 remain unexecuted.
Existing v1 Docker build, consumer migration, full Stage 2 error/secret/framing
controls, live rights and physical send guarantees remain out of Stage 0 scope.
No benchmark was run. See quality.md, sdk-feasibility.md, risks.md and ../baseline.md.

All further development uses v2/stage-0. Separate MCP-Crypto-Server-v2 publication
requires completed release gates and explicit authorization.
