# OPT R57B9 — bound structural checks during GSC runtime admission

Base commit `cf19cf76ae3b322d176fb7fb7c040fe4c6585a57`.

The latest DroidDeck Training capture measured 5,604 ms in
`gsc_after_map`, which includes promotion of the BSP runtime and
per-function runtime admission. The scope is inclusive and predates
this change. There is no per-validator timing or comparable new capture.

Flow, array and function-reference validators now walk only the selected
body in the existing dense single-function mask. Outside the body the
view holds empty instructions, numeric placeholders and zero parameters.
Bounds checks and cross-references still use the original absolute
indices and full table sizes. Loop-header tables are shared and still
checked in full, including their references to expressions. Error order,
developer masking and the existing whole-program, gapped and overlapping
fallbacks are preserved. No change to execution IR or event dispatch.

## Verification

- Built the full VM translation unit with GCC and the GAME feature
  defines, using the local `__cdecl` compatibility spelling.
- Compared all three exact baseline and candidate validators with the
  real IR and masking code. All 57,912 decisions and error strings
  matched. Cases included invalid branches, computed calls, array
  writes, missing capabilities, retained loop headers, developer masks,
  empty bodies, and full and non-dense views.
  ASan and UBSan repeated the checks with leak detection disabled
  in the local runner.
- In the dense 128-function fixture, the three validators together
  visited 294,912 instructions and expressions before the change and
  2,304 after it. These are operation counts from an isolated fixture.
- Windows x86 gameplay and timings for R57B9 remain unmeasured.

## Next boundary

Audit the remaining native capability scans in the same admission pass
for range-only checks. Keep aggregate predicates and shared auxiliary
tables on their existing ranges until their contracts are proved.
Measure subsequent builds in Training under the same setup, separating
`gsc_after_map` from the first GAME tick and the ladder.
