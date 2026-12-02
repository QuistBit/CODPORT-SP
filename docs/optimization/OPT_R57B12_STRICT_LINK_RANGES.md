# OPT R57B12 — bound strict linker scans in dense GSC probes

Base commit `5eefcc8310b647e5c16da702bca9ba5c797cb6b5`.

The 2026-11-29 DroidDeck Training capture reported 5,119 ms in
`gsc_prepare_before_bsp`. This inclusive scope contains compilation
and linking. `gsc_after_map` and the first GAME tick are separate.
The capture predates this change and does not isolate linker time.

A dense single-function probe now limits the strict linker's event
payload, statement and expression validation, call binding, Actor look
checks and receiver binding to the selected body. Masked instructions
are `I_EMPTY` and masked expressions are `E_NUMBER`. These placeholders
do not participate in any of the affected checks or writes. References
still use the original absolute indices and full tables. The same
checks run in the same order. Direct strict linking, the separate
developer view, and probes with gaps or overlaps use full ranges.
The final retained-function reference pass remains whole-program.

## Verification

- GCC built the complete VM translation unit using the GAME feature
  defines and the local `__cdecl` compatibility spelling.
- Compared the original and candidate linkers on the same compiler
  output. All 1,389 comparisons matched results, error text, output
  instructions, expressions, function admission and program metadata.
  Cases covered qualified and local calls, receiver bindings, invalid
  event payloads, developer masks, non-dense probes and both full paths.
  ASan and UBSan reproduced the result with leak detection disabled
  in the local runner.
- In the dense 128-function script fixture, the affected strict linker
  passes visited 260,096 IR records before and 2,032 after. These are
  operation counts from an isolated fixture.
- Windows x86 gameplay and timings for this change remain unmeasured.

## Next boundary

Inspect repeated symbol lookup inside `program_link_strict`, where
the statement dispatcher queries the same local declaration before
selecting several native families. Preserve local shadowing, lookup
order across modules and error reporting. Compare this cold phase
separately from runtime admission, first GSC execution and the ladder.
