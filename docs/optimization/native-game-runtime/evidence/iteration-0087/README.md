# E0089 — turret admission requires a model/frame lifecycle

Iteration87, parent `216066f85bc1593c4bffe7b6a2ef10a981d17457`, unchanged production source `0192428a4f65313ca782f6cb0e3e920429d09fcb`. [Source contract](producer-contract.json) · [commands/results](validation-summary.json) · [next implementation](MODEL_PHASE_PLAN.md).

The E0088 spawnTurret4 frontier is source-correlated to maps/_tankgun.gsc. Its returned misc_turret receives setmodel at line8; the weapon parameter is dynamic, so no concrete weapon family is inferred. The generic Session prepare/finish API already accepts an idle extended Session. The real factory currently admits only the constructed model-less/unoccupied phase, requiring null model/index and restricted callbacks. The current EntitySetModel entry admits only a nonsolid marked script_model. No factory model-transition consumer was found in the inspected paths. Selecting the existing constructor alone would expose an unsupported lifecycle rather than restore this helper.

The frame consumer is also coupled: GscVehicleSessionAdvance calls FactoryFrames in its pre-profile route; the independent native/Actor route is different. This source finding does not decide the original phase. Existing original scheduler/initial-pose evidence must be reused for a separate, actually owned consumer. Do not enable the entire vehicle/Actor/Pathfinder profile, change classname, remove body checks, fabricate a turret/model/tag or filter the original helper.

The cancellation protocol is ready to reuse. Real VM/Session execution with authored allocator leaves verifies28cases per configuration across both executors: successful commit, early/late refusal, changed request, Session retirement/reentry, stale/reused slot, commit refusal/deletion/reuse, changed ticket, invalid success status, wait and type/arity refusal. Every partial ticket is canceled, including after Session retirement; a new slot occupant survives. The production setmodel body is extracted verbatim and hash-bound from the current source, then executed with bounded model/entity leaves: script_model control succeeds, misc_turret refuses before resource resolution, and retirement during registration refuses publication. Four gate cases per configuration.

**64checks PASS plain/ASan:**56protocol +8model-gate cases. These are not real GAME construction, real model/DObj/tag behavior or full ActorGoal/private storage authority. No original native execution or complete historical R43–R57 replay is claimed. A missing standalone MAX_MODELS definition was supplied from the actual header before accepted runs; production code was not changed.

Production remains unchanged. E0088 ENGINE/GAME/CGAME/UI PASS is reused, GAME rehashed `b554e0cb61461761a4b549e85bb137184b5f6a31e57569fcd24ee5b08091abe9`. No full module rebuild, unchanged game/frontier/GUI scenario or A/B was needed. Process CPU/wall/peak in the summary are completion diagnostics, not GAME tick performance. No speed, turret gameplay or campaign acceptance.

Reproduce in the accepted x86 Native Tools prompt:

```powershell
python docs/optimization/native-game-runtime/evidence/iteration-0087/run_spawn_factory_boundary.py --build-dir build/native-game-runtime/repro-e89-factory
python docs/optimization/native-game-runtime/evidence/iteration-0087/run_spawn_factory_boundary.py --build-dir build/native-game-runtime/repro-e89-factory-asan --asan
```

NGR-0117B4T1 DONE diagnostic; NGR-0117B4T2 IN_PROGRESS: implement the typed model transition/body phases, real resource/tag firstthink and independent frame owner, then select the existing factory. The concrete sequence is in the model phase plan; this is available internal work, not an external BLOCKED status. Overall turret restoration remains incomplete. The bounded diagnostic is finished and is not an invitation to grow a generic harness.

Technical87/count23. Full Training70–72 overdue/BLOCKED unchanged E0071 input; attempt69/passnull preserved. No new game attempt or production change added to the pending integration batch. Earlier pose/classname/items/Actor integration and wider domains/performance remain open. No original GSC/commercial resources, Master, Pathfinder, client/shared ABI, renderer or50ms/20Hz changes.
