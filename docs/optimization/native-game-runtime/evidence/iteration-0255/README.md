# E0257 / iteration 0255 — retire exact entity fields after committed R204 deletion

Parent `11f4b7b8e91d082aa25188a3ac396be8314890d7`; accepted src **3ea2cbe8305ece13f1f2662cb49d0b81723f1c43**, GAME folder **b151204aefe27263a07d5ba5d986d23d3b0f524a**. **NCR-100A4E4 DONE for the selected R204 route.** [Patch](committed-entity-field-retirement.patch), [boundary/root contract](FIELD_RETIREMENT_CONTRACT.json), [source/dependency manifest](SOURCE_MANIFEST.json), [validation](validation-summary.json).

## Original gap and actual boundary

E0255 pins original API50: mark cached entity object dead, clean notification/thread owners, clear child variables, then release/unlink the cached entity reference. E0256 established that the current port's entity tuple owns identity while Runtime StateFields independently own field Values/array roots. Previously those fields survived entity deletion until Runtime free, retaining otherwise unreachable arrays and creating an extra COW alias. No native allocator/type/grid or GUI work is repeated.

The production R204 path already has a usable boundary: its host callback has returned, borrowed request/services are unchanged, current Task/map/clock lease is valid, host accepted exactly1, death was delivered, the exact old allocation was proved absent through provider/current exit fences, and actual owned MAIN retirement succeeded. Only then is the new field-root commit called. Field/inheritance/method reentry is guarded; existing array staging does not dispatch GSC after obtaining its private scratch loan. No field pointer or foreign provider loan is retained across this commit.

## Production change

Three private files,18insertions/2deletions. gsc_vm_state.inc adds state_fields_retire_entity, using the existing high-water scan and canonical complete identity comparison. Only used V_ENTITY rows with the old epoch/slot/generation are zeroed. No field index moves and no encoded bound is shrunk. Inline legacy Values need no string/heap destructor; removing their owning records drops direct GC/COW roots. Live array aliases, Task/Frame/archive operands, unrelated entities, level/struct/other owner rows and allocation capacity retain their existing lifetimes.

gsc_vm_delete_transactions.inc invokes that helper after successful owner-thread retirement, before releasing the transaction scope. It adds no callback, allocation or fallible validation after commit. gsc_vm_state_arena.inc updates the old never-reclaim policy comment to describe this narrow proved exception. No checks are removed and no API/layout/selector is added.

**This changes the already-selected R204 deletion route in both queue modes.** Archive queue selection remains off in GAME/Session; that does not make the R204 behavior change inactive. Broader GAME/legacy/free consumers are not automatically routed through this helper.

## Before/after on real Session/VM source

[Before receipt](baseline-receipt.json):2real Sessions, control and selected archive. Authored source creates orphan/shared array fields and a string on the foreign entity, keeps the shared array in level.saved, starts a real death waiter and entity endon child, then deletes through public R198/R204 services while the parent holds stale entity aliases. Old behavior retains all3field rows, orphan root1 and shared reference count2; subsequent indexed mutation detaches by COW.

[Candidate plain](fields-plain-receipt.json), [ASan](fields-asan-receipt.json), [fixture](field_retire_test.c): **6Sessions/configuration PASS**, warnings0.

- Both queue modes now zero exactly the3old rows. Real GC root traversal no longer marks the orphan array, and real COW reference counting sees only1remaining shared-array owner. Natural level.saved indexed mutation preserves the same array ID; saved data remains correct.
- The death observer resumes after free, reads the surviving alias, and the entity endon child/archive cancels without effect996. The exact effect sequence is60,70,71,101,88,90,89,91,111. Held old entity aliases preserve identity and stay stale; fresh generation writes new fields using freed slots.
- A real bootstrap seed hook first creates a field for the previous generation on the **same slot**. The host allocation birth happens only after that hook returns. Current-generation deletion preserves that previous-generation record and all unrelated used rows byte-for-byte; it does not sweep by slot or purge every stale owner. These fields are created through script, not hand-filled StateField records.
- Original fields remain present throughout actual host/death/current/absence callbacks. A pre-commit host refusal, a notified host leaving the allocation alive, and public Session reentry preserve the pre-commit ownership rule and cause normal terminal release. A first later-allocation OOM observes already committed row retirement and unchanged unrelated storage, then safely releases Runtime/root. Retirement itself allocates nothing.

The host simulates provider free/rebirth around genuine Session/VM services. This is not execution of GAME G_FreeEntity/Actor teardown. Runtime, Tasks, scripts, selectors and queue roots are actual production objects; no readiness/busy fields or synthetic StateFields are manufactured. Direct root traversal and natural COW effects are measured functionally; no threshold is changed and no new forced GC-compaction run is claimed. Existing collector/GC/COW code remains unchanged.

## Limits, compilation and integration

Only direct entity-owned StateField records are retired at this proved R204 boundary. Unreachable array containers remain until normal collection; struct/other-owner records keep existing lifetime. This does not reconstruct recursive native object release, all entity-free callers, full armed original notify/archive cancellation, R203 surviving Actor children or disk SAVE. Native E0255 and unchanged E0256 archive/identity evidence are reused. Existing R43–R57 ownership guards remain intact.

Fresh GAME **60TUs/link PASS**,2090existing warnings, dllEntry/vmMain. SHA **ab33333237807f245c546bdb53d1735f8cb8836dd226d5bd28771d51072de37a**, not distributed. Public/private ABI/layout unchanged. No game/original/audio run or timing/speed claim; receipt CPU/wall/memory fields are component-process accounting. Functional root counts show the architectural lifetime change, not measured whole-server improvement.50ms/20Hz, raw SAVE refusal and frozen FS/server-owner/OFF/user E0185 artifacts remain unchanged.

In an x86 MSVC developer environment with local original Steam ATR metadata:

```powershell
python docs/optimization/native-game-runtime/evidence/iteration-0255/run_field_retire.py --root . --build-dir build/native-game-runtime/field-retire-plain
python docs/optimization/native-game-runtime/evidence/iteration-0255/run_field_retire.py --root . --build-dir build/native-game-runtime/field-retire-asan --asan
```

Use new build directories. Original metadata is temporary/private and removed; hashes only are published. --baseline is for the prior source with retained stale fields. Before fixture/source snapshots are private and hashed in SOURCE_MANIFEST; final candidate includes the additional same-slot/previous-generation preservation witness.

Next: NCR-100A4E5 / P1/P4: map actual R198 legacy-delete and GAME entity-free/Actor-retirement consumers to VM/Session field owners before extending retirement. Reuse E0257 exact-field helper and native API50 order; no new native/GUI fixture or global stale-field scan. Establish which live GAME routes already use R204, which free during Session callbacks/Frame loans, and where current exact allocation identity is available before reuse. Integrate only a demonstrated missing caller with proper notify/field/MAIN order. A required facade/interface change must be a separate reviewable patch with actual borrow/current/retirement contract; never reenter a public busy Session method from a host callback or blindly route all legacy frees. Verify real consumer, epoch/slot reuse/reentry and array roots; compile changed consumers. Keep frozen FS/server-owner/OFF separate, queue off/raw SAVE; other opaque/recursive object owners, R203 survival and full native armed graph pending.
