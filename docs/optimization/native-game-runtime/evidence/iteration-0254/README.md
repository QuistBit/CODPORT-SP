# E0256 / iteration 0254 — owned entity identity in the private wait archive

Parent `b975035b22d52aaa2c9fd96a8fad2fec3566a652`; accepted src **117e1f66d347aa55789853df34b2bbad9226d87e**, GAME folder **0e6b9f64a7b3efd0f7a33ddcb26230bf0a7dbc09**. **NCR-100A4E3 DONE in the private component profile.** [Patch](owned-entity-archive.patch), [ownership mapping](ENTITY_ARCHIVE_OWNERSHIP.json), [source/dependency manifest](SOURCE_MANIFEST.json), [validation](validation-summary.json).

## Ownership established before implementation

E0255 demonstrates that original tag7 Values retain a distinct VM object ID even after the underlying entity is invalidated. Same-number replacement creates a different object, and the old physical row is reusable only after its last Value release. That protects identity; it does not pin a live Actor/gentity allocation. No original MT/type/refcount grid is repeated here.

The current port already represents that identity differently: legacy Values, compact cells and Frames own an inline16byte epoch/slot/generation tuple. GAME epochs/generations never wrap into an earlier incarnation. Copying/clearing an entity cell has no pointer, interner, array or struct-arena edge to retain. Runtime StateFields are separately owned records keyed by the complete identity; array GC/COW sees those records independently of entity operands. Original reusable object IDs need reference retention to avoid reuse; this complete tuple cannot become a replacement allocation. Adding a speculative Actor pin or refcount would supply the wrong owner.

The existing producer validates nonzero epoch/generation and current host allocation before publishing an entity. Existing R96 equality/filter paths compare the complete tuple without dereferencing a provider. isdefined and receiver/Task authority validate liveness on use. A stale operand may remain a legitimate identity while isdefined returns false; only a stale receiver/owner authority retires or refuses execution. These are existing semantics, now preserved across archive storage.

## Accepted production change

One private file,7lines: stack_wait_archive_value_valid admits V_ENTITY when entity capability is selected and epoch/generation are nonzero. The existing capture transaction still validates the complete operand prefix before allocation, then copies the whole cell; restore retains its Runtime/Program/Task/frame/time-root/queue checks. There is no host callback or liveness query in entity capture/restore, no slot-only identity, new heap owner, Actor allocation pin or public API. Other opaque kinds still refuse. Public/private layouts and DLL exports are unchanged.

Stale identities must not be rejected just because the provider is gone: that would change a held old Value into a failure of otherwise valid level-owned continuation. They also must not resolve to a newly allocated entity in that slot. The source mapping and actual alias/delete/reuse cases establish why this admission is supported, rather than a mechanical type allowlist.

## Real Session/VM evidence

[Before receipt](baseline-receipt.json):4real prepared Sessions on the prior source. Self and two-alias foreign controls run meaningful original VM operations, while selected prefixes refuse before archive allocation0. Before-source/fixture snapshots are retained privately and hashed in SOURCE_MANIFEST.

[Candidate plain](entity-plain-receipt.json), [ASan](entity-asan-receipt.json), [fixture](entity_owner_test.c): **13Sessions/configuration PASS**, new compiler warnings0.

- Actual initial-stop self archives its operand and resumes to effect7. Public killanimscript cancellation releases the actual archive; later frames emit no effect.
- Configured map root holds two aliases during a nested wait. Both archive cells keep the exact tuple; normal control/selected output88,7,91. Provider invalidation and same-slot/new-generation replacement leave old aliases equal but undefined; fresh lookup differs and alone receives a write:88,90,89,91. With no replacement output is88,90 and no foreign write occurs.
- A genuine R243 child script invokes delete through the real public R198/R204 Session/VM transaction while the parent aliases are suspended. The actual death service runs before the authored host frees its provider allocation. After the transaction returns, host slot rebirth increments generation. Both control and selected produce88,90,89,91; selected parent operands stay independently archived through deletion. The selected legacy-delete route is an explicit unexpected-call failure witness and is never invoked. No Session busy/ready flag is forged.
- First archive allocation OOM observes the original two live operands/Frames/queue and publishes no partial archive. Restore OOM observes the still-owned two-cell archive before dequeue, with no partial replacement StackTask. Ordinary public Session failure drops Runtime/time-root safely. Map-certificate retirement also drops the archive/root.

