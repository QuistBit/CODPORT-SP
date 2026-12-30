# E0253 / iteration 0251 — typed prepared-script scope, R203 survival contract preserved

Parent `73cdaba624b28e0e3f4c5e3c97c7e0cc4fb10b6c`; accepted source **9b7046818bdf57bdb27b6a9b038ab18c2a3311a8**, GAME folder **4c30fa605a2bc76ee76fea4a383414e1ea8d4d5c**. **NCR-100A3C4A DONE for a convergent prepared-root/first-level child. R203 surviving-child integration is BLOCKED on the Actor/native-owner lifecycle.** [Patch](typed-prepared-script-scope.patch), [source/dependency manifest](SOURCE_MANIFEST.json), [validation/owner mapping](validation-summary.json).

## Two real barriers, kept separate

The requested public R203 prepared-Actor role was executed with real constructor/prepare services and a meaningful child wait while entity_sequence_busy was genuinely held. It exposed two distinct gates. Baseline control reaches the existing Session facade postcondition: **prepared actor must return without active children**. Selected baseline stops earlier at **timed-wait child release refused**, because the private child boundary rejects every sequence transaction. The original constructor and public Session/root are real; no busy/readiness/Task fields were manufactured.

The surviving-child facade postcondition is preserved. Changing it needs accepted original Actor postinit/native retained-thread owners and scheduler integration; a VM storage proof cannot supply those owners. The [before receipt](r203-baseline-receipt.json) and fresh [candidate control/selected](r203-plain-receipt.json) retain the refusal. With typed VM storage accepted, both candidate cases still reach and refuse at that same facade contract. This is a documented dependency, not permission to disable the check.

An attempted independent public VM prepared call on the same idle Session-owned Runtime was **REJECTED**: session_entity_validate requires an active owning Session scope (!s->busy refuses). Its real error was initial private field batch refused. The attempt and fixture/runner hashes are retained privately/in validation; the approach is not repeated and no busy flag or host adapter is fabricated.

The admitted R203 source instead starts a real child, observes its first nested wait, then uses its own original notify semantics to cancel that child before the prepared parent returns. Thus the original facade contract is actually satisfied. This is an authored diagnostic source, not a modification or simplification of original GSC/Actor behavior. Baseline control succeeds; selected baseline still proves the VM storage barrier. [Convergent baseline](scoped-baseline-receipt.json).

## Ownership map and accepted mechanism

prepare_entity_entry_phase publishes initial private strings into Runtime state before entering script. Native commit/prepare callbacks have returned. It still owns a C request.entry descriptor and a local execution certificate; neither references the child's StackTask. execute_entity_entry owns the actual root Task/entry pin, and r243_spawn_initial releases the child's interpreter/C-result/host borrow before restoring that parent. The broad sequence bit represents several different caller lifetimes and does not by itself identify these owners.

The selected private queue lane now mints a lexical **PreparedEntryScriptScope** only around an actual construct_only=0 prepared script call. It stores the real Runtime/Program/token/time-root/function identity, actual entry/certificate C ranges and sealed copies. Generic runtime_private_overlap protects the live scope and both C ranges. No Scope is supplied by a caller or manufactured by the fixture.

The child sequence exception requires that exact active scope, immutable descriptors, actual first-level READY prepared-root frame/function/self/certificate, original entry pin1, entry depth1 and released temporary thread depth. All existing child membership/birth/root/budget/foreign-callback checks remain. Other sequence, deeper prepared, placed and cohort roles remain held; no flag is toggled to imitate a quiet Runtime. The already accepted child capture transaction remains callback-free and retires only child execution storage. The C scope stays held until the prepared entry returns; its pointer clears on every success/error exit before sequence release.

Four private files change: gsc_fixture.c (private Runtime pointer and live-range privacy hook), gsc_vm_r243_thread_start.inc (typed scope/identity predicate), gsc_vm_prepared_entry.inc (actual mint/cleanup), gsc_stack_wait_archive.inc (narrow typed sequence condition). The private Runtime layout changes; public headers/ABI/exports do not. Scope construction is opt-in with the still-private queue profile. GAME/Session do not activate that profile.

## Meaningful component results

Fresh scoped-source suite runs **6actual Sessions/configuration plain+ASan**:

