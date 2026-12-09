# E0258 / iteration0256 — actual GAME entity-free and VM field owners

Parent `21116654f647e70cb5453f1635a4c7d3cdccf799`; unchanged src `3ea2cbe8305ece13f1f2662cb49d0b81723f1c43`, GAME folder `b151204aefe27263a07d5ba5d986d23d3b0f524a`. **NCR-100A4E5 DONE as a bounded consumer/owner diagnostic.** No production code, ABI or selector changes. [Owner map](ENTITY_FREE_OWNER_MAP.json), [complete syntactic inventory and source anchors](SOURCE_OWNER_AUDIT.json), [input hashes](SOURCE_MANIFEST.json), [validation](validation-summary.json).

## Finding

The E0257 retirement helper has one actual caller: successful `delete_transaction_invoke`, bound to the copied primary `lease.owner`. GAME modes41/42 select legacy R198; mode43 selects R204 only with the captured DELETE capability. The mode43 dispatcher covers loop FX, vehicles and ordinary/admitted Actors through the same primary transaction. Legacy R198 `EntityDeleteInvoke` calls actual `G_FreeEntity` under a borrowed current lease but supplies no death/MAIN/field-retirement service. Changing only its post-return field handling would omit the native death-before-free order.

An additional concrete gap exists inside the selected R204 route: vehicle resource teardown frees its sound helper identities at `g_cod1_vehicle_delete.inc:78`, while the VM transaction and zero-argument `notify_death` still bind only the primary vehicle. The constructor gives helpers the `sound_blend` classname. Existing `EntityLookupArray` publishes matching in-use full identities, and `EntityValidate` checks readiness/allocation rather than filtering that class. Thus helpers have no source-enforced VM-invisibility guarantee. **This establishes a missing owner boundary, not a reproduced campaign failure or proof that current original scripts assign fields to those helpers.** No helper field/notify behavior is accepted by the primary-only tests.

## Actual free and borrow boundaries

| Consumer | Current ownership and consequence |
| --- | --- |
| R204 primary | Session busy, VM native method active, borrowed transaction current lease. E0257 commit follows host/death/current/absence/MAIN proofs for this one identity. |
| R198 legacy | Session busy with `SessionPlayerLease`; no public Session reentry is legal. No field cleanup or death service on the legacy branch. |
| Nested vehicle helpers | Exact `refs[1..2]` and phase witnesses exist before reuse. Primary capability cannot name a child; needs its own qualified per-entity operation. |
| World/event/launch/item frees | Actual `G_FreeEntity` captures full `cod1FreeRef` before the first engine trap. Callers include delayed think pointers, event expiry, item consumption/eviction and launch removal; not all are script callbacks. |
| Native frame | Real vehicle frame scope requires idle Session **and open VM frame generation**. This differs from a quiet closed Runtime and from an active Session host call. |
| Factory rollback / shutdown | Preparation can still own Session borrows. `GscTestDrop` retires Actor prefix/native bodies before Session destruction; some cleanup follows Runtime retirement. Preserve these actual phases. |
| Actor component release | `G_Cod1ActorRelease` retires DObj/spatial/Actor sidecars, then returns without clearing the gentity. `ActorRetireEntity` is not proof of entity deletion and must not clear its live script fields. |

`G_FreeEntity` has early `neverFree` exits and fallible guards after `G_Cod1EntityFree`, including loop publication and vehicle phases. Entry, spatial unlink or sidecar success cannot be treated as the final body-free commit. The function owns the copied old identity before trap callbacks; `G_Cod1EntityBorn` also has the previous identity before incrementing generation. Neither currently owns the Session/Runtime field table. A blind global hook would conflate active host, idle open-frame, unpublished rollback and dead-Runtime cleanup.

## Verification and acceptance limits

The reproducible source audit passed **20 reviewed order/absence proofs** and inventories112 direct call occurrences,36 indirect references,2 declarations and1 definition across44 source files. Comments and strings are excluded. Remaining RTCW/world call sites are catalogued, not individually executed or campaign-reachability certified.

Source and tools are unchanged. Reused E0257 GAME:60TUs/link PASS,2090existing warnings, exports `dllEntry`/`vmMain`, SHA256 `ab33333237807f245c546bdb53d1735f8cb8836dd226d5bd28771d51072de37a`. Its6plain+6ASan actual Session cases remain valid for the primary field-retirement boundary. They **do not** test the newly mapped GAME helper/world consumers. No new executable component, original, GUI/audio or full Training run; no CPU/wall measurements or speed claim. Frozen FS/server-owner/OFF proposals, raw SAVE guard and distributed E0185 archives are unchanged. No new build was distributed.

Reproduce the source map (new output directory):

```powershell
python docs/optimization/native-game-runtime/evidence/iteration-0256/audit_entity_free_owners.py --root . --out build/native-game-runtime/free-owner-audit
```

## User log identity check

The supplied private log is264105bytes, SHA256 `086a70abf05af59b59ddf614dae97d891b0ae1f7114bf6881cad5080db720dc1`: byte-identical to the already addressed E0183 witness. It still records the original3800 refusal; later `OPT_FRAME failed=0` is not recovery. No new game attempt/fullpass was registered and no private log was copied into Git. E0185 repaired-DLL user acceptance remains pending.

## Next accepted work item

NCR-100A4E6 / P1/P4: prepare a separate reviewable per-entity invalidation facade patch for the demonstrated R204 vehicle helper free gap. Use E0258 owner map: real sound_blend children are visible through current classname collection, but current R204 request/services bind only the primary owner. First qualify a real GAME collection/free consumer with Session/root/array-field owners, then add a borrowed capability for exact child death and committed field/MAIN retirement under the current transaction. Preserve primary one-shot death, notify before free, full epoch/slot/generation, child/primary partial-failure rules, current map/clock/Task serial and callback-free/no-allocation field commit after proved free. Compile actual VM/Session/GAME consumers and check helper/primary/unrelated/same-slot replacement roots, observer/endon, reentry/refusal and OOM. Keep the interface change in its own patch until qualified; no public busy Session reentry, fabricated readiness/flags, global stale scan, automatic generic-hook activation or fixture-only implementation. Legacy R198, external world frees and teardown remain mapped distinct follow-ups; component Actor release is not entity deletion. Queue off/raw SAVE/frozen FS-server-owner-OFF unchanged; other opaque/recursive owners, R203 surviving children and full native armed graph pending.
