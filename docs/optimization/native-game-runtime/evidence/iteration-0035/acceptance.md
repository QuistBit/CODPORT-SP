# E0037 — actual weapon-bank validation cost baseline

This protocol is declared before the new fixture is compiled or executed. Parent is `7eea153f6da40a9f8c7814768ab14178475874c7`, production src tree is `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a`. New justification is E0036's captured actual GAME call chains through weapon-bank byte validation, not a new inference from old source alone.

The experiment is a bounded component baseline, with no production candidate, GAME bootstrap, graph completion, warmed actor/provider, full-tick, campaign or acceleration acceptance. E0035's full ASan graph/equivalence remains incomplete. Client, shared interfaces, Pathfinder and original GSC are unchanged.

## Production and resource binding

Compile actual whole CW implementation and CAR headers. Mask validation uses exact extracted production typedefs, static arrays, snapshot and current function bodies, with generator/source SHA and fragment locations. A deliberately declared binding input is fixture setup, not an actual entity lifecycle. The loader must accept the original ordered 48-definition bank from the installed Steam resources. Record resource names, lengths and SHA only; never publish original payloads. Automatically delete private extracted resources after each run.

Compiler readbacks must verify `sizeof`, alignment and relevant field offsets against the pinned actual E0035 x86 PDB. Expected x86 cwDef_t is 19440 bytes; each successful 48-row check explicitly compares 933120 definition bytes. This is a logical input extent, not measured memory traffic. CAR additionally checks roots; Mask does not. No callback/lifetime certificate across Health/Entity/World is implied. R242's one-time CPU dispatch is warmed before timing.

## Functional acceptance

Both plain and MSVC x86 ASan configurations must pass the same typed functional records, empty stderr, successful return and unchanged source/resource input hashes. Required positives: actual loader, genuine CAR cache construction/current check, actual mask snapshot/current check and recovery after every fault. Flip one raw byte at a time across every one of the last definition's 19440 bytes, at unchanged revision: both checks must refuse and recover. This covers one complete definition, not an exhaustive 933120-byte bank permutation. Exercise selected text, pointer and numeric bytes in each of 48 definitions, plus count/revision/owner/binding/root guards. Root-only corruption must fail CAR and pass Mask. Never dereference a deliberately corrupted pointer. Restore every mutation before the next case.

Malformed CLI/typed result or source/resource tampering must refuse acceptance. Retain all attempts, subprocess argv, complete stdout/stderr, exit status, compiler/linker logs, dependency records, binary hashes and tool/input pins. Superseded attempts do not count as final acceptance. A failed gate produces an incomplete checkpoint, never an inferred pass.

## Timing acceptance

Measure the two existing checks separately: actual CAR_CacheMatches and actual Cod1WeaponMaskCurrent, with a successful unchanged 48-row bank. Use a volatile/opaque call target, retain a checked checksum, warm dispatch/cache and exclude setup and printing from the scoped query interval. Record scoped CPU and wall separately, and whole-child CPU/wall/peak memory separately.

First run non-formal pilots to choose a single identical iteration count for plain and ASan per route. Target at least 0.25 scoped CPU seconds in the faster configuration, while predicting at most 30 seconds in the slower one. If both constraints cannot be met, retain the pilot and declare the timing gate incomplete; do not silently relax the protocol. Cap each child at 60 seconds. Freeze final harness SHA, binaries, parameters and selected N before formal children. No native jobs/compilation run concurrently with formal timing.

Run eight pairs per route, alternating plain/ASan then ASan/plain: 32 fresh formal children total. Every child must satisfy functional checksum, input integrity, stderr/exit and the 0.25-second CPU floor. Publish raw paired CPU/wall/memory and medians/spread; do not treat wall time as CPU or a single observation as evidence. Plain versus ASan is a coupled build-configuration comparison (including LTO availability where applicable), not a pure sanitizer-overhead attribution or a production optimization. No numerical relationship to original GAME or the 2 ms full-tick target follows.

## Completion

Acceptance requires source/ABI/resource binding, both functional configurations, bounded protocol refusals, final evidence manifest and independent review. Timing may remain explicitly incomplete while functional baseline evidence is retained. Update all five persistent status documents and the architecture overview, publish only the own branch without merge/rebase/force and leave the next evidence-driven implementation step. Production edits require a separate justified candidate and correctness/measurement protocol.
