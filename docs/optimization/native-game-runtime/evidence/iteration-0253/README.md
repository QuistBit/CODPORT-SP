# E0255 / iteration 0253 — original entity cache detachment and dead-object last reference

Parent `b2c673c814248123586c0fccec2ff4d4068af310`; production unchanged src **9b7046818bdf57bdb27b6a9b038ab18c2a3311a8**, GAME folder **4c30fa605a2bc76ee76fea4a383414e1ea8d4d5c**. **NCR-100A4E2 DONE bounded cache/object lifecycle; NCR-100A4E remains IN_PROGRESS.** V_ENTITY archive admission remains refused. [Native contract](NATIVE_ENTITY_INVALIDATION.json), [validation](validation-summary.json), [source manifest](SOURCE_MANIFEST.json).

## Actual GAME to ENGINE boundary

The matching original GAME teardown body20046200..20046524 calls through the captured102-DWORD script API slot50 at200e9a00. Actual call200464ba passes the entity-number word at gentity+6 and class0. It precedes the712byte gentity clear. A separate gentity+0x98 counter is saved and incremented afterward; its complete meaning/consumer ABI is not newly established, and it is not the tag7 VM object payload. Native GAME span, exact call, class-directory call and ENGINE spans are pinned by address/extent/SHA. Original bytes/disassembly remain private.

The actual slot target is **45f8f0**, not a guessed deletion method. When script state is active and a cached entity exists, it changes low object type13 to17, retains a temporary object reference, calls4688e0 to clean entity notification state, clears object children through45e430, releases the temporary reference, then removes the class/entity cache key through45f130. Key unlink reaches45ead0, whose tag7 payload-disposal branch releases the cached object reference. Outstanding Values can still retain the dead object row. Native object retention does not keep a live gentity/Actor allocation.

## Real original object lifecycle component

**2cases/configuration PASS plain and ASan-host**, warnings0. [Plain receipt](native-plain-receipt.json), [ASan-host receipt](native-asan-receipt.json), [fixture](native_entity_object_test.c).

The component executes actual native MT init45b670, VM/variable constructors462e30, writable class-directory constructor45f9b0, entity get/create/find, generic Value retain/release, actual entity invalidation45f8f0 and the actual object-row allocator. No object rows, roots or readiness flags are seeded by the fixture. The writable8byte class output row follows the real GAME class constructor call shape.

For one and two retained Value aliases, original object ID6 starts live type13. Entity invalidation detaches its cache key and leaves ID6 as dead type17 with extra-reference words0 and1 respectively. A new lookup for the same entity number creates a distinct live cached object ID7. Releasing all but the final old Value preserves the old row; the final real Value release makes that physical row available to the actual native allocator. The fresh cached object remains live and unchanged. This demonstrates separate object identity, dead-object retention and actual row reuse, rather than a synthetic free-list model.

Original instructions execute from a private copy of the pinned captured ENGINE image. Windows occupied preferred-address spans, so fixed-address attempts were rejected. The accepted component relocates614exact absolute operands and three explicit7entry tag tables (variable disposal, Value retain, Value release). Relative calls and all206decoded conditional-instruction byte sequences remain unchanged. No diagnostic branch, callback, allocator or notification function is replaced with a stub. Both compiled binaries contain the exact published relocation table. [Relocation metadata](native_object_relocations.inc) contains addresses/offsets only, no commercial code bytes.

ASan instruments the authored host only. Original machine-code memory accesses are **not ASan-instrumented**. Native constructors reset the cases; process memory release is not a full native VM shutdown or proof of every heap/reference disposal path.

## Qualified limit and decision

Both cases have no active notification/archive fields. They call the real4688e0 and take its real no-property exit. Its closed static body visits notification/thread/archived-wait owners and invokes467ae0 or45e5c0 where applicable, but those armed cancellation/unwind branches are not newly executed here. Original GAME teardown callbacks and campaign scripts are not executed by this component. There is no full original-game, shutdown, SAVE or active-notify-graph claim.

Fixed-address reservations, a NULL class output row and a missing disposal jump-table relocation were rejected fixture attempts. Actual GAME/native faults identified the required writable output row and third table; corrected final receipts are authoritative. No production code or original branch was changed to satisfy the fixture.

The owner gap is now concrete: original Values retain a VM object row that can be dead while the native entity is gone; fresh allocations must not acquire that identity. Port epoch/slot/generation values use a different representation. The next step is to demonstrate their complete typed identity/stale-value/field/notify mapping and implement supported archive ownership, without speculative Actor pins or a refcount added solely to resemble the original layout. Full-prefix refusal remains intact until that proof. Existing E0254 real held-entity Sessions and unchanged R43–R57 guards are reused; no redundant suite or game preflight.

## Build, performance and reproduction

Production/interfaces unchanged. Exact-source E0253 GAME reused:60TUs/link,2090existing warnings, dllEntry/vmMain, SHA **9523e3ae4772e5271b920d9ee9e7501651b88853be25ddaa30fd10da346e2945**. No new distribution, actual game/audio run, timing series or speed claim. Per-process CPU/wall/memory fields in receipts are accounting for this bounded native component, not a whole-server benchmark. Frozen FS/server-owner/OFF proposals and user E0185 archives are preserved;50ms/20Hz unchanged.

In an x86 MSVC developer environment, with the matching private E0078 captured image:

```powershell
python docs/optimization/native-game-runtime/evidence/iteration-0253/run_native_entity_object.py --root . --image <private-ENGINE-memory-image.bin> --build-dir build/native-game-runtime/entity-native-plain
python docs/optimization/native-game-runtime/evidence/iteration-0253/run_native_entity_object.py --root . --image <private-ENGINE-memory-image.bin> --build-dir build/native-game-runtime/entity-native-asan --asan
```

Use a new build directory. The supplied runner rejects other image SHA/size, bounds/reaps its owned process, and requires warning-free build/function PASS. The actual run used the private supervisor with the same compiler/launch commands; the public wrapper is supplied for reproduction and syntax-checked, not counted as another execution. Raw image/EXE/dumps stay private.

Next: NCR-100A4E3 / P1/P4: map the port typed entity identity to the demonstrated native dead-object lifetime, then implement the supported archive ownership. Reuse E0255 real native cache detach/type13-to17/last-reference reuse and E0254 real held-self/foreign Session cases. Trace current compact/classic entity identity, stale isdefined/equality/receiver handling and actual GAME free/state/notify consumers under R43-R57 deletion/reuse rules. Establish whether the full nonreused epoch/slot/generation tuple owns all required identity without an external heap edge; do not invent a refcount or pin a live Actor/Task as a substitute. With that proof implement callback-free typed capture/restore validation, preserving legitimate stale values and current provider/reentry semantics. Verify actual selected/control Session resume/cancel/alias/delete-reuse/epoch/OOM and GAME for changed code. Full armed original notify/endon/archive cancellation remains unexecuted pending integration, not accepted from empty-field cases. Do not repeat fixed-address attempts, MT/init/refcount grid, idle Session bypass or GUI preflight. Queue off/raw SAVE/FS-server-owner-OFF unchanged.
