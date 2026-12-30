# E0259 / iteration0257 — actual GAME free with public Session field roots

Parent `b6531c7d194dee479f7eb09eb876e003c492a34b`; unchanged src `3ea2cbe8305ece13f1f2662cb49d0b81723f1c43`, GAME `b151204aefe27263a07d5ba5d986d23d3b0f524a`. **NCR-100A4E6A DONE; parent NCR-100A4E6 remains IN_PROGRESS for its separate facade patch.** [Contract and limits](GAME_OWNER_CONTRACT.json), [actual compiler/link/runtime receipt](component-receipt.json), [source/object/symbol provenance](SOURCE_MANIFEST.json), [validation](validation-summary.json).

## Question and minimum check

E0258 established source visibility and missing owner boundaries but had not executed GAME collection/free together with a real Session field owner. The new risk is whether this actual producer/consumer path preserves the stale roots independently of the already tested primary R204 route. One bounded plain component using production code suffices for this baseline; no full game, native original machine-code repeat or GUI preflight. The next step returns directly to the shared facade implementation.

## Actual production path

Link all60 GAME objects:57unchanged E0257 objects and3bridges containing the unchanged production `g_spawn.c`, `gsc_session.c` and `gsc_fixture.c`, plus one authored main. Bridges only expose the actual map classifier prefix and read-only Runtime/field/GC inspection. They do not replace allocation, lookup, free, VM dispatch or Session lifetime. Link-map witnesses bind `G_Spawn`/`G_FreeEntity` to `g_utils.obj`, capture to `g_cod1_entity_host.obj`, public Session operations to `gsc_session.obj` and read-only root inspection to `gsc_fixture.obj`.

The strict ENGINE import adapter supplies explicit single-player cvar input to actual `G_RegisterCvars`, the eight-byte original Training BSP classifier read, empty spatial unlink and real test-owned callback faults. Only three canonical cold GAME context assignments are made. Actual classifier and public EntityMapBegin/MapReady establish readiness; no private ready/owner/Task/StateField flags or rows are manufactured. Two authored bodies use actual `G_Spawn`/`G_NewString` and the sound_blend classname. This is the ordinary helper-compatible body prefix, **not vehicle construction or a loaded world**.

Actual GAME classname collection publishes those full allocation identities. A public Session results/arrays constructor, load, stack selector and start execute authored GSC. The script creates three fields on one entity (orphan array, shared array, string), one unrelated entity field and a surviving level array alias, then sleeps. Read-only inspection uses the real collector root/graph traversal and COW reference walker, not a model implementation.

## Result — three new plain processes PASS

| Actual action | Verified result |
| --- | --- |
| Normal free and natural slot reuse | Old generation becomes stale; actual G_Spawn returns same slot/new generation. Session resumes. Old3fields and orphan root1/shared refs2 remain; unrelated field1 and replacement fields0. |
| Recursive free/reuse inside real unlink import | Inner G_FreeEntity retires old allocation and G_Spawn replaces it. Outer free preserves the new generation; same Session/root findings and successful resume. |
| MapEnd during real unlink import | Real epoch invalidates while the public Session still owns its Runtime. Old/unrelated field roots remain until explicit Session destroy. No claim of full body byte equivalence or active global Session teardown. |

Before and after actual external GAME free: **old fields3, orphan marked/direct root1, shared references2**. This confirms the missing field-owner bridge on a real primitive GAME path; it does not authorize direct clearing at Actor sidecar release or free entry. Every source lease is released exactly once, and each public Session destroys successfully. No new ASan run: these linked GAME objects are uninstrumented. Existing E0257 six plain/six ASan primary R204 cases are reused only for their unchanged boundary, not as evidence for this new external GAME route.

The classifier resource comes from `pak4.pk3` (SHA256 `0c8b9cae5f76fe2fedb48f53f7b1b38b7af315d84bf2f092ab7883129c7ce73b`), maps/training.bsp size18429320. Only8private bytes are consumed; prefix SHA256 `6c04a72f578f806e9b93509ebc69cfc275fc3251a5a6570268a610f927f471e7`, verified against the existing original PK3 pin. Temporary resource removed; no commercial bytes published.

## Build, limits and reproduction

Component EXE SHA256 `6a90645647e2e6949d2076de5cc60699ea7938d85aa74e9dd4bf1ce5f757a720`; compiler/owned timeout/reap receipts and exact wrappers/objects are sealed. Earlier fixture assumptions were corrected before acceptance: use real cvar registration, and inspect the canonical Value.array member. Unchanged successful wrappers were reused within this probe. No production source, interface or module changed; accepted E0257 GAME DLL SHA `ab33333237807f245c546bdb53d1735f8cb8836dd226d5bd28771d51072de37a` remains60TU/link PASS with2090existing warnings. No new production DLL/distribution, CPU/wall A/B, full server speed, campaign, original armed notify graph or SAVE claim.

In an x86 MSVC developer environment with the existing E0257 build and local Steam installation:

```powershell
python docs/optimization/native-game-runtime/evidence/iteration-0257/run_game_field_owner.py --root . --build-dir build/native-game-runtime/game-field-owner
```

Use a new directory. This is an addressed component runner, not new general P0 infrastructure. It owns a fixture Session, not the global mode43/R243 time-root/vehicle/DObj/controller owner. Those contracts and child notify/MAIN retirement must be tested in the patch stage. Frozen FS/server-owner/OFF and E0185 distributed artifacts remain unchanged.

Next: NCR-100A4E6B / P1/P4: implement the separate reviewable per-entity invalidation facade patch. E0259 now qualifies actual GAME classname collection/G_FreeEntity with public Session and real array-field roots; reuse that addressed bootstrap and E0257 current R204/time-root cases, not another harness or GUI preflight. Add a lexical child-retirement capability under the existing R204 VM/Session transaction, using a complete copied child identity and real current map/clock/Task serial. Preserve primary one-shot death; child death must precede its actual free, then prove exact absence and retire child MAIN/fields with no callback/allocation across the commit. Wire the actual vehicle helper loop explicitly; no generic hook or public busy Session reentry. Test primary/child/unrelated/replacement roots, observer/endon, incomplete/partial free, refusal/reentry/OOM and real consumers; compile all affected VM/Session/GAME ABI users. Keep the interface in an isolated patch until qualified. E0259 bare fixture Session is not the global mode43 Session or vehicle/DObj/controller owner: do not infer those contracts from it. Legacy/world/teardown stay separate; queue off/raw SAVE/frozen FS-server-owner-OFF unchanged, no opaque/recursive GC/R203 survival/full original armed graph claim.
