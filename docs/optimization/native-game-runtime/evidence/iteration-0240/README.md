# E0242 / iteration 0240 — argument owners at publication

Parent `366daddb0a9ef0ccddd8b3745318a9178392274c`; active src `79991b77caad96c7e8fee48d73e122eca62f3bef` / tools/GAME unchanged. **NCR-100N3 DONE in the admitted publication/ownership domain: retain the existing roots and callback fences.** No production mismatch or justified early-release optimization was established.

## The publication boundary

The E0241 follow-up contrasted native first output with port host return. That comparison needed a correction: a handler's local C `Value result` is not yet a VM publication. In `stack_call`, the handler computes that private result while its input cells stay live; after the host returns, `stack_truncate` consumes the inputs and `stack_push` publishes the result. The original complete0x468f50 likewise consumes input count0xA6CEF8 before reserving/writing the first output. These logical boundaries align. Moving truncation before host computation would move the boundary earlier, not restore this native order.

Original GetFloat0x469e10 checks an argument index against that same input count. After first-output preparation reduces the count to0, old index0 is no longer a legal getter. This conclusion reuses its already qualified full body; no missing-argument/error path was replaced with a successful callback or executed under a fake error service. [Original reused/GetFloat and source hashes](validation-summary.json), [prior native numeric contract](../iteration-0239/NUMERIC_PUBLICATION_CONTRACT.json).

The native helper's string tags1/2 use the original directory/refcount and last-release path. Vector tag3 and VM object tag7 have their own storage/lifetime rules. VM object retirement is not gentity deletion. Those opaque last-release providers were not executed here, and arbitrary native heap/destructor equivalence remains unaccepted.

## Concrete production owner checks

Seven focused groups pass plain and MSVC x86 ASan, with the complete active VM/Session/import sources and no mock owner implementation. Six string cases expand ordinary/localized text of lengths0/7/127, retire the sole compact atom, force its slot to be reused, then return the still-independent inline value. Both the expanded argument and returned string stay exact. This demonstrates why an inline Value is independent of the interner slot; it does not authorize exporting compact atom IDs.

The array group uses real production array creation, compact local/operand roots, COW reference counting and collection. Local+operand count2 becomes1 only after actual operand retirement. Twelve real collector fences prevent remapping while a host/thread/entry/busy/initial-result context is pinned. At a permitted later safe point, actual collection remaps both owned roots from a high handle to1; the old C-stack `Value` borrow is then stale. This is a concrete reason to keep borrows within the existing fenced lifetime. It is not a production failure: no legal path was shown to carry that borrow across the collection point. [Fixture](argument_lifetime_test.c), [plain](lifetime-plain-receipt.json), [ASan](lifetime-asan-receipt.json), [contract](ARGUMENT_LIFETIME_CONTRACT.json).

The test directly exercises private production owners and guard states, not full scheduler/GAME startup or an unrestricted callback execution. Earlier script-level nested wait, event/endon, array GC/COW and frame-storage regression results are reused because their production bodies were not changed. No broad suite or original numeric benchmark was repeated.

## Event and reentry limits

`stack_deliver_event` first expands inline strings before input truncation. Level payload delivery validates under the existing certificate/entry/collector guards and retains destination cells before cancellation/commit; entity-method events retain operands through `stack_call`. Public event/host encodings do not grant raw private array handles. Current array GC refuses active/pinned foreign contexts, and nested entries pin their context. These guards and copied identities are part of the proof and stay intact.

The finite result applies to admitted typed handlers and fenced root transfer. It is not a blanket claim that any opaque original destructor, adversarial private-array mutation or arbitrary reentry has the same lifetime. No guard was deleted and no early release, shared argv scratch or ABI rewrite was introduced.

## Validation and handoff

Both diagnostic executables compile/link/run without warnings. Production modules were unchanged and their accepted builds reused. Functional child CPU/wall/memory accounting is not native latency or a speed claim; no performance A/B was needed. No game/audio/Training run or distribution. FS16-file review190a7b/c93e81e, server-owner P206, OFF P197 and E0185 GAME/ZIP remain separate/unactivated and unchanged.

The next real campaign dependency is suspended VM continuation state. `G_SaveGame` still correctly refuses a live/unserialized GSC Session before mutating save metadata/filesystem. The R173 game-array DAG checkpoint is a different bounded capability and cannot substitute for preserving tasks, frames, pending events and actors; its member-pruning policy must not be reused to drop live VM values.

Reproduce in an x86 MSVC developer environment with a fresh output directory:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0240/run_argument_lifetime.py --root . --build-dir <fresh-output>
```

Add --asan for the second configuration; no original assets are required. Next: NCR-100A1 / P1/P4: restore the suspended-continuation archive as the next bounded VM mechanism. Reuse saved D33-D35 contracts in gsc-vm-values-calls/scheduling and the pinned E0078 ENGINE image; qualify complete467A20 extent/callers and the468D7D resume context before original execution. Map return PCs, frame/local owners, live operand cells/reference retention and queue ownership against actual StackTask/Frame wait state. Existing R173 game-array checkpoint is not a VM serializer and its pruning policy must not be copied. With sufficient evidence implement the smallest owned capture/restore unit for a quiescent timed wait with nested frames using production VM state; preserve exact numeric/string identities and reject any unsupported live reference transactionally before mutation, without silent filtering. Verify real nested-call wait/resume/return plus alias/GC/lifetime failure cases and compile GAME for production changes. Keep live GSC G_SaveGame refusal until full Session/actor/archive save integration exists; no raw RTCW snapshot, guessed portable schema, whole-campaign/save claim or new profiler. If the required native archive field/owner evidence is missing, record the precise dependency and continue an independent ready VM mechanism. Preserve R43–R57, wait/notify/endon,50ms/20Hz and all separate FS/server-owner/OFF reviews.