- Control/selected source reports3,7,20,21. A genuine Actor allocation certificate and sequence transaction are active. Selected child archive ref1/no StackTask is observed before parent continuation; parent C-result/StackTask/pin remain owned. Parent notify cancels the real child/archive before return, so R203 accepts naturally. No child resumes after cancellation, and the next real frames produce no extra report.
- Selected live scope, actual request.entry and local certificate are private storage at all four source callbacks. Explicitly corrupting either live C descriptor/certificate in separate fault cases refuses before capture, with ordinary terminal release. Successful admission never uses these injected fields.
- First child archive allocation failure observes original child operands/queue and actual parent C-result/StackTask/pin with a current typed scope; no partial archive is published, and ordinary Session failure drops Runtime/root.
- An output buffer aliased to the actual scope refuses without changing scope bytes. A nested public prepared operation refuses at the existing quiescent/sequence gate without poisoning or replacing the outer scope. Successful return clears the scope pointer; error paths and destruction release roots without retaining a C-stack address.

Fresh surviving-child R203 suite2/config still refuses the facade contract, and the unchanged configured-root/depth2/retired-parent/slot-reuse suite7/config is freshly compiled/run plain+ASan because Runtime privacy/layout and the guarded child condition changed. It still certifies natural children after a permitted map-parent retirement; that role is not substituted for the R203 Actor contract. Existing archive-cell/GC/COW/nonsequence caller evidence is reused where its mechanisms did not change.

The first exploratory source assumed R203 allowed surviving children; its real control refusal corrected that assumption. The idle VM attempt was rejected on real host ownership. A baseline-only unused allocator callback initially referenced the not-yet-defined candidate scope helper; the candidate-only callback was correctly guarded before final baseline. None of these corrections weakened production gates.

GAME60TUs/link PASS,2090existing warnings, exports dllEntry/vmMain. SHA256 **9523e3ae4772e5271b920d9ee9e7501651b88853be25ddaa30fd10da346e2945**, 4069888bytes; not distributed. Actual VM and Session fixture consumers compile in separate TUs; no public ABI change requires rebuilding unaffected modules. Flags/dependencies/hashes and bounded child CPU/wall/memory accounting are published.

No timing benchmark/speed/full-tick claim, game/original/audio run, original Actor/campaign or disk SAVE acceptance. Components cover this private boundary; full Training remains due/blocked. General unowned/sleeping-parent/deeper/cohort sequence roles, classic ResultsPending admission and opaque operand owners remain pending. The child-survival facade dependency is explicit and is not retried without its owner integration. Original ATR bytes stay temporary/private and are removed; E0185 and frozen FS16/server-owner/OFF remain unchanged.

In an x86 MSVC developer environment with pinned local Steam resources and fresh output directories:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0251/run_scoped_sequence.py --root . --build-dir <fresh-scoped-output>
python docs/optimization/native-game-runtime/evidence/iteration-0251/run_prepared_sequence.py --root . --build-dir <fresh-contract-output>
```

Add --asan. The contract test expects refusal and teardown, not Actor survival. --baseline is for the pinned parent production source. Grandchild regression uses unchanged iteration-0250/run_grandchild.py on candidate source. Commercial bytes are removed; hashes only are published.

**Next independent task:** NCR-100A4E / P1/P4: establish actual V_ENTITY operand owners before archive admission. Reuse accepted native archive/type contract and production entity/state/object lifetime APIs plus R43-R57 deletion/reuse witnesses. Obtain a genuine prepared Session/source where reverse argument evaluation holds an entity operand across a nested timed wait (for example consume(waiter(), self)); control must execute meaningfully and selected must refuse the complete prefix before allocation today. Map original script-object reference retention/release versus server Actor allocation/generation, invalidation and slot reuse; do not treat embedded GscEntityRef as an automatically owned original object or mechanically allow it. Implement only with demonstrated owners and meaningful delete/reuse/notify/restore checks. R203 surviving-bootstrap-child integration remains blocked on actual Actor/native-owner lifecycle, not a removable flag. No repeat depth/fixture grid or idle-Session direct VM bypass; GAME queue off, raw SAVE/FS-server-owner-OFF unchanged.
