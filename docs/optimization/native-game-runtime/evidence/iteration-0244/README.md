# E0246 / iteration 0244 — function/level operand provenance

Parent `58fcd5c943a2070ce952866bc7130ac5f80797ba`. **NCR-100A3B remains IN_PROGRESS; its bounded reference prerequisite NCR-100A4F1 is DONE.** Two GAME-private includes admit committed function references and the Runtime's level namespace into existing continuation archives, after identifying their actual owners. Source `96075192467f41d8802215ab236238741ca11554` → **0f0854cfb29743dc6d1055c46f7a58e58b7c0fa5**, GAME folder **6bb18ba078c9e34f770e3625b9cbb89944c69d85**, tools unchanged. [Manifest/replayable patch](SOURCE_MANIFEST.json).

## Admission and lifetime finding

The actual physical R243 time-root is created only by `gsc_start_entity_hooks` after resource/runtime and genuine hook-certificate preflight. The controller selector requires the selected scripted prefix/start/thread/frame chain; the prefix needs an admitted scripted::init and real animation namespace/map metadata. The existing actor_main_owned test manually installs Session/ready/controller fields, and several queue tests intentionally mirror root predicates. Those remain useful for their original bounded questions, but cannot certify genuine controller/Session admission for the new archive. This iteration does **not** substitute them or add a new readiness flag. [Exact source/hash mapping](ADMISSION_OWNER_MAPPING.json).

The selected actor previous-clock/source-dispatch scope remains another real integration boundary. Runtime teardown closes the physical root, releases MAIN owners, clears archives while Tasks/interner still exist, retires Tasks/code and then destroys the root. Session release destroys Runtime before Program. No actual allocated-root/Session campaign acceptance is claimed here.

The source map exposed a finite independent archive type barrier that could be closed now. Existing FunctionIdentity already stores Program token, Runtime cookie, module and function indices. Program IR belongs to the Runtime's live Program; a function value has no separate per-cell heap allocation or GC edge. Level denotes this Runtime's state namespace, likewise without a separately allocated operand owner. Ordinary compact Value copy/clear already preserves those identities. The retained Frame/program contract supplies their lifetime; creating an extra synthetic root/refcount would misrepresent that contract.

## Production change

A shared private `function_identity_valid` predicate contains the unchanged Program/Runtime/module/function bounds and binding checks. Existing classic Value validation retains its original Runtime/capability/value/kind guard order and delegates to that predicate. Archive validation calls it directly on the full compact identity, without expanding a classic Value or resolving a name again. `V_LEVEL` is admitted as the existing Runtime namespace. No entity/struct/animation/HUD/node/vehicle reference was broadly admitted; unsupported kinds still refuse before allocation. No public signature, Runtime layout, syscall or DLL export changed.

This extends both strict same-checkpoint archives and the existing private due-queue path. Their separate authority/ownership restrictions, GC/COW walkers, Frame lifetimes, queue stamps and cancellation logic are unchanged. GAME/Session still do not select the queue profile.

## Verification

The [actual VM fixture](stack_wait_archive_test.c) and [runner](run_stack_wait_archive.py) reuse the public compiler/factories/hosts and real R237 scheduler. Naturally evaluated right-to-left caller arguments leave **both a real function reference and level receiver** on the compact stack while a nested function waits.

Control, explicit checkpoint capture/actual StackTask retirement/restore, and automatic selected queue parking/resume run in both zero-token and game-array-cookie profiles. A real GSC entry changes the global function reference to another function while the original is suspended. Arena pressure drives actual GC. The archived full identity stays unchanged and calls the original function; the current global reference calls its replacement. All six paths return **7,91,7**, with the level receiver performing a real state write.

Corrupt Program token, Runtime cookie, module or function index refuse8capture and8checkpoint-restore attempts before allocation. Four real due-queue attempts also refuse before allocation/dequeue, retain the archive/row and then execute once after the fixture restores its original identity. Endon cancellation and outstanding Runtime teardown release the function/level continuation correctly. Plain+ASan PASS with identical output: [plain](function-plain-receipt.json), [ASan](function-asan-receipt.json).

The changed admission and shared function predicate justify rebuilding the existing E0245 queue regression against the final source; both configurations PASS. Earlier E0243/E0244 scalar/string/array/storage results are retained on their recorded source, rather than relabelled as fresh runs. Their root/retirement/queue implementations are unchanged; the newly admitted domain is exercised directly here. [Commands, source/header/dependency hashes, binaries and accounting](validation-summary.json).

GAME compiles60fresh TUs and links: **4059648bytes / SHA256 6b896273a383629b4f960a4880c25d7d98d6d3f5641583eb4176bdc9b7cf37db**,2090existing warnings, exports dllEntry/vmMain unchanged. Both changed inputs match the compiler dependency records. Other modules are unchanged by these private helpers and were not rebuilt. Code review explicitly preserved the prior Value guard order; the final source and relevant suites were rebuilt after that correction.

No new native/game/Training/audio execution or performance series. No speed, full-tick, original heap or portable SAVE claim. No new user package; E0185 artifacts and FS16/server-owner/OFF reviews remain unchanged. Physical R243/Session and other opaque operand acceptance remain pending, and the live-GSC G_SaveGame refusal stays intact.

Reproduce in an x86 MSVC developer environment with a fresh output directory:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0244/run_stack_wait_archive.py --root . --build-dir <fresh-output>
```

Add --asan for the second configuration; E0245 runner reproduces its existing queue regression against the same source. Standard build: tools/build_windows.py; GAME-only receipts use the same manifest/header groups.

Next: NCR-100A3B / P1/P4: finish genuine allocated R243 root/controller admission before GAME activation. E0246 mapped the actual chain and closed function/level operand provenance; do not repeat that map or fabricate flags from old actor_main_owned/mirror-root fixtures. Reuse production Session/Runtime construction and existing original-resource namespace witnesses: select the admitted scripted prefix/state/start/thread/controller capabilities, then obtain root birth only through gsc_start_entity_hooks with real map/resource certificates. First close this bounded factory/bootstrap/root case, then exercise queued nested waits/GC, cancellation, teardown/replacement and genuine controller source/actor previous-clock/partial-frame scopes. Remaining entity/struct/animation/HUD/node operands still refuse; establish their actual owners before admitting any required kind. Reuse E0243/E0244/E0245 array/checkpoint/queue evidence. Keep strict checkpoint authority distinct from due-row restore, full typed identities/physical Frames, live-GSC G_SaveGame refusal and separate FS/server-owner/OFF reviews; compile GAME for source changes.
