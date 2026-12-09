# E0254 / iteration 0252 — real held entity operand; native script-object owner gap

Parent `30da6c81cfec011c4014301a86c4fd802d29bff1`. Production **unchanged**: src `9b7046818bdf57bdb27b6a9b038ab18c2a3311a8`, GAME folder `4c30fa605a2bc76ee76fea4a383414e1ea8d4d5c`. **NCR-100A4E1 DONE diagnostic; entity archive admission remains HELD, parent NCR-100A4E IN_PROGRESS.** [Ownership contract](ENTITY_OBJECT_OWNERSHIP.json), [source/dependency manifest](SOURCE_MANIFEST.json), [validation](validation-summary.json).

## Question and concrete result

Can a real prepared Session hold an entity operand over a nested timed wait, and does the current private queue refuse it before allocating? Yes. Authored diagnostic sources execute `consume(waiter(),self)` from an actual initial-stop entry and `consume(waiter(),getent("foreign","targetname"))` from the actual configured map root. These are not edits to original GSC. Genuine reverse argument evaluation holds V_ENTITY while waiter is suspended in the second Frame. A real getent checkpoint observes executing_task/serial and the existing bottom operand before wait; later checks use that exact provenance. It never writes Task/readiness/busy/queue flags or calls an idle Session-owned Runtime directly.

**6Sessions per configuration plain+ASan PASS**, new compiler warnings0. [Plain receipt](entity-plain-receipt.json), [ASan receipt](entity-asan-receipt.json), [fixture](entity_operand_test.c), [runner](run_entity_operand.py):

- Initial-stop control preserves the actual retained MAIN, two Frames, one held entity operand and the real due bucket. Normal resume invokes setorigin with7. A separate public killanimscript notify cancels the real suspended task before7; subsequent frames produce no effect.
- Selected initial-stop reaches the same source checkpoint, then refuses **timed-wait archive capture refused** with zero allocations of the actual one-cell archive size. It publishes no partial effect, destroys the failed Session Runtime and releases the real time-root.
- Configured map control has an independent map Task without an Actor execution certificate. Normal continuation writes7 then91 to the foreign target. Between waits, an authored host provider first invalidates that target then replaces the same slot with a new generation. The old held reference remains stale; isdefined follows the real VM validator, reports90 through the separate probe, and a fresh lookup writes91 only to the replacement. Task birth/time-root remain current.
- Selected configured-map source also reaches the actual held-entity checkpoint and refuses the complete prefix with zero archive allocations, followed by terminal root release.

The foreign provider mutation is an explicit component fault/model, **not an execution of actual GAME G_FreeEntity or proof of original entity-object semantics**. The preallocation conclusion combines actual allocator accounting/checkpoints with the unchanged production loop that validates every operand before allocating/retaining. No entity archive is created or restored in these selected cases; restore/delete/notify equivalence for such an archive remains unaccepted.

## Original ownership, newly qualified boundary

Reuse E0078 actual API/lookup, E0240 argument lifetime and E0241 native archive contracts. Six additional closed native ENGINE bodies and both7-entry type dispatch tables are pinned by address/extent/SHA in ENTITY_OBJECT_OWNERSHIP.json. Only metadata and conclusions are published; original bytes/disassembly stay private. This is static qualification, no new original process or relocated function execution.

Original Value is8bytes; an entity is a tag7 **VM object ID**. Actual add-entity API21 at46a630 gets/creates the class/entity cached object, publishes its ID and increments the object-row reference word. The object has its own12byte row/refword/metadata/entity-number storage and a linked variable-ID directory. It is not a native gentity pointer or a port epoch/slot/generation tuple.

Generic Value retain tag7 goes to45ec7d and increments that row's refword. Generic release tag7 goes through45eced to45eb70. A positive refword is decremented; the zero case temporarily increments it, clears child variables through45e430, releases the temporary reference, then sends the row to45e920 for recycling. The latter puts the row back on the directory-linked free list; the closed recycler has no generation increment.45e8b0 returns a **row address**, and the existing entity get/create routine derives the numeric ID separately. No inferred ID-return ABI is used.

