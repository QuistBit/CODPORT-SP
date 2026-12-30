# E0090 — owned turret model registration phase

Iteration88, parent `d579cdcdf45d177aa699797a96eb431ef8ccade6`, production source `12b5419d4e10b6f8eb05fbe5ddccda78e2bb8222`. [Commands, source/compiler/header pins, builds and results](validation-summary.json) · [phase contract](model-contract.json).

The real EntitySetModel entry now delegates only an exact factory-owned allocation to a private GAME transition. It admits the existing bounded xmodel/ path domain, copies the name before callbacks, queries or loads the actual headless model/LOD0 bank, resolves the existing model configstring and validates the exact resource receipt before publishing entity and row model fields. Constructor class/collision/hull/weapon/item/Session checks remain. No script_model marker impersonation or broad Actor/vehicle grant.

Allocation/generation, complete prior entity/row, factory serial/program/Session/id, item scene/incarnation, definition bytes/revision, time and initialization are pinned around external work. Refusal preserves prior entity/model-row publication, including replacement attempts; cache/configstring prefixes may remain as existing resource registration side effects. Nested owned assignment cancels the outer operation. Free/reuse cannot redirect the final write.

This is the registered resource/field phase, **not DObj/model-ready pose**. Due modeled frames explicitly refuse without advancing firstthink, instead of taking the no-model tag branch. No-model scheduling stays unchanged. The independent constructor selector stays off; this is a concrete intermediate implementation, not campaign turret acceptance.

91 actual-source cases plain and91 ASan PASS (182 total): new load/reuse/repeat/replacement refusal; invalid resource/slot/name/scene/version/status/resolver/validation replies; allocation reuse, row mutation, Session/item/CW/time/init/body retirement and reentry at all five external boundaries; copied-input mutation; pending/private/unowned refusal, unchanged ordinary script_model, actual no-model firstthink and modeled-phase refusal. Tests use actual row/body/transition/setter/frame functions and real headers, with authored allocator/item/resource/configstring leaves. They do not execute the genuine GAME bootstrap, decode a real model here, produce a DObj/current pose, replay all R43–R57, or accept campaign behavior. Existing unchanged server resource decoder contracts are reused.

Standard MSVC x86 ENGINE/GAME/CGAME/UI build PASS; four changed production inputs match the compiler snapshots and actual GAME dependency records. GAME exports remain dllEntry/vmMain. GAME `227dedf49018600fa6b15e67e932e26c15fe44cdf5978b142c7752b04f14b455` (4051456B); 2090 existing GAME warnings, no C4013. Whole GAME is not ASan. [Full warning tallies](validation-summary.json).

Reproduce in the accepted x86 Native Tools prompt:

```powershell
python tools/tests/run_turret_factory_model_test.py --build-dir build/native-game-runtime/repro-e90-model
python tools/tests/run_turret_factory_model_test.py --build-dir build/native-game-runtime/repro-e90-model-asan --asan
python tools/build_windows.py --output build/native-game-runtime/repro-e90-windows
```

No game launch: constructor activation still waits for actual DObj/tag/firstthink and original frame ownership; the observed86 spawnTurret4 frontier has not changed. No unchanged original/port comparison or Training retry. Full Training70–72 overdue/BLOCKED E0071, attempt69/passnull preserved; technical88/count24. No A/B or speed claim; registration/copy costs unmeasured. No original GSC/resources, Master, Pathfinder-specific, renderer/client or shared ABI changes;50ms/20Hz retained.

NGR-0117B4T2A DONE bounded; T2 overall IN_PROGRESS. Next **T2B**: real DObj topology/current tags/initial-pose transition using saved GAME22630/22960 and scheduler material, then T2C independent frame consumer and selector. Existing DObj Build eligibility requires a hidden admitted hull: use a proved transaction/rollback or prepare a separate reviewable paired contract if genuinely missing; do not broaden gates or borrow Actor/vehicle authority. Reuse this accepted registration and unchanged tests unless affected. Nonempty weapon scripts/occupied/target paths remain explicit boundaries.
