# E0085 — spawn refusal is a class/profile boundary

Iteration83, parent `be2771f140df6b19d068f9386a61a9d62e0b28c7`, agreed base `be32540c857f6b099eade25f843065263eb19c6b`, unchanged production source `83281dcb6b1d46048904c764264c9c29d256c3ff`. [Original contract](original-spawn-contract.json) · [diagnosis and commands](validation-summary.json).

## Result

The E0084 maps/_load.gsc:1382 witness has three arguments: the supported open ammunition classname, a vector origin, and exact integer1 (suspended). The VM already has a three-argument spawn lane. Its shared binder reports the combined arity/literal error because entity_spawn_flags_class admits this classname only after the grenade/carbine item profile is selected. This is **class capability coupling**, not missing arity. The genuine console does not name the module; the retained source correlation is preserved.

Eleven authored compile/link cases through the unchanged actual VM confirm the cause. Three-argument script_origin/script_model link without the item profile. Open/closed ammo refuse without it and link with the same Program item selector; the two-argument open-ammo call links without that selector. Unknown class, four arguments and dynamic flags remain refused; exact int32-max script-origin flags link. This is link-only diagnosis, not a proposed grant of runtime services. No host/entity constructor or original GAME executes in this test.

The original registered spawn row0x200a4acc points to0x20030f90. Its complete187-byte handler reads GetConstString0/GetVector1, then GetNumParam; count>2 reads GetInt2, otherwise flags0. It allocates, stores classname/origin and flags at entity+0x130 **before** class dispatch0x200414d0, then publishes entity word+6/class0 through API21. Failed dispatch reaches the original error service. It has no exactly-three check or script-only class whitelist. This does not establish wider getter coercions, ignored extra-argument VM side effects or nonlocal allocation cleanup. E0080 already established the ordinary object-ref result; that research was reused.

## Existing implementation and required separation

| Boundary | Existing production behavior | Consequence |
|---|---|---|
| VM binding | argc3 + literal int32 is supported; item classes need selected profile | Do not widen arity or bypass full-graph admission |
| VM/Session call | Shared control/stack bridge passes exact parser int32 to spawn_with_flags; Session copies inputs and revalidates runtime/id/time | Reuse transport; preserve deletion/reuse/reentry guards |
| GAME producer | EntitySpawnWithFlags routes both ammo classes to G_Cod1ItemLifecycleSpawn | A real constructor exists; no fake script_model/item needed |
| Item lifecycle | Actual allocation, native metadata, model receipt, linked body, pickup/inventory services; flags0/1 only | Keep the supported domain explicit; other classes/flags are not inferred |
| Suspended install | flags1 skips floor trace and retains raw ground0; native bounds/model/resource guards remain | Preserve this existing qualified branch, not RTCW drop-to-floor substitution |
| Map item owner | Generic owner/services exist, but GAME selects them only with vehicle-frame composition | Selection should not depend on unrelated vehicle/Training behavior |
| Lifetime | Selection/begin require ready same-map entity collection and PREPARED runtime; LiveItemMap refuses level.spawning | Early declaration intake cannot construct/link items |
| Session profile | Legacy item selection and Actor program declarations exclude each other; composed items require root-map Actor plan | Blindly selecting the old item profile obstructs later Actor declaration, even if this link error disappears |

ActorMapAvailable is a physical map/entity-pool guard, not a script Actor capability grant. GscVehicleMapCurrent likewise checks real map readiness; its name does not justify removing it. GscCampaignProgramCurrent already separates early declaration identity from consumed live-map identity. Reuse those boundaries.

**Next implementation NGR-0117B4S2:** introduce explicit item-call capability under the current declaration/Program identity, separate from Actor execution and live inventory authority. Wire it to the existing same-map item services and genuine lifecycle only after early handoff consumption/world readiness, before script start. Keep a copied/current owner across callbacks, exact flags, strict supported constructors, unchanged legacy/composed paths and real count-field ownership. Implement the selector and real GAME consumer together; do not publish an unused API. Verify selection order, retirement/map replacement, late refusal, stale entity/slot reuse and relevant R43–R57, compile changed modules, then perform one justified changed-frontier graph probe. This is available internal work, not an external BLOCKED task.

Rejected: arity widening, setting all old Training/carbine/Actor/vehicle switches, moving ready-map checks into the spawning phase, treating metadata as inventory authority, or filtering original functions. None was applied. Original dispatcher/type2 initializer comments were reused; no new whole-campaign census or GUI/RDP investigation.

## Verification

In the accepted x86 Native Tools prompt, from the repository root:

```powershell
python docs/optimization/native-game-runtime/evidence/iteration-0083/run_spawn_admission.py --build-dir build/native-game-runtime/repro-e85-spawn
```

Expected11 cases and SPAWN_RESULT passed/link_only=1. The published runner compiled the actual VM/Session/import TUs, captured their dependencies, ran its owned process and reaped it without timeout. Initial fixture linkage/canonical-path setup errors were corrected before the accepted run; production was unchanged. No new GAME build or ASan suite is needed for this read-only diagnosis; E0084 four-module PASS is reused and its GAME SHA reverified: `caa3854a1df23dd562a05d841121aae9bba6f738668af21d771fe750791f97ab`. Original binary/source/registration and full handler span hashes are pinned; raw commercial material remains private.

No game launch, full Training, original native execution or performance comparison this iteration. Technical83/count19, overdue Training70–72 BLOCKED E0071, last attempt69/passnull unchanged. Existing integration batch remains pending; no new production change was added to it. Return to implementation P1 next; this eleven-case diagnostic is complete and is not an open-ended testing-infrastructure task.
