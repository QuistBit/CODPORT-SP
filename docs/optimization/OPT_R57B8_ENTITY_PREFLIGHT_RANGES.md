# OPT R57B8 — bound entity checks during GSC runtime admission

Base commit `7103c925d741c0021e7baf8ed8dbc576c01921d0`.

The 2026-11-29 DroidDeck Training profile measured 5,604 ms in
`gsc_after_map`, inside 11,085 ms of `world_setup_game_init`.
The log records promotion of the retained BSP runtime. This call path
runs per-function admission with runtime entity hosts after compilation.
The same profile measured a separate 6,386 ms first GAME tick and a
67.36 ms steady-state GAME maximum near the second ladder. The log
does not identify the GAME commit or isolate entity preflight time.

During runtime admission, a dense single-function view already hides
other bodies as `I_EMPTY` and `E_NUMBER` and sets their parameter counts
to zero. The entity preflight now walks only the selected parameters,
instructions and expressions in this view, including the spawn checks.
The scan for unsupported spawn flags is only needed when that host
callback is absent. The final whole-program preflight and views with
gaps or overlaps retain their full ranges. Indices continue to refer to
the original IR tables, and all remaining checks run in their existing
order. The change affects validation work before execution.

## Verification

- GCC compiled the entire VM translation unit with the GAME feature
  defines and the local `__cdecl` compatibility spelling.
- A differential fixture used the real IR structures, view masking and
  both full runtime preflights. All 12,313 decisions and error strings
  matched, including developer masks, empty bodies, gapped and
  overlapping layouts, missing spawn capabilities and invalid bindings.
  ASan and UBSan gave the same results with leak detection disabled
  in the local runner.
- In a dense 128-function fixture, entity instruction visits fell from
  32,768 to 256, with the same reduction for entity expression visits.
  The redundant flags scan with a complete spawn host fell from
  32,768 visits to zero. These are operation counts.
- Windows x86 gameplay and timings for this change remain unmeasured.

## Next boundary

The other runtime capability preflight passes still scan the masked
tables. Inspect those passes and the final whole-program validation
before revisiting the separate `placed_aitype_init` and `postcohort`
startup costs. Compare wall time on the same Training setup using the
existing `gsc_after_map` and first GAME tick scopes.
