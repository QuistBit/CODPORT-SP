# E0244 / iteration 0242 — owned archived array roots

Parent `f1a53f9c8c0d210807a6d7e799a6554a4a9f0e3b`. **NCR-100A2 DONE as the array-ownership stage of the continuation archive.** Three private GAME includes connect archived operands to the real GC and both R238 COW root walks. Active source `0694f75a3eec152a514d31904f54c437456f24ff` → **36cc93d67249f3d427163407ee441d47f93b1ba6**, GAME folder **b45bcb729a415ac9327ba166b1abc8a13aa17f88**, tools unchanged. [Source manifest and replayable patch](SOURCE_MANIFEST.json).

## Architecture and implementation

Reuse [E0243 original archive/local-owner and queue contracts](../iteration-0241/NATIVE_ARCHIVE_CONTRACT.json): original capture owns values while retaining separate local-variable owners. No new original execution or repeated disassembly audit was needed. The missing port boundary was the independent archive root: live Task-only scans omit its values after cancellation or active execution storage retirement.

The Runtime archive ledger now supplies each owning array cell once per root traversal, independently of Task liveness. The collector validates and marks those full `(id, token)` references, then rewrites the actual archive cell during compaction. Both the optimized and reference R238 COW walkers count these owners, so indexed mutation detaches shared data before modifying it. The conservative sparse-alias check also includes these owners. Nested graph edges continue through the existing graph walk; no arrays or DAG edges are flattened into a new representation.

Array capture/restore admission requires the existing selected R238/sparse ownership lane and valid runtime array identity. The entire operand prefix is checked before allocation; restore revalidates the archived values before staging replacement storage. Other unsupported operand kinds still refuse transactionally. Archive release and runtime teardown retain their prior ownership sequence. There is no new GscRuntime layout, public interface, syscall or DLL export change in this iteration.

## Verification

[Actual production VM fixture](stack_wait_archive_test.c) and [runner](run_stack_wait_archive.py) reuse the existing public parser/linker, script-entry host and scheduler. Two profiles exercise zero-token arrays and selected game-array nonzero cookies. The GSC used here is an authored component fixture; original game resources/scripts are untouched.

- A genuine nested `leaf()` timed wait leaves an array argument on its caller's compact operand stack. Capture owns it; actual StackTask retirement removes the execution copy. A real immediate GSC script entry mutates the global alias using R238 COW. The archived DAG remains17 while the new global first child becomes42 and its sibling remains17.
- Real bounded-arena pressure triggers production safe-point compaction. Archived IDs remap, complete tokens and shared-child identities survive. Same-checkpoint restore and actual scheduler execution return exactly **18,42,17**.
- Real endon cancellation kills the Task. Two independent archives remain after a real script entry clears the global root. Both remap; releasing one leaves exactly one COW/alias owner. Releasing the last archive permits collection of the entire DAG. The empty game root alone remains in the cookie profile.
- Invalid operand cookies refuse capture without allocation. Corrupted archive tokens refuse restore before allocation, fail both COW walkers with the same error, and fail collection before any array/root mutation. Both restore allocation-failure positions preserve the archive and parked storage state.

Plain and AddressSanitizer both PASS, with matching outputs: [plain receipt](array-plain-receipt.json), [ASan receipt](array-asan-receipt.json). The unchanged E0243 natural three-frame/string/owner/clock/queue/endon/slot-reuse fixture is rebuilt against these changed dependencies and passes both configurations. The11existing classic/compact callback, output-storage and physical-array-remap regression groups also pass both. Receipts for all three suites and exact compiler inputs are in [validation summary](validation-summary.json).

GAME compiles all60translation units and links successfully: **4056064bytes**, SHA256 **bcdc05a3d58a33cdaeeef57c4dfa0628fe80b572e3ac9995a9b5f40abef92783**. There are2090existing warnings, unchanged from E0243; exports remain dllEntry/vmMain. All changed includes match isolated compiled inputs. Other modules are unchanged by this private GAME unit and were not rebuilt. The first fixture compile used a nonexistent numeric helper; the fixture was corrected to construct the real Value cell, without a corresponding production edit.

## Scope and next integration

Restore remains restricted to the same Runtime/program/physical local owners and the same quiescent clock/queue checkpoint. No automatic wait parking, queue-driven cross-time resume, disk SAVE, gameplay/campaign or performance claim. Full Training remains blocked/pending as recorded in TESTING_STATE; this isolated stage does not reset its cadence. There was no new game/audio/benchmark run or downloadable user package. E0185 user artifacts and frozen FS16/server-owner/OFF proposals remain unchanged.

Reproduce in an x86 MSVC developer environment, using a fresh output directory:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0242/run_stack_wait_archive.py --root . --build-dir <fresh-output>
```

Add --asan for the second configuration. E0243 core regression uses its existing runner against the same source; storage uses tools/tests/run_gsc_stack_value.py --storage. Standard build: tools/build_windows.py; the GAME-only compile/link records use the same tools/windows-x86.json and windows-headers.json manifest groups.

Next: NCR-100A3 / P1/P4: qualify queue-owned timed-wait archive lifetime and implement the smallest real scheduler parking/resume unit. Reuse E0243 complete capture/queue contracts and E0244 array GC/COW roots; do not repeat archive extents/numeric audits. Map native timed-wait insertion/consumption, deadline and root/local-owner retention against actual R237/R243 queue producers, cancellation and slot retirement. Keep independent archive handles distinct from a queue-owned continuation; establish who releases each on endon/delete/teardown. Cross-time resume requires a validated queue-consumption boundary, not deletion of the existing same-checkpoint guard. With sufficient evidence connect one bounded timed-wait path using production Task/Frame/Session ownership, preserving unsupported-value transactional refusal without pruning, aliases/tokens and real local allocations. Verify natural nested return, multiple actual ticks, GC between park/resume, notify/endon/cancellation/reuse and failure atomicity; compile GAME. Keep live-GSC G_SaveGame refusal; no portable SAVE/full-campaign claim or automatic FS/server-owner/OFF integration.
