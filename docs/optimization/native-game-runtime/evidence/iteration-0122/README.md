# E0124 / iteration0122 — qualified quiet modeled steady handler

Parent `cd40568c84556548262d95ce1467c280397cc592`. Active src `c4a6dffb4b87f22659a52ca016ed6f7a8421a1ef` unchanged. Current accepted proposal is [32-file separate patch](proposed-model-steady.patch), source `163f238664bc9291aa1caa67e9c9ecd05dcc4038`, NOT_APPLIED, independent selector OFF. Supersedes E0123 source `76da26c079f4c0febfa0e40b70cb4e1de99464e7`. Only proposed `g_cod1_turret_factory.inc` changes;31priorfiles/ENGINE/VM/math/wire/entry/readback remain unchanged. [Pins](proposal-inputs.json) · [checks/builds](validation-summary.json) · [original effect/branch contract](steady-contract.json).

The original ordinary no-client/no-Actor/no-target handler12 does not test model presence in the return-to-rest path. After scheduling now+50 and the sound prefix it invokes the already qualified control math. The narrow rest helper calls only the already qualified angular-difference helper; no model, pose, DObj/cache/resource import occurs. Therefore modeled controls can be updated with existing C1TU14 without inventing a per-tick pose query or another controller. Constructor/unoccupied numeric/controller/cache/phase proofs are reused, not rerun. Matching native reads qualify only missing model/effect boundaries; original disassembly/bytes remain private.

Added explicit quiet-model steady consumer under existing row/frame/current-map/Session/journal fences. It requires the registered DObj/model phase and refuses structural parent/physics objects, target/auto/invalid numeric domains. The unchanged value kernel returns record/controls/nextthink; only when loopSound/stopEventSound/state-notify outputs are all zero are those results committed. Body already requires port loopSound zero, so the native zero-effect sound prefix is already zero. A silent timer may still decrement as native arithmetic requires. This is the general proven unoccupied zero-effect branch, with no mission or weapon whitelist, not suppression of events.

Audio and state-notify branches remain **explicit refusal** before unsupported native work; their record/controls/due are not silently advanced. Parent handler12 restoration remains IN_PROGRESS. The original sound prefix clears alias/decrements timer and may emit event0xAC before controls. The original no-Actor idle reset clears flags/previousTarget, invokes notification, then writes state0. Existing Quake-scene sound ownership is not an independent map capability, and native alias/event values must not be copied into RTCW wire fields. These effects need their real owners/consumers, not empty callbacks or a broad profile selection.

Checks in plain and ASan:

| Component | Cases/config | Actual changed boundary |
|---|---|---|
| Quiet modeled steady |27| Control/clamp/flag/zero-event/silent-timer results vs unchanged qualified C1TU on a discarded clone; future/duplicate and16unsupported-effect/owner domains |
| Existing factory |162| Constructor/journal/model/firstthink/legacy frame regressions; former blanket modeled-steady refusal now accepts qualified control update |
| Legacy paired route |15 /16VM calls| Actual VM/traps/cases/pointers/ENGINE pool/pose/point wrapper plus subsequent modeled steady |
| Entity paired route |15 /16VM calls| Actual g_main router/readback/entry/ENGINE composition, firstthink followed by steady controls45/20/5→40/10/0 and due1100 with no new pose query |

The27case component executes actual constructor/common journal/entity router/readback/entry/new consumer. Parent/physics negative cases call actual entry directly instead of emulating unrelated GAME handlers. Paired deletion/reuse/retirement/nested-call/resource/refusal cases remain covered. Comparing with the unchanged kernel is a consumer/transport equivalence check, not a new independent original numeric oracle. E0123's55entry cases are reused: all entry/readback/frame-owner bodies and31priorfiles unchanged; no-model worker prefix/tail byte-identical; that matrix uses no modeled row. New model/currentness and effect boundaries have direct new coverage. Initial checks were repeated only after structural/physics exclusion was made explicit in production code.

GAME compile/link PASS 56.242s:60actualdeps/1changed snapshot/1hostTU/dllEntry+vmMain/noC4013, SHA`bc750b7e7a3a70a2697b5f333e95d43b334033b456f1fd632691f7e2f781df42`/4075008B. ENGINE/CGAME/UI and closed kernels unchanged; previous full builds reused. Whole GAME notASan; sanitizer results apply to the components.

The outer GAME phase/cursor, Session/CAR/CW/model data, unrelated movement/structural/script/error leaves, DLL loader and terminal CM are authored. Actual original numerical/native execution was not repeated. No full resource FS/collision/independent selector/bootstrap/whole Actor ordering/Training/us_intro/Proton acceptance follows. No game launched: current selector/effect lifecycle still incomplete, an unchanged bootstrap would not exercise the proposed path. No performance A/B or speed claim; prior full-snapshot/pool/VM/geometry costs remain unprofiled before activation. E0120 per-ray FPU-save candidates stay rejected.

Reproduce on separate parent source plus patch in x86 MSVC:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0122/run_factory_frame.py --proposal-root <patched-source> --build-dir <repo>/build/native-game-runtime/<fresh-steady> --steady-check
python docs/optimization/native-game-runtime/evidence/iteration-0122/run_factory_frame.py --proposal-root <patched-source> --build-dir <repo>/build/native-game-runtime/<fresh-factory>
python docs/optimization/native-game-runtime/evidence/iteration-0122/run_frame_pair.py --proposal-root <patched-source> --build-dir <repo>/build/native-game-runtime/<fresh-legacy-pair>
python docs/optimization/native-game-runtime/evidence/iteration-0122/run_frame_pair.py --proposal-root <patched-source> --build-dir <repo>/build/native-game-runtime/<fresh-entity-pair> --entity
```

Add `--asan` with a different fresh directory per command. Compiler/link/source/dependency/owned cleanup receipts are in JSON. GAME uses existing build_proposal_game.py with CODPORT_PROPOSAL_ROOT and fresh output. No commercial resources are included.

**Next S1** implement real `turretstatechange` delivery and native partial prefix/state0 ordering under exact-row ownership. Qualify existing Session notify admission/caller/wake/endon/retirement behavior at this actual post-VM entity phase, without repeating the scheduler or numeric audit. Revalidate exact row/allocation after delivery; completion/retirement and own-endon must not cause a stale write or invented execution grant. Keep audio HOLD until a genuine independent-map sound registry/event/loop transport owner exists, then complete handler lifecycle and selector/resource/trace/bootstrap readiness/profile. No Quake/vehicle/Pathfinder co-selection, no RTCW event/loopSound substitution. User E0101 archive and intentional servers unchanged; no new user release. Technical122/count58/fullattempt69/passnull/frontier86.
