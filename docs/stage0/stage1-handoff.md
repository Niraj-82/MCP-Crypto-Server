# Stage 1 handoff (await owner approval)

Frozen design FZ1, SHA-256 of Freeze_05 record
be1c5eda4f52ba5ac555f951ccb151dc8c172deccfb62de7157ffff80ba02446.
Use the preserved Architecture Freeze archive, not earlier proposed specifications.
Current scope and gates: Freeze_03 G0–G2 and Freeze_04 Stage 1. G1 remains pending until
Windows runs; do not begin Stage 1 before the owner resolves the gate and approves.

Once authorized, continue **v2/stage-0**. Create pure domain identity, numbers, quality,
replay, then application ports/queries and adapters/fixture. Do not add provider modules.
First write independent oracle tests for c4 (198.02 bps), c5 (unavailable/stale B)
and c6r (99.50 bps), plus X01/X02/X07/X08. Use one immutable frontier; distinct tick
IDs and amendment chains; original receipt times and numeric revision offsets; do not
fall back to older observations after quality rejection. Preserve strict unknown-time refusal.
Use exact decimal/integer arithmetic, no pandas. Test corrupt fixtures, no network, and
cleanup. G3/G4 are exit criteria. No protocol production implementation until Stage 2.
See frozen Final_05–07, 08 and 11 for contracts and traceability.
