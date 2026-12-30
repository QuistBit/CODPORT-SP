# E0125 / iteration0123 — real Session turret state-change delivery

Parent `76d92333057cb951c1dd6ffc6a6941d75d483ea3`. Active src `c4a6dffb4b87f22659a52ca016ed6f7a8421a1ef` unchanged. Current accepted cumulative [32-file separate patch](proposed-state-notify.patch), source `faeb8e8b93c70f87168d4773eddba525f66a7fca`, NOT_APPLIED, independent selector OFF. Supersedes E0124/source163f. Only proposed factory.inc changes;31priorfiles/ENGINE/VM/Session/math/cache/wire/entry/readback remain unchanged. [Pins](proposal-inputs.json) · [checks/build](validation-summary.json) · [delivery contract](state-notify-contract.json).

Hypothesis: existing public Session entity notification can preserve native idle-reset ordering at the exact post-VM entity boundary. E0124's original22960/20ED0 contract is reused: scheduling now+50 and silent sound timer arithmetic, clear flags0x48/previousTarget, notify, then state0. Naming comes from existing turret/mount hosts; no new native numeric/name oracle or global scheduler audit.

Implemented actual zero-argument gsc_session_notify_entity. A whole C1TU result cannot be committed across notification: the GAME row first receives scheduling/silent-sound/idle prefix with its old state. After delivery, exact Session pointer/id/error/idle/state/clock, current map/item journal identity **and bytes**, allocation/body/row/full pool/sounds and scratch serial are checked around callback-capable owner admission. Only then state0 is stored. Failure retains its committed native prefix; successful event delivery is also retained when a later owner check refuses the final store. No rollback, stale overwrite, same-frame retry or donor fallthrough.

Existing Session validates under the scheduler mutation guard, cancels matching endon subscriptions before queuing surviving waiters, and never executes continuations. Successful notify does not call session_after_vm or promote Session state. Own-endon may leave active_threads0 while public state remains RUNNING until the next real VM phase; that legitimate event may finish its native state store under unchanged map/row authority. A later real COMPLETED or failed/retired Session cannot reacquire entity execution. No new running authority, scheduler turn, reentrant public API or fabricated completion.

| Actual component | Fresh result |
|---|---|
| Public Session load/start/notify/advance/destroy + both VM executors + actual GAME router/readback/entry/factory |46total cases/config,23per executor, plain and ASan PASS |
| Factory regressions |162cases plain PASS |
| Quiet modeled controls/clock/unsupported effects |27cases plain PASS |
| GAME compile/link |60actualdeps/1changed snapshot/1hostTU/dllEntry+vmMain/noC4013 PASS |

New cases cover delayed waiter execution, no listeners, other entity identity, own-endon/last task and deferred completion, remaining waiter after endon, actual post-current/exclusive R237 notification followed by next-frame delivery, audio HOLD,16validation/row/clock/map/journal/retirement/reentry/deletion/reuse faults per executor, and successful delivery followed by failed currentness admission. DObj free is an authored exact resource leaf; actual GAME release/before-free clears the private row. Unrelated Actor cohort/console/RNG callbacks fail immediately if reached.

E0124 paired ENGINE/GAME15cases/16VMcalls per legacy/entity route/config plain/ASan, its162factory/27quiet ASan checks, and E0123's55no-model entry cases are reused. All31other source files, entry/readback/Frames/fence/firstthink and no-model worker tail are byte-identical. Paired second-frame quiet flags1 uses identical C1TU field commits, no new callback when notify0. Changed notification has fresh actual Session/VM/ASan coverage. Reuse proofs/old receipts are linked in validation-summary, not claimed as new executions.

GAME SHA`f69cb76f01e06836ed6513e8f9ae54bbb1cc483735780adda663c74acef0410b`/4076032B; build wall 68.410s during independent component compiles, not a runtime benchmark. Whole GAME notASan. ENGINE/CGAME/UI unchanged, prior builds reused. No A/B or speed claim: functionality was previously refused; whole-pool/snapshot/new event fence/VM/eager geometry cost remains to profile before activation.

Initial private fixture attempts exposed missing support include, three unrelated Actor link dependencies, required .gsc load path, required console host for existing R198 selection, and authored DObj-free refusal. These boundaries were corrected explicitly without weakening production admission or changing VM/Session; final suite passes. All owned children were reaped. Raw original bytes/disassembly remain private.

No game launched: intermediate component proof is sufficient for the modified delivery mechanism. Outer entity phase/cursor, map/metadata/model/DObj-free/validation fault data, loader/terminal CM remain authored. Full resource FS/collision/bootstrap/campaign/Training/us_intro/Proton/performance are not accepted. Complete original behavior across all campaign scripts is not established by these cases. E0071 full Training attempt/pass/cadence is not reset; selectorOFF and remaining audio readiness still prevent a useful unchanged bootstrap.

Reproduce in MSVC x86 on a separate parent source plus this patch:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0123/run_state_notify.py --proposal-root <patched-source> --build-dir <repo>/build/native-game-runtime/<fresh-state>
python docs/optimization/native-game-runtime/evidence/iteration-0123/run_state_notify.py --proposal-root <patched-source> --build-dir <repo>/build/native-game-runtime/<fresh-state-asan> --asan
python docs/optimization/native-game-runtime/evidence/iteration-0123/run_factory_frame.py --proposal-root <patched-source> --build-dir <repo>/build/native-game-runtime/<fresh-factory>
python docs/optimization/native-game-runtime/evidence/iteration-0123/run_factory_frame.py --proposal-root <patched-source> --build-dir <repo>/build/native-game-runtime/<fresh-steady> --steady-check
```

GAME uses existing build_proposal_game.py with CODPORT_PROPOSAL_ROOT and fresh output. Commands/dependency/source/tool/hash/owned-watchdog receipts saved. Commercial resources not included.

**Next NGR-0117B4T2S2:** native AUDIO through genuine independent map sound registry/event/loop ownership and actual resource consumers. Reuse20B10 clear/decrement/event0xAC-before-controls order; qualify only missing resource/transport. Existing Quake-only profile is not independent map owner, native alias/event bytes are not RTCW wire IDs. A required shared ABI remains separately reviewable proposed change. No co-selection of vehicle/Quake/Actor/Pathfinder, no no-op sound. Then full steady lifecycle/selector/real model/FS/CM bootstrap readiness and representative profiling. S1 DONE bounded; parent S IN_PROGRESS, audio HOLD, no new user artifact. Technical123/count59/fullattempt69/passnull/frontier86.
