# E0240 / iteration 0238 — reuse qualified native argument cost

Parent `a1f0846599c0a23222650383ea1fa7a0070d034e`; active src `79991b77caad96c7e8fee48d73e122eca62f3bef`, tools/GAME unchanged. **NCR-100N1 DONE as a bounded attribution decision: retain the existing native Value ABI.** No production change, new performance candidate or new timing campaign.

The saved E0022 experiment already isolated the actual `stack_value_read` argument loop from native dispatch, GAME and Current in the full production VM/Session stance workloads. Before creating another profiler, this iteration checked its applicability. The complete current `gsc_stack_exec.inc`, `gsc_stack_value.inc` and `gsc_stack_value.h` have the exact same Git blobs as that measurement, and the private Value declaration is unchanged. [Current/old blobs, hashes and source boundaries](validation-summary.json). The remainder of the VM/handlers has evolved, so source equality does not turn old timings into a fresh campaign profile.

A newly compiled MSVC x86 diagnostic includes the complete active production VM plus its real native-import and Session dependencies. It confirms pointer4, StackValue32, Value280, string128, Local344, Frame312, StackFrame16, StackTask272 and MAX_PARAMS16. The arity-sized MSVC C-stack view reserves280bytes at zero arguments and at most4480bytes, without a heap allocation in the argument materialization loop. [Probe source](layout_probe.c), [commands, dependency files, binary hash and result](layout-receipt.json). The first standalone link lacked the real Session/import providers; its failure was kept privately. The accepted fresh build links those production providers and a diagnostic console sink, without substitutes for GAME behavior. There are no compiler warnings.

## Existing cost evidence, preserved scope

E0022 completed128 formal children /8388608 operations, eight quiet/profiled AB/BA pairs per cell, with its instrumentation CPU-overhead and category-stability gates passed. The values below are **historical sampled exclusive QPC wall intervals**, in nanoseconds per selected native call; they are neither CPU costs nor current game-tick estimates.

| Historical stack cell / owners | Argument expansion, ns | Whole nested Current, ns | Instrumentation CPU overhead |
|---|---:|---:|---:|
| read / 1 | 113.628 | 25743.490 | 2.394% |
| setter / 1 | 149.479 | 21450.488 | 2.891% |
| read / 32 | 101.476 | 24009.896 | 0.804% |
| setter / 32 | 139.844 | 21062.240 | 1.654% |

The arg-only category is the loop after STACK_HOST_ARGS, not the receiver/result bridge. Current was the largest category in8/8 pairs of all four stack cells. Its separately proven Scope redundancy was already fixed in E0023; this is not a new request to repeat that optimization. The derived ratio of arg category median to the sum of category medians is0.210–0.342% for these old cells only. It is not a median per-run time fraction or a universal upper bound. [Original qualified experiment](../iteration-0020/README.md), [its decision](../iteration-0020/decision.json), [accepted later Scope correction](../iteration-0021/README.md).

No new timing run is justified by unchanged argument bodies alone. The older `probe_actor_vm_layout.c` copies classic Values and does not measure the surviving compact decoder; it is not reused as a32-to280cost result. Likewise, a legacy-vs-stack whole-workload difference is not a marshalling cost. The saved user log's OPT_VM53 source_calls counts continuation dispatches, not native commands or argument cells. It cannot provide a weighted native-call mix. E0185 ScriptedInvoke/Mutate and the existing3800refusal remain separate pending game acceptance; later failed0windows do not establish recovery.

## Ownership and implementation decision

The synchronous ordinary script branch calls `push_frame_cells` before constructing host argv. Its compact arguments must not be counted as native expansion. Native globals/statement builtins/methods, thread starts and event paths do expand their consumed cells. `stack_deliver_event` has a separate loop. Receiver/function materialization and field/operator paths are separate source regions.

`stack_value_read` zeroes a280byte output then writes only the selected typed payload. Ordinary/localized strings copy the128byte owned inline text after interner validation. Entity/function identities and array/object tokens remain complete. These are nominal C-level writes, not measured physical memory traffic or fresh heap allocations. Live compact operands keep string owners until the call returns; event inputs are expanded before truncation. Shared argv scratch or borrowed strings across reentrant calls would need a new lifetime contract. No such change is justified by the qualified cost evidence.

Retain the classic native ABI. This closes the narrow cost/reconciliation question, not the full P4 compact-VM project or a current campaign performance claim. Full native distribution and numeric/arithmetic/operator costs remain distinct. Do not start a recursive profiling/infrastructure project to manufacture an ABI rewrite. Return to the unfinished numeric publication architecture.

## Validation and pending integration

The new compiled layout diagnostic passes; exact source/body/blob checks and saved experiment hashes pass. Existing bridge lifetime/GC/array/function/entity and R43–R57 semantic results are reused because their bridge bodies did not change. No production module was changed or rebuilt, no ASan suite was rerun, no new game/audio/Training run or distribution was made. Full Training remains blocked/pending under the saved policy, without a false cadence reset.

The unactivated16-file FS review remains full190a7bcc824a462ab7e868bb8e14f34c8359c9c8 / srcc93e81ea406840035ce47d62e167613bce3bd3b4. Server-owner P206, OFF sound P197 and E0185 user archives are preserved. No common interface, GSC, client/renderer, Master or Pathfinder change.

Reproduce the layout command from layout-receipt.json in an x86 MSVC developer environment, adjusting absolute checkout/output paths; use this evidence's layout_probe.c and the current production gsc_native_imports.c/gsc_session.c. No original resources are required for the diagnostic. Do not rerun the old formal benchmark without a changed dependency or a new weighted workload.

Next: NCR-100N2 / P1: close the original native numeric-result publication boundary. Reuse E0038 randomfloat caller/output-callback limits, E0078 actual102-entry ENGINE API table/private image and E0079 numeric GetFloat contract; do not repeat RNG/GetFloat or prior profiling. Identify the actual float-result API slot/complete target and its input ABI,8-byte stack growth, type tag/payload, FP conversion and error/owner rules from those saved witnesses before executing anything. Compare the active typed-float result constructors at that boundary, including signed zero/subnormal/nonfinite and int32 separation under declared PC/RC. Implement a shared numeric correction only if a real mismatch is established, with sufficient production VM/Session numeric regressions and GAME build; otherwise record the bounded match and select the next unfinished numeric mechanism. No guessed AddFloat ABI, ambient-FP claim, no-op error service or payload filtering; preserve R43–R57/ownership and original GSC. Leave FS16file/server-owner/OFF reviews unactivated and separate.