Task provenance comes from a real getent checkpoint inside the authored source before wait, not a guessed Task scan. The source uses actual public factories/selectors/root birth and current/exclusive frame calls. Fixture provider mutation is explicit: these are production Session/VM deletion services with an authored host allocation, **not execution of GAME G_FreeEntity or proof of a full original Actor lifecycle**.

The added delete fixture initially omitted its required R198 entity-operation selector; the real public selector was added. Its initial assumed request timestamp25 was also incorrect: both routes observe actual request/VM time50 while queue cursor is25. The final assertion uses the actual VM clock; no production clock or wait behavior was changed. Earlier11case receipts and rejected fixture attempts stay private; final13case receipts are authoritative.

## Remaining state ownership difference

Original API50 clears entity object children immediately. Current Runtime-owned stale StateFields and their array roots can remain until Runtime free. This is a confirmed separate architectural difference, not an external edge in a copied entity tuple. The archive change preserves the current field lifetime; it does not claim that original field retirement is restored. The next task retires only exact old-identity fields at a proved committed-deletion boundary, preserving unrelated/replacement data and live callback borrows.

## Build, performance and acceptance limits

Fresh GAME **60TUs/link PASS**,2090existing warnings, exports dllEntry/vmMain. SHA **8aeee62d2e5dd098ad10ae86069ec6db77c947851b60c124f6a14290c7a79689**. Build includes the changed production file and all actual consumers; module is not distributed. Existing numeric/string/array/function/caller/root/GC/COW results are reused because their branches and ownership did not change; new entity source/deletion/OOM cases cover the changed type domain. No redundant native pool, unchanged suite or GUI preflight.

No performance optimization/timing series or speed claim. Per-process CPU/wall/memory fields in receipts are component accounting only. GAME/Session do not activate the private archive queue. Full original armed notify/endon/archive cancellation remains unexecuted beyond E0255's stated empty-notify domain; general Actor/R203 surviving child, state-field retirement, other opaque owners and disk SAVE remain pending.50ms/20Hz, raw SAVE refusal, frozen FS/server-owner/OFF proposals and user E0185 archives are preserved. No commercial bytes published.

From an x86 MSVC developer environment, using the local Steam original ATR metadata:

```powershell
python docs/optimization/native-game-runtime/evidence/iteration-0254/run_entity_owner.py --root . --build-dir build/native-game-runtime/entity-owner-plain
python docs/optimization/native-game-runtime/evidence/iteration-0254/run_entity_owner.py --root . --build-dir build/native-game-runtime/entity-owner-asan --asan
```

Use new build directories. Original ATR files are copied only into a private temporary directory and removed; evidence contains their hashes only. The --baseline option is for the prior source, where entity admission still refuses.

Next: NCR-100A4E4 / P1/P4: restore exact-identity entity StateField retirement at a proved committed deletion boundary. E0256 source mapping confirms Runtime-owned stale StateFields/array roots currently remain until Runtime free; native API50 clears object children immediately. Reuse E0255 native field-clear contract and E0256 actual Session/VM scripted delete source, not a new native/GUI fixture. Trace existing state arena bounds/index/GC/COW and deletion/reentry owners, then retire only fields of the exact old epoch/slot/generation after notify and proved free; never clear a live or replacement entity, unrelated fields, held Task operands or borrowed state before callbacks finish. Verify successful/refused deletion, observer/endon semantics, slot reuse, field/root release, arrays/GC/COW, OOM/reentry and changed GAME. Preserve archived stale entity identity/equality and owner-bound retirement. Generic GAME frees beyond this proved route require their own consumer mapping; no global per-tick provider scan or shared ABI workaround. R203 survival/full original armed notify graph pending; queue off/raw SAVE/FS-server-owner-OFF unchanged.
