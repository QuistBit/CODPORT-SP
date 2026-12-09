# E0249 / iteration 0247 — park the first retained phase6 wait

Parent `614f5737bd7394a17a60b8170548dde2377b0eb7`; accepted source **407c0d904b1522f0a6fbe12fa3ced21cd648e0bf**, GAME folder **3031c863e6e1a914ef5f8b64992178276c6a05a6**. **NCR-100A3C1 DONE for retained phase6 entry. General immediate-entry/controller integration remains IN_PROGRESS.** [Patch](owned-actor-initial-wait.patch), [source/dependency manifest](SOURCE_MANIFEST.json), [validation](validation-summary.json).

## Boundary and accepted implementation

E0248 proved a real public Session/bootstrap/owned MAIN path, but its first wait retained an active StackTask until a later ordinary R237 dispatch. This differs from the native archive contract: capture owns operand/return-position cells before the active execution storage retires. The existing [native contract](../iteration-0241/NATIVE_ARCHIVE_CONTRACT.json) and Actor phase6 source evidence are reused; no new original process or native binary-format acceptance is claimed.

The actual source chain is execute_entity_values_owned_map_r243 → run_selected_task → immediate return/result publication → host-entry pin/entry-depth release → retained MAIN transfer → certificate gate → foreign animation step. The private transfer is callback-free and moves the actual Task reference into the MAIN owner; it clears the pending output. The new local saves that actual Task pointer before transfer, then calls the existing stack_wait_queue_suspend at the released boundary before animation_step can invoke run_current. It does not discover a Task by scanning or add another retained reference. The archive helper still checks physical membership, sleeping state, local-frame owners, no result/host/initial-thread borrows, queue insertion/root/deadline and supported operands before allocation. Clock/controller leases remain live to authorize phase6; they hold no borrowed execution storage at this point. Their guards are preserved.

Two private source files change:8lines in gsc_vm_r243_actor_script_context.inc and the boundary-description comment in gsc_stack_wait_archive.inc. Archive capture/restore/GC/COW/Task-reuse implementation, public ABI and exact-one MAIN ownership guards do not change. The profile remains explicitly private and unselected by production GAME/Session.

The scope is precise: this helper parks only an entry returning an actual retained Task through owned_task. General public/unowned entries, the direct initial-stop entry and nested R243 thread starts are not closed by this change. A selected unsupported operand still refuses; no silent fallback or pruning is introduced.

## Actual component results

The E0248 genuine Session factory, resource roots, R203 actor bootstrap, actual selectors, hook-created root and prepared Actor certificate are reused. The new provider observes real production outputs and does not manufacture Session/root/readiness fields. Authored meaningful sources/certificates and pinned original ATR metadata remain a bounded diagnostic authority, not original Actor/campaign proof. Unused provider effects still fail.

Baseline on parent source: the initial source has one live compact operand, no archive and an active StackTask when the phase6 provider is entered. Both control and selected normal cases still replace MAIN successfully with the E0248 separated counters. The [baseline receipt](initial-baseline-receipt.json) and hashed private source/fixture snapshot retain that state.

Candidate plain+ASan constructs **6real Sessions per configuration**: the normal control/selected pair plus four targeted cases. The inherited final text marker public_Session=2/bootstrap_actor=2 counts the normal pair; four INITIAL_BOUNDARY lines report the additional cases. All six enter through real public construction/bootstrap/owners, with these results:

- At the first animation-provider callback, the selected new MAIN already has archive refs1, external MAIN refs1 and no StackTask; control still has its StackTask. Initial result/ResultsTask/host pins/thread-start depth/entity-entry depth are absent. VM bucket equals the actual previous clock. The normal pair resumes at50, reports8, replaces via actual cleanup0/1/new serial/receipt, reports8 again, and tears down its outstanding queue archive/root.
- The real animation API notify sends killanimscript to the current Actor. Actual endon cancellation releases the newly parked archive/pin before run_current; no report occurs, and terminal destruction releases the retained Task/root.
- A nested same-Session public owned-MAIN call during the provider refuses through existing Session busy/abort policy. The outer operation fails, automatic Session terminal drop clears its Runtime/root, and subsequent public destroy succeeds. This is a targeted refusal/terminal-release case, not general cross-Session or arbitrary callback-reentry acceptance.
- Exactly the first archive allocation is refused. Allocator instrumentation observes the actual original StackTask/one operand, queue deadline50/insertion, external ref1/archive ref0 and released entry/host/result borrows before returning allocation failure. No animation step executes; the ordinary terminal Session drop releases the Runtime/root. No partial archive is published.
- An authored .025wait first resumes at bucket25 during the genuine phase6 [previous0,current50) loop and reports8. Its next .05wait parks at75; return leaves VM bucket50 and the new continuation owned. This validates the partial interval and excludes an early resume at the previous bucket. It does not prove a separate budget-slice yield mechanism.

## Validation and limits

Fresh final fixture plain+ASan PASS. GAME60TUs/link PASS,2090existing warnings, exports dllEntry/vmMain. SHA256 **134ec10a4ca2ced791da039166405dcc3b72f1a8c38933cd4f527c8704083ffa**, 4060160bytes; not distributed. Public interfaces are unchanged, so unaffected modules need no rebuild. Existing E0248 independent checkpoint/slot-reuse/array GC/COW/queue/OOM tests are reused: their implementation dependencies did not change; the new caller boundary is directly exercised by the six Session cases. Component evidence does not establish full Training or original campaign behavior.

Two fixture issues were corrected without further production changes. After intentional nested reentry it initially demanded run_current success despite the deliberate terminal refusal. It then read a Runtime after Session failure had already dropped it. The final fixture propagates the actual provider refusal and checks only the public Runtime getter/root-registry absence after terminal drop; allocation atomicity is observed before the failure. Failed attempts remain private, and only final plain+ASan results are accepted. The baseline fixture snapshot predates those fault-only corrections and is separately hashed rather than represented as identical final source.

No timing benchmark, speed/full-tick claim, actual game/original/audio run or disk SAVE acceptance. The game was not launched: components cover this private boundary; wider original Actor/controller/campaign acceptance remains pending. Full Training cadence stays due/blocked. E0185 user archives and separate FS16/server-owner/OFF reviews are preserved. Other opaque operand owners, unowned/nested entry parking, full controller/budget admission and production profile activation remain separate tasks.

Reproduce in an x86 MSVC developer environment with pinned local Steam resources and a fresh output directory:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0247/run_session_initial.py --root . --build-dir <fresh-output>
```

Add --asan for the second configuration. The runner temporarily reads pinned ATR catalogs and removes their commercial bytes; source/build/resource hashes and bounded child receipts are published. Use --baseline only with the separately pinned parent production source, not as a candidate compatibility mode.

**Next:** NCR-100A3C2 / P1/P4: qualify initial-stop MAIN timed wait through the actual public Session/bootstrap owner path. E0249 closes only retained phase6 immediate entry; gsc_runtime_initial_stop_main enters directly and still bypasses that boundary. Reuse real Session factory/selectors/hook root and separate archive refs. Establish the callback-free handoff after its actual retained transfer and all entry/result/host borrows release; a quiet boundary must not be manufactured by toggling advancing/budget flags. Implement only with real Task provenance and test next-frame resume, cancellation/failure/terminal release. Keep unowned entity entry and nested R243 thread-start parking explicitly pending; do not broaden by scanning for guessed Tasks or hand-filling readiness. Other opaque kinds refuse, no GAME queue activation/disk SAVE/FS-server-owner-OFF composition. Reuse closed root/numeric/owner audits and unchanged suites.
