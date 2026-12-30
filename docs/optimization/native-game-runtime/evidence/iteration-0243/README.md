# E0245 / iteration 0243 — queue-owned timed-wait continuation

Parent `4b6162928f190aa502cb860cf6e48d3223d8e6b5`. **NCR-100A3A DONE as a private opt-in R237 component stage; GAME/Session activation and actual physical R243 time-root acceptance remain pending.** Four private GAME files implement automatic parking after a real timed wait and restoration when its actual due queue row is selected. Source `36cc93d67249f3d427163407ee441d47f93b1ba6` → **96075192467f41d8802215ab236238741ca11554**, GAME folder **d2077319eac2e9c0d41e0c48fa535a1766ccec8a**, tools unchanged. [Source manifest/replayable patch](SOURCE_MANIFEST.json).

## Original and current ownership boundary

The existing E0243 complete capture/queue contract is reused. The newly relevant caller context0x464656..0x4646E0 creates the wake-bucket variable, its root-thread child and then calls0x467A20 to archive the continuation. This is bounded caller provenance, not a new standalone native-function execution. Original0x468BB0 selects the head, reconstructs the continuation, frees the archive before interpreter re-entry and re-reads queue state after execution. Local objects remain distinct owners. [Address/hash contract and port mapping](QUEUE_OWNER_CONTRACT.json); original instruction bytes/resources remain private.

The port's real R237 dispatcher already owns queue selection, consumes insertion/root stamps, validates source context, executes until suspension and rechecks the time-root. The new private selected path parks after callbacks unwind and that recheck succeeds. Capture owns every admitted cell before actual StackTask storage is retired. Locals remain in their real Frame allocations. Queue fields, deadlines and insertion order are preserved.

Before the selected row is consumed, resume verifies the current due VM bucket, exact insertion/time-root stamp, Task birth and physical local-frame owners, and stages replacement operands/PCs. Only then is the archive consumed and the existing dispatcher allowed to clear queue fields and enter its normal callbacks/interpreter. OOM or a stale insertion refuses before dequeue and leaves the archive and queue ownership intact.

Task.wait_archive identifies **only** the scheduler-owned continuation. Frame retirement/cleanup releases it exactly once; runtime teardown clears it before Task/interner destruction. Independent E0243/E0244 archive handles retain their separate roots/pins through cancellation. The strict same-clock/checkpoint API remains separate and cannot consume or free a queue-owned archive. Cross-time authority comes from the actual selected due row, not removal of the checkpoint guard.

## Functional verification

The [fixture](stack_wait_archive_test.c) and [runner](run_stack_wait_archive.py) reuse the production parser/linker, public script-entry factories, actual R237 scheduler and real array GC/R238 COW. This stage uses its real inline queue namespace; it does not manufacture an allocated R243 controller root.

- Control and selected paths run in both zero-token and game-array-cookie profiles. Genuine nested waits park twice, with actual host frame calls50,51,101,102. The exclusive50deadline stays undrained until its consumer phase. A real GSC alias mutation and arena compaction while parked preserve results **18,42,17,11,99** on both paths.
- The second timed wait creates a fresh archive identity. A subsequent waittill remains on its existing event path; real notify queues it and the next scheduler operation delivers99 once. Unrelated notify does not resume a timed wait.
- Endon cancellation releases the scheduler archive and pin, and a genuine public script-entry spawn reuses the physical Task slot with a new birth identity. Runtime teardown with an outstanding queued continuation passes both cookie profiles.
- Capture allocation failure retains the actual execution stack and queue row without publishing an archive. Both resume allocations fail transactionally before dequeue; retry of the same real open frame produces8 once. A changed insertion identity refuses, then resumes once after the fixture restores its original queue metadata. No global rollback/recovery protocol is claimed beyond these per-continuation transactions.

Plain+ASan PASS with identical outputs: [plain](queue-plain-receipt.json), [ASan](queue-asan-receipt.json). Changed Task/Runtime layout, archive transaction and retirement hooks also justify fresh E0244 array-owner, E0243 checkpoint/lifetime and11storage regression groups; all PASS plain+ASan. [All commands, source/dependency/executable hashes and child accounting](validation-summary.json). The first fixture incorrectly assumed task_acquire assigns a birth serial; the real spawn path does that. Its reuse assertion was corrected to use the public script-entry producer, without a corresponding production edit.

GAME compiles60fresh TUs and links: **4059648bytes / SHA256 74580f515e6f450e0600743cb0e8482bf82079bd2ecb2316b834c2441acdc54a**,2090existing warnings, exports dllEntry/vmMain unchanged. All four changed inputs match the compiler dependency records. Other modules are unchanged by this opaque private GAME layout and were not rebuilt.

## Acceptance limits

The selector is private, opt-in and unused by GAME/Session. There is no new Cvar, public header/syscall or DLL export. Remaining opaque operand kinds still refuse before allocation; no fallback pruning or filtering was introduced. This is automatic parking/resume in the selected component profile, **not an activated campaign path**. Actual allocated R243 time-root/controller ownership, actor previous-clock scopes and full Session lifetime are the next integration boundary. Existing production root guards are used but their full integration is not certified by the inline-root cases.

No new game/Training/audio/native execution, speed claim, benchmark series or downloadable user package. Full Training cadence/pass remains unchanged and blocked as recorded in TESTING_STATE. The live-GSC G_SaveGame refusal, E0185 user archives and separate FS16/server-owner/OFF review snapshots remain unchanged. No native12+5Nbinary or portable disk SAVE claim.

Reproduce in an x86 MSVC developer environment, using a fresh output directory:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0243/run_stack_wait_archive.py --root . --build-dir <fresh-output>
```

Add --asan for the second configuration. E0243/E0244 runners rebuild their existing fixtures against this source; storage uses tools/tests/run_gsc_stack_value.py --storage. Standard build: tools/build_windows.py; the GAME-only compile/link records use the same manifest/header groups.

Next: NCR-100A3B / P1/P4: qualify the new queue-owned archive against the actual allocated R243 time-root/controller and Session lifetime before GAME activation. Reuse E0245 real R237 park/resume and E0243/E0244 owner contracts; do not repeat legacy queue, numeric or archive extent audits. Use existing production controller/Session factories, not manufactured ready flags. Map archive capture/consume to genuine root birth/retirement, controller source/actor previous-clock scopes and partial-frame return. Exercise root replacement/teardown, callback cancellation, slot reuse and array GC between ticks. If required operands are still refused, establish the first actual opaque-reference owner from saved native/current producer evidence and implement its smallest safe retention/release path rather than broadening admission speculatively. Keep strict checkpoint API separate, full tokens/Frame allocations and transactional failure; compile GAME for source changes. No GAME/Session selector activation until this boundary is qualified; keep live-GSC G_SaveGame refusal and FS/server-owner/OFF reviews separate.
