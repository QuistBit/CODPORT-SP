# E0243 / iteration 0241 — owned suspended-continuation core

Parent `92334e69364460242ab96c826b3d4a0e8f8a0d8a`. Three GAME-private production files implement the first owned continuation capture/restore unit. Source changes from `79991b77caad96c7e8fee48d73e122eca62f3bef` to **0694f75a3eec152a514d31904f54c437456f24ff**, GAME folder **4c518dac455a791d89c8153f89604034bc77c213**, tools unchanged. **NCR-100A1 DONE as a bounded same-Runtime checkpoint core; scheduler parking and SAVE integration remain unfinished.** [Exact source manifest/replayable patch](SOURCE_MANIFEST.json).

## Original architecture established

Complete archive function0x467A20..0x467AD8 is184bytes. Its ABI is EAXsource bottom sentinel/ECXcount, with stack continuation PC/local owner/root thread/wake bucket key. It allocates12+5Nbytes. Header offsets0/4/8/10 hold the wake key, current PC, uint16cell count and uint16local owner respectively. The timed-wait caller derives the24bit wake key; waittill supplies0. Each saved operand has one type byte and one DWORD payload copied from active8byte cells above the sentinel. Type6 carries saved call positions. The root thread gains a reference and owns the archive through its private property; local variable objects remain distinct owners.

Complete queue consumer0x468BB0..0x468F31 is897bytes with two external tail jumps and a seven-entry internal dispatch table. It reconstructs active8byte cells/context PCs, consumes the blob and enters the interpreter. **0x468D7D is that interior CALL, not a callable restore entry.** No original heap/queue function was executed under substitute providers. [Pinned spans, caller/header/owner proof and limits](NATIVE_ARCHIVE_CONTRACT.json). Raw original bytes stay private.

## Production implementation

`gsc_stack_wait_archive.inc` owns the current port's live compact operands and StackFrame return positions while retaining the real Task/local Frame allocations. It uses full32byte cells and existing typed identities rather than pretending that port IDs equal retail pointers or imposing an artificial8byte Value. A private Runtime ledger owns every archive; opaque handles combine allocation membership with a monotonic identity. Task retained-owner references prevent slot reuse. Restore checks actual Task birth/frame allocations/local-storage identity, Program/Runtime token, deadline and clock/queue stamps before replacing execution storage.

The first unit accepts undefined/numeric/string/localized-string/vector operands. Unsupported references, including arrays, refuse across the complete prefix before allocation or retention. Frame locals remain their existing live owners; they are not serialized/pruned. Capture retains string atoms while the active copy exists. Restore first allocates/copies a replacement, then commits without callbacks/fallible work and consumes the archive. Failure leaves the previous execution stack, archive and caller output intact. Runtime destruction clears archive owners before Task/interner teardown, and existing private-buffer checks cover all archive bytes and separately allocated Task/IR banks.

**This is a same-Runtime, same-quiescent-clock/queue-checkpoint primitive.** It does not automatically detach on wait or restore when a scheduler deadline arrives. Cross-time queue consumption and archived opaque reference/GC participation require their own connected integration. The live scheduler and original50ms/20Hz remain unchanged. No native12+5Nbinary format or portable SAVE compatibility is claimed.

## Verification

The real production parser/linker/VM creates three nested frames and a timed wait with a live operand. After owned capture, the test actually frees the execution StackTask, restores it from the owner, advances the genuine scheduler and observes result8. Plain and MSVC x86 ASan pass the same checks: exact string/return continuity, capture allocation failure, both restore allocation failures, stale Task/frame/handle/clock/queue refusal, private-buffer refusal, real array-operand rejection before allocation, actual endon cancellation and Task slot pin/reuse, and Runtime teardown with an outstanding archive. The existing diagnostic factories/hosts are reused, not a replacement GAME/VM. [Plain](archive-plain-receipt.json), [ASan](archive-asan-receipt.json).

The changed privacy/owner path also passes the existing11classic/compact callback, output-storage and physical-array-remap regression groups in plain+ASan. [Storage plain](storage-plain-receipt.json), [ASan](storage-asan-receipt.json). Full Actor R43–R57/campaign authority is not inferred from these component cases; related guards stay unchanged and cancellation/reuse boundaries are directly exercised.

Two implementation corrections were validated before acceptance: an initial guard wrongly assumed root Task serials start at1, while actual spawn permits0; capture now uses the existing complete private-buffer frontdoor, including heap Task/IR allocations. Added clock/queue binding prevents stale rewind. Neither correction removes an existing producer/lifetime guard or grants a new gameplay profile.

GAME compiles all60translation units and links successfully, with the same2090existing warnings and unchanged exports dllEntry/vmMain. All changed source/header dependencies match the isolated compiler inputs. GAME **4055552bytes / SHA256 d56c489844b91d7a77578c94927c2ae1aba6a1eb0190563f5e5334a7f0897b76**. Other modules are unchanged by this private GAME unit and were not rebuilt. [Commands, source/header/dependency/binary hashes and process accounting](validation-summary.json).

No performance series or speed claim: archives are not automatically used by live wait scheduling. No game/audio/Training run or new downloadable distribution; the existing E0185 user package remains unchanged. The live-GSC G_SaveGame refusal remains before any save metadata/filesystem mutation. R173's separately bounded game-array checkpoint/pruning cannot stand in for tasks, waits and actors.

## Integration and reproduction

The source patch is confined to the private Runtime ledger/teardown, privacy helper and new archive unit. It introduces no client/shared/syscall/DLL-export interface. The FS16-file review, server-owner P206 and OFF sound P197 snapshots are unchanged/unactivated; integrate separately and review any overlapping GAME Runtime edits manually, without automatic merge/rebase.

Run in an x86 MSVC developer environment with a fresh directory:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0241/run_stack_wait_archive.py --root . --build-dir <fresh-output>
```

Add --asan for the second configuration. Existing storage regression: tools/tests/run_gsc_stack_value.py --storage; the exact ASan command is preserved in its receipt. Standard whole build remains tools/build_windows.py; the accepted GAME-only build uses the same manifest/header groups and records its60fresh dependencies.

Next: NCR-100A2 / P1/P4: close archived operand reference ownership before automatic parking. Reuse E0243 capture/Frame-owner/teardown/privacy core and original archive contract; no repeat numeric or archive extent audit. Add owned archive cells to actual array GC remapping and both R238 COW root-count paths, including a cancelled Task whose independent archive still owns values until release. Preserve full array tokens/DAG identities and include each archive exactly once; verify natural suspended caller operands, alias/COW changes, real arena compaction, cancellation/reuse and failure atomicity with production VM/Session and GAME build. Expand operand admission only after its real owner/root path exists; unsupported kinds still refuse before allocation, never prune/filter. Same-clock/queue restore remains a checkpoint restriction, not a scheduler resume implementation. Queue-triggered capture/park/resume and cross-time ownership are the following integration stage; qualify existing queue entry/consumption before relaxing guards. Keep G_SaveGame live-GSC refusal, no portable SAVE or full-campaign claim, and keep FS/server-owner/OFF reviews separate.
