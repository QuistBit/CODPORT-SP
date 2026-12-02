# OPT R57B10 — bound native capability scans in GSC runtime admission

Base commit `6eac77884596d49b5e0388d9982d4be2231120b5`.

The 2026-11-29 DroidDeck Training capture measured 5,604 ms in
`gsc_after_map`, including BSP VM promotion and runtime admission.
The log has no validator timings or GAME SHA. R57B8 and R57B9
focused on entity and structural checks in the per-function pass.

The same dense-view ranges now apply to the 23 native capability
validators called by runtime admission. Masked instructions are
`I_EMPTY` and masked expressions are `E_NUMBER` with no call binding.
Only iteration bounds change. Each retained binding is checked at
its original absolute index and the validators still run in the
same order. The final whole-program pass and non-dense views use
the full ranges. Separate constructor preflights for key bindings,
randomfloat and precacheString remain whole-program checks.

## Verification

- GCC compiled the full VM translation unit with the GAME feature
  defines and the local `__cdecl` compatibility spelling.
- Each native validator was identical to the baseline after reverting
  its range argument and loop bounds. With real IR and the production
  mask, all 33,465 comparisons matched results and diagnostics.
  The fixture covered statement and expression bindings, empty bodies,
  disabled and enabled developer regions, and full, gapped and
  overlapping views.
  ASan and UBSan repeated the comparisons with leak detection
  disabled in the local runner.
- A dense 128-function fixture reduced the 23 validators' combined
  instruction and expression visits from 1,802,240 to 14,080.
  These are operation counts from a synthetic program.
- Windows x86 gameplay and timings for this change remain unmeasured.

## Next boundary

Audit the whole-program linker in `gsc_prepare_before_bsp`.
The same capture reported 5,119 ms for that phase. Its per-function
probe copies and remasks the IR, and the strict linker then mutates
the probe. Establish which mutations need restoration before changing
that path. Compare cold preparation and runtime promotion separately.
