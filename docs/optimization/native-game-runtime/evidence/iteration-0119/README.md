# E0121 / iteration0119 — owned firstthink factory Frame and paired component

Parent `82954d438179dcede7a623d18dd7cc1c9e673be2`; active source `c4a6dffb4b87f22659a52ca016ed6f7a8421a1ef` unchanged. **Current accepted proposal** is the cumulative [29-file separate patch](proposed-factory-frame.patch), source `0c728c3735fb9e7e518760f9b40a842301c24327`, **NOT_APPLIED**, selector OFF. Supersedes accepted E0119/iteration0117 source `71b903b097b768a31780f14d174265ad5494815f`. Rejected E0120 lazy FP-save candidate stays rejected. [Source pins](proposal-inputs.json) · [compile/component receipts](validation-summary.json).

Only proposed `g_cod1_turret_factory.inc` changes against E0119: an actual due registered-model handler13 with DObj invokes existing `GscTurretFactoryFirstThink` inside `GscTurretFactoryFrames`. The helper retains native scheduling12/now+50 before tag/trace; `continue` reaches the existing final full frame fence. Future rows are untouched. Registered-model steady handler12 still refuses explicitly, with no no-model fallthrough. Constructor/model/ownership/fence/tag/trace/math/ENGINE/VM/wire algorithms are unchanged. This restores a previously refusing path, not a performance improvement claim.

The paired component executes actual `VM_Call` into an authored native-module entry pointer, then actual GAME factory Frame/firstthink/common journal/entity helpers. Actual GAME trap wrappers, selected `SV_GameSystemCalls` case bodies and `VM_ArgPtr` reach actual ENGINE DObj pool/query/lazy pose/hold/abort and public spatial point wrapper. Both TUs use the actual GAME entity array/stride and actual `SV_GentityNum`. The complete DLL loader, giant dispatcher, full GAME frame, Session/CAR/CW state and completed model row are not reconstructed by this fixture. ENGINE resource bytes/NULL creation tree and terminal collision query are authored leaves, explicitly outside acceptance. No fake production collision path was added.

| Paired case | Checked result |
|---|---|
| First blocker | Two actual pose queries, one point-wrapper call, native -0 restPitch |
| All clear | All31 ordered world rays from actual model matrices match known fixture through qualified C1TI; old restPitch retained |
| Unsupported terminal collision | Refusal retains scheduling prefix, no restPitch write |
| Missing aim / butt | Native lookup order/short circuit; scheduling succeeds without trace |
| VM time / object lease mismatch | Refuses stale authority, no trace |
| Actual nested same-GAME nonframe call during allocation | New receipt serial invalidates outer pose candidate |
| Coupled deletion / deletion+same-slot reuse | Actual GAME beforeFree and ENGINE free preserve replacement health777; retained allocation safely released |
| VM retirement / resource identity mutation during allocation | Refuses without leaked cache/hold |
| Future due | No pose/trace, handler13/due1100 retained |
| Direct entry without actual VM invocation | No invented currentVM/evaluation authority |
| Subsequent due model frame | Steady handler12 boundary remains, no additional pose call |

**15paired cases and16actual VM_Call invocations per plain/ASan configuration pass.** Known ray coordinates compare real ENGINE pose output with the existing qualified production kernel on authored coordinates, not a new independent full numerical oracle. All per-case ENGINE allocations balance; no pending pose/VM scopes remain. Existing actual factory component162cases/config plain/ASan also passes. Plain factory generator was refactored for shared source extraction without changing generated production logic; final generation compiled in both configurations. Original source/numeric/resource witnesses and unchanged ENGINE35group regressions are reused rather than rerun.

Proposed GAME compiles/links in 53.272s;60actual dependency records, changed snapshot and one affected GAME host TU, dllEntry/vmMain exports, no C4013. Module SHA`3af7461fd775e67df7e522408e91a1052f1ee40351ee024decc4acd5a15808d1`. Whole GAME is not ASan; sanitizer results apply to the two components. ENGINE/CGAME/UI source is unchanged against the accepted proposal and their E0117 paired full builds remain applicable. The inherited header C4405 unused-local warning is retained in component compile logs, no compilation errors.

Reproduce from a separate checkout at parent plus this patch, initialize x86 MSVC as in toolchain-reference. Run:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0119/run_factory_frame.py --proposal-root <patched-source> --build-dir <repo>/build/native-game-runtime/<fresh-factory>
python docs/optimization/native-game-runtime/evidence/iteration-0119/run_frame_pair.py --proposal-root <patched-source> --build-dir <repo>/build/native-game-runtime/<fresh-pair>
```

Add `--asan` with a different fresh build directory for each. Exact compiler/link flags, binaries, actual extracted bodies/dependencies and owned child cleanup receipts are in validation. GAME compilation uses existing `build_proposal_game.py` with `CODPORT_PROPOSAL_ROOT=<patched-source>` and `--output <fresh-output>`; no commercial resources are included.

No game launched in this iteration: components cover this isolated dispatch/lifetime composition. Real model/FS/collision/bootstrap, full Training/us_intro/input and Proton remain pending. No A/B: functionality changed from refusal to owned execution; no speedup claimed. Original lazy per-ray arithmetic still differs from retained eager plan; do not retry rejected per-ray FPU guards without new evidence. Owner/snapshot/VM cost still needs representative profiling before activation.

**Next** qualify the existing independent startup/factory call route and real model/trace boundaries, then one addressed firstthink bootstrap where eligible; do not use legacy Training mode43 as independent acceptance. Preserve steady handler12 refusal until its native mechanism is restored, and selector OFF until sufficient integration. No new loader/testing infrastructure or closed original math/resource/Actor studies. User E0101 executable/DLL archive is unchanged; this unintegrated proposal is not a new user release. Full-pass counters remain: iteration119/count55, last full attempt69/passnull/frontier86.
