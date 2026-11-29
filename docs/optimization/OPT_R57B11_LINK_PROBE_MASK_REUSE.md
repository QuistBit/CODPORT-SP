# OPT R57B11 — reuse masked bodies during GSC linking

Base commit `b61cdd7c3af40596244c4c1856dbc0ebd0deca9c`.

The 2026-11-29 DroidDeck Training capture measured 5,119 ms for
`gsc_prepare_before_bsp`. This inclusive stage contains script
preparation and linking. It is separate from `gsc_after_map` and the
first running GAME tick. The log has no per-linker timing or GAME SHA.

For per-function admission, the linker now uses the existing masked
view transition. On dense, disjoint instruction and expression spans
it clears the previous body, restores the next from compiler output,
and reapplies developer masking. The linker writes bindings only for
active call and reference kinds. Masked `I_EMPTY` and `E_NUMBER` records
do not receive those writes. With gaps or overlaps, the probe still
restores and masks the complete tables. The linker, validation order,
indices, and publication of the linked program remain unchanged.

## Verification

- GCC built the full VM translation unit with the GAME feature defines
  and the local `__cdecl` compatibility spelling.
- Compared both production linkers on the same parsed programs and
  compiler tables. All 925 comparisons matched return values,
  diagnostics, committed instruction and expression bytes, function
  admission, and program metadata. Coverage included local and
  cross-module bindings, successful and rejected links, developer
  masks, and deliberate gaps and overlaps.
  ASan and UBSan reproduced the results with leak detection disabled
  in the local runner.
- In a dense 128-function script fixture, copies within the probe
  loop decreased from 65,024 to 506 IR records. Masked records fell
  from 64,516 to 1,012, excluding separate developer masking.
  Initial view allocation and copying are outside these counts.
- Windows x86 gameplay and timings remain unmeasured for R57B11.

## Next boundary

Review the strict linker's event, call and receiver-binding passes.
They still scan full tables in each masked probe. Prove ranges against
all remaining reads and writes while preserving the full strict path.
Measure `gsc_prepare_before_bsp` and `gsc_after_map` separately on the
same Training setup when another capture is available.
