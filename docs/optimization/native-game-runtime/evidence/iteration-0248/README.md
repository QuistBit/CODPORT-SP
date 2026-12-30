# E0250 / iteration 0248 — direct initial-stop quiet handoff

Parent `807a2dcea33266918eb6eb83815ea1ed1ae5f959`; accepted source **d1bc52b82277ed493928886d5194f6f9f405a703**, GAME folder **00229e1c38c7797281b23bdf84b7765cfc6baf37**. **NCR-100A3C2 DONE within the diagnostic Session/initial-stop boundary. General entry/controller reconstruction remains IN_PROGRESS.** [Patch](initial-stop-quiet-handoff.patch), [source/dependency manifest](SOURCE_MANIFEST.json), [validation](validation-summary.json).

## Production mechanism

E0249 closed the retained phase6 path. Direct gsc_runtime_initial_stop_main has a different real shape: its immediate entity interpreter returns, publishes the result and releases entry/host/result borrows, then the private callback-free transfer moves its actual Task reference into a pre-selection MAIN owner. Current/certificate gates complete with advancing=false, execution_budget=NULL and no executing Task. Requiring an advancing scheduler here would invent authority. The existing native archive contract is reused; no new original process or native binary-format acceptance is claimed.

The shared private suspend transaction now has two internal callers. The existing R237/phase6 wrapper keeps its advancing boundary. The quiet wrapper requires the existing full stack_wait_archive_quiet predicate plus current time-root. Both retain identical Task/root/insertion/deadline, no-existing-archive, supported-value and allocation/ownership checks and the same commit-before-retire transaction. No public selector or ABI is added. The direct initial-stop path invokes the quiet wrapper only after actual retained transfer and all existing current gates, using the Task already held by that owner. It does not search for a guessed Task, acquire an extra MAIN ref, toggle advancing/budget, weaken an exact-one guard or reinterpret a public handle. Queue delivery/clock order is unchanged.

Two private source files change: gsc_stack_wait_archive.inc and gsc_vm_r243_controller_driver.inc. Archive cells/local owners/GC/COW/capture/restore/slot-reuse implementation remains unchanged. The queue selector remains private/unselected by production GAME/Session. Unowned public entries and nested R243 thread starts still require their own borrowed-storage analysis; they are not silently admitted here.

## Actual checks

The existing genuine public Session factory/resource roots/R203 bootstrap/selectors/hook-born root/prepared Actor certificate fixture is reused. All initial-stop entry and Task/MAIN ownership comes from actual public production calls, without hand-filled readiness or Task records. Meaningful sources, Actor constructor receipts and allocation certificates are authored diagnostics, not original Actor/campaign proof. Original generic_human/mg42 ATR metadata are temporary/private with their pinned hashes; unused provider effects fail.

Baseline on parent source: both normal control and selected initial-stop entries leave a sleeping StackTask with one compact operand and no archive. MAIN owns exactly one external reference with initial_stop=true, selection0 and genuine serial/receipt. Natural execution reports8. The baseline fixture is identical to the accepted candidate fixture; its extra cases are compiled only in candidate mode. [Baseline receipt](stop-baseline-receipt.json).

Candidate plain+ASan runs **5actual initial-stop Sessions per configuration**:

- Normal control/selected pair: entry at logical50 schedules deadline100. Selected return has archive ref1/MAIN ref1/no StackTask in a genuinely quiet Runtime; control retains active StackTask. The frame ending at100 leaves that due key pending, as required by exclusive advancement; the next actual current-bucket drain resumes it, reports8, and parks the next wait at150. Session destruction releases its outstanding continuation and allocated root.
- Public gsc_session_notify_entity sends killanimscript to the actual Actor. Existing endon cancels the Task, releases the new archive/pin, wakes no ordinary waiter and executes no report; MAIN ownership survives until ordinary destruction.
- Exactly the first archive allocation fails. Instrumentation observes the original one-operand StackTask, queue deadline100/insertion, MAINref1/archive ref0 and the actual quiet predicate before returning failure. Ordinary Session failure automatically drops Runtime/root; no partial archive or animation provider call occurs.
- A nested same-Session initial-stop public call is attempted from the real post-capture map-resource callback. It refuses through existing busy/abort policy. The outer operation fails and automatic terminal Session drop releases its already parked continuation/root. No freed Runtime storage is inspected.

The **6Session E0249 phase6 suite is freshly rebuilt/rerun plain+ASan**, justified by the shared suspend-context refactoring. Its normal8,8/replacement, first parked entry, API-notify cancellation, same-Session terminal refusal/drop, first capture OOM and .025partial interval cases all remain PASS. E0248 independent checkpoint/slot-reuse/array GC/COW evidence is reused because those underlying ownership/transaction implementations did not change. No candidate correction was required in this iteration.

GAME60TUs/link PASS,2090existing warnings, exports dllEntry/vmMain. SHA256 **70c16d59bbe25cec3ac8dd9d00f1c568e989f61b8d6c5576b4bb3f30bc46487d**, 4060160bytes; not distributed. No shared header/layout/export change requires an unaffected-module rebuild. Exact compiler configuration, dependencies, hashes and bounded child CPU/wall/memory accounting are in validation-summary.json.

## Limits and reproduction

No timing benchmark or speed/full-tick claim, actual game/original/audio run, disk SAVE or campaign acceptance. Components sufficiently cover this private boundary; full Training remains due/blocked and is not reset. Actual original Actor/controller/budget and general cross-Session behavior remain pending. Other opaque operand kinds refuse. E0185 user archives and separate FS16/server-owner/OFF reviews remain unchanged.

In an x86 MSVC developer environment with pinned local Steam resources and a fresh output directory:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0248/run_initial_stop.py --root . --build-dir <fresh-output>
```

Add --asan for the second configuration. --baseline is for the pinned parent production source. Phase6 regression uses the unchanged iteration-0247/run_session_initial.py on the candidate production source and a fresh output directory. Commercial ATR bytes are removed after execution; hashes only are published.

**Next:** NCR-100A3C3 / P1/P4: qualify initial timed waits from actual nested R243 thread starts. Reuse real Session factory/root/selectors and meaningful sources; obtain the child from genuine script thread birth while its parent has real initial_thread_result/ResultsPending/host-entry borrows. Map which child execution storage remains borrowed and the exact release point before implementing capture. Preserve immediate thread return, parent continuation, nested call frames, queue insertion/root/deadline, cancellation/reentry and owner release. No guessed Task scans, manufactured ready fields or advancing/budget flags; do not capture through a live borrow. Retained phase6 and direct initial-stop are accepted only in diagnostic scope; general unowned entry/full original Actor/controller/budget acceptance remain pending. No GAME activation/disk SAVE/FS-server-owner-OFF composition; reuse closed root/numeric/owner audits.
