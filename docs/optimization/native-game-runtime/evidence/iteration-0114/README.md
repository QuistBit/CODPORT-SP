# E0116 — resident cleanup across VM error unwind

Iteration114, parent`9828ce9b3bf2ccda6637a3c5d045182f8f68bdb2`. [24-file NOT_APPLIED patch](proposed-vm-abort-cleanup.patch), source`83acc3eb54b0cb2be4719c1b532b6dad8680e397`, supersedes E0115. Active source`c4a6dffb4b87f22659a52ca016ed6f7a8421a1ef` and user GAMEa605 unchanged. [Input pins](proposal-inputs.json), [checks/builds](validation-summary.json), [fixture](vm_abort_cleanup_test.c), [reproducer](run_vm_abort_cleanup.py).

The planned live pose query retains an ENGINE DObj across allocation/reentry. E0115 invalidated metadata on Com_Error but could not release pending resources before a nonreturning error. This prerequisite implements one resident ENGINE cleanup slot at the actual VM boundary, without adding a GAME syscall or changing frame order.

Arm requires a current valid VM invocation, nonnull resident callback, empty slot and unexhausted independent64bit cookie. It records the actual owning invocation. Normal nested/nonframe/cross-module calls invalidate the evaluation serial while preserving a pending outer operation. Exact cookie clears without calling cleanup, even after retirement. Zero/stale/foreign cookies cannot cancel a later owner. Cookie exhaustion refuses registration while VM dispatch still executes.

Abort invalidates metadata first, then takes and clears the slot BEFORE cleanup. Recursive abort/callback VM dispatch cannot double-release or revive parent authority. Normal VM_Call Leave detects a forgotten slot owned by the ending invocation, including after BeforeFree cleared the active record: it runs cleanup and does not restore its parent. Inner Leave does not prematurely release an outer operation. BeforeFree itself retires metadata only: a returning old query stack must retain its object until its post-callback fence and exact disarm. The unchanged E0115 Com_Error hook remains before logging/cleanup/longjmps.

Only vm_invocation.inc/vm_local.h differ from E0115.22other proposal files are identical; no new vm_t field, ASM offset, client clock, dispatch arguments/returns, syscall, export, original GSC or selector change. Separate common-ENGINE proposal, not active production integration.

29groups/config plain and ASan PASS, including all17prior actual-VM groups plus12cleanup groups. Per configuration:42actual VM_Call entries,4BeforeFree callbacks,11authored allocations released by6abort cleanups and5explicit completions. Covers outer retention across3nested call forms, occupied-slot refusal, exact/stale cookies, normal owner return, error longjmp, retirement/delayed cleanup, disarm after retirement, inner abandoned owner revoking outer authority, recursive abort plus callback VM dispatch, missing callback and saturation. Initial aggregate expected6explicit completions; corrected to5, no production change and all per-boundary assertions passed. Final balance and receipt/output fences pass.

Actual port VM_Call/BeforeFree functions are extracted unchanged, plus actual proposed metadata/server reader. DLL body/module/map, error longjmp and malloc/free holds are authored leaves. No real DObj retention, original GAME, whole Com_Error execution, independent-frame bootstrap or full Training acceptance is claimed. Compiled actual error hooks/source closure supplement the component. Whole modules are not ASan.

ENGINE/GAME/CGAME/UI compile/link PASS;24snapshots/299actual dependency records/66proposal-affected TUs checked. DLL dllEntry/vmMain exports PASS. Existing CGAME diagnostic sites unchanged. Full build justified by vm_local.h consumer closure; no game run or unchanged original numeric/resource replay required. CPU/wall/memory with overlapping builds/tests are bookkeeping, not a speed comparison.

Apply the patch to parent source, initialize x86 MSVC, use fresh directories:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0114/run_vm_abort_cleanup.py --proposal-root <patched-source> --build-dir <fresh-plain-directory>
python docs/optimization/native-game-runtime/evidence/iteration-0114/run_vm_abort_cleanup.py --proposal-root <patched-source> --build-dir <fresh-asan-directory> --asan
python <patched-source>/tools/build_windows.py --output <fresh-modules-directory>
```

Next: actual live DObj key/map/allocation/topology/resource admission, held owner and lazy cache. Hook one static resident ENGINE pending record with cookie/held object/unadopted allocation. Zero it before freeing during abort; after any callback check pending cookie BEFORE touching local old pointers, then re-read real evaluation/key/resource/creationTree. Callback code must reside in ENGINE; no caller stack/output/GAME reference survives in the slot. Then separately versioned pose transport, gate-before-unused-controller arithmetic, real tag_aim/tag_butt/firstthink and independent frame. Selector/registered-model refusal remains. Profile VM metadata and23568B snapshot/admission before integration. No new user artifact/fullgame/performance acceptance.
