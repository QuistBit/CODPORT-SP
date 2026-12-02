# OPT R57B14 — remove a repeated VM check from postcohort graph validation

Base commit `94012442489908c6176926ed86b2e543092a31c8`.

The DroidDeck Training capture on 2026-11-29 reported 2,202 ms in
`postcohort` inside the 6,199 ms `gsc_actor_start` scope. The scope
includes validation of the graph and its prepared node-script owners.
It is part of the first GSC execution. The capture predates this change
and does not isolate the time spent in graph validation.

The graph-current check revalidates the complete VM witness after
each owner callback. Its final success path used to repeat the same
check after clearing `late_checking` and comparing runtime and program
pointers. The witness and the fixed `placed_late_session_current`
lease check do not read that guard. No foreign call occurs between
the witness validation after the last owner and the return.
The final pointer comparisons, reentry guard, byte-exact witness and
all owner calls retain their order and failure conditions.

## Verification

- GCC compiled the full GSC Session translation unit with the GAME
  feature defines and local `__cdecl` compatibility spelling.
- Compared the baseline and candidate using the actual Session lease,
  fixed VM grant check and frozen witness. In 126 cases, results,
  diagnostics and foreign owner traces matched. Tests covered reentry,
  refusal at each owner, and changes to the graph pin, facade, runtime,
  tasks, Results and private storage.
  ASan and UBSan reproduced the results with leak detection disabled
  in the local runner.
- Successful graph-current calls used four full witness checks instead
  of five. Windows x86 gameplay and timing for R57B14 remain unmeasured.

## Next boundary

Review the prepared node-script validation inside `postcohort` for
repeated work between owner callbacks. Preserve fresh callback fences
and graph publication. Use the existing `postcohort` and first GAME
tick scopes on the next comparable Training capture.
