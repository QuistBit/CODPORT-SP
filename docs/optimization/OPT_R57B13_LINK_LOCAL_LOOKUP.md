# OPT R57B13 — reuse the local symbol search for a GSC statement

Base commit `cd693ccf0373f41cb929c8d2688865042a016436`.

The DroidDeck Training capture from 2026-11-29 reported 5,119 ms
in `gsc_prepare_before_bsp`. This inclusive scope contains compilation
and linking. The capture predates this change and has no per-linker
measurement or GAME SHA.

Within a statement, the strict linker now reuses one lookup in the
owning module for native eligibility, builtin shadowing and the final
unqualified script target. Qualified calls and threads retain their
module lookup. The same builtin rules apply, including case-folded
callable names, exact legacy builtins and the legacy `isDefined` alias.
Native descriptors, argument validation and diagnostic order are
unchanged. The result is local to one statement and requires no cache.

## Verification

- GCC compiled the full VM translation unit using the GAME feature
  defines and local `__cdecl` compatibility spelling.
- In 1,875 linker comparisons on parsed scripts, results, diagnostics,
  committed IR, function admission and program metadata matched.
  The fixture covered builtin shadowing, case modes, qualified calls
  and threads, developer masks, events and non-dense probes. Separate
  direct comparisons covered the builtin resolver in both case modes.
  ASan and UBSan reproduced the results with leak detection disabled
  in the local runner.
- In the dense 128-function fixture, `find_func` calls during linking
  dropped from 5,169 to 255. These are operation counts.
- Windows x86 gameplay and timings for this change remain unmeasured.

## Next boundary

Inspect the native node-owner work in `postcohort` during the first
GSC execution. The same capture measured that stage at 2,202 ms inside
the actor startup scope. Keep constructor order and graph publication
checks intact. Compare cold linking and first GSC execution separately
on the next comparable Training capture.