Native archive capture467a20 transfers/copies type+payload cells without an observed per-cell retain loop, while retaining a root/local owner. That does not make an unowned port identity an original retained script object. Full cache detachment/entity invalidation, outstanding Value references across GAME free, object-field/notify/endon cleanup and last-reference/reuse behavior are still open. In particular, object reference retention must not be interpreted as preserving a live Actor/gentity allocation.

## Current port and decision

Port GscEntityRef is a16byte value with map epoch, slot and allocation generation. Compact make/read/copy copies it; copy/clear retains/releases strings, with no independent VM entity-object record. Runtime state/receiver paths use real provider and Task/map certificates. GAME Born increments generation and refuses wrap; SameAllocation checks epoch/generation/inuse. The existing actual GAME lifecycle test covers free/reuse/epoch/reentry under its documented Engine adapter boundary; its source and historical R43–R57 guards are unchanged and are not re-executed or reinterpreted as original object retention.

Task retained_owner_refs/retained_archive_refs pin Task/local-frame storage. An Actor execution certificate protects execution authority. Neither is the independent owner of a foreign entity operand. Therefore **a mechanical V_ENTITY allowlist is rejected before implementation**, and no speculative Actor pin or refcount is introduced. This is a concrete internal ownership frontier for further reconstruction, not a graphics/toolchain/user-approval blocker. Production remains compilable and its accepted optimizations stay intact.

## Compilation, reuse and limits

New fixture compiles the actual production VM/native/Session consumers in plain+ASan. Initial fixture-only mistakes (reversed stack_value_read arguments, then an inline Task-location assumption) were rejected privately, corrected, and replaced by actual source provenance; final warning-free receipts are authoritative. No production code was changed to satisfy the fixture.

Exact-source E0253 GAME is reused:60TUs/link,2090existing warnings, dllEntry/vmMain, SHA **9523e3ae4772e5271b920d9ee9e7501651b88853be25ddaa30fd10da346e2945**. No rebuild or unchanged archive/R43–R57 suite rerun is justified by this diagnostic-only change. No new distribution, actual game/original/audio run, timing series, speed claim, native SAVE or full campaign acceptance. Private queue remains off in GAME/Session; surviving R203 children, wider sequence/unowned entry and other opaque values remain separate unresolved boundaries. Frozen FS/server-owner/OFF proposals and user E0185 archives remain unchanged. Simulation stays50ms/20Hz.

```powershell
# Use an x86 MSVC developer environment; from the repository root.
python docs/optimization/native-game-runtime/evidence/iteration-0252/run_entity_operand.py --root . --build-dir build/native-game-runtime/entity-check-plain
python docs/optimization/native-game-runtime/evidence/iteration-0252/run_entity_operand.py --root . --build-dir build/native-game-runtime/entity-check-asan --asan
```


Build directories must be new. The runner temporarily reads pinned original generic_human/mg42 ATR metadata from the local Steam install and removes temporary copies. No commercial bytes enter the evidence.

Next: NCR-100A4E2 / P1/P4: close actual native cached entity-object invalidation before choosing an archive owner. Reuse E0254 six closed ref/object bodies, E0078 API/lookup pins and E0241 archive transfer. Identify the real GAME entity-free to ENGINE import/target and follow cached class/entity directory detachment, metadata invalidation, notify/endon/field cleanup, outstanding Value references and final object-row reuse. Distinguish VM script-object retention from Actor/gentity allocation; never pin an Actor or use Task refs as a substitute. Implement a general entity archive/value owner only after that lifecycle is demonstrated; preserve full-prefix preallocation refusal meanwhile. Existing real held-self/foreign Session cases need rerun only for changed owners or semantics; no repeated depth grid, native numeric audit, idle Session bypass or GUI preflight. R203 surviving Actor child remains separately blocked; queue off/raw SAVE/FS-server-owner-OFF unchanged.
