# E0041 / iteration0039

Accepted separate GAME-only typed-float32 randomfloat capability. Parent `190feaacb6a189995d6807be0eeffc5e067adc91`; control src-tree `5bb7b8dfe6028421ce9cb716b87eb7c968baf131`; candidate `73dc8ae6befdfcec9b1cdab81f223295b60dd173`. Production changes are eighteen `src/game` paths. Client, Pathfinder, original GSC, tick cadence and public Value/host ABI are unchanged.

[Decision](decision.json), [components](component-summary.json), [protocol](protocol-summary.json), [existing regressions](regression-summary.json), [full build](build-summary.json), [bounded ENGINE launches](engine-summary.json), [pre-edit source boundary](source-boundary.md), [candidate review](candidate-source-audit.md), [integration boundary](integration-boundary.md).

## Reproduce components

Use the installed MSVC x86 environment and Python. From repository root:

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
python -B tools/tests/run_gsc_float32_randomfloat_test.py --build-dir build/reproduce/candidate-plain
python -B tools/tests/run_gsc_float32_randomfloat_test.py --build-dir build/reproduce/candidate-asan --asan
python -B tools/tests/run_native_game_runtime.py --build-dir build/reproduce/regression --suite gsc-compare --suite gsc-value --suite gsc-storage --suite gsc-frame --rounds 2
```

The immutable control is the complete parent `git archive ... src` extracted to `build/native-game-runtime/iteration-0039/control-source-v2`; its 1839-file receipt and compiler reads are retained as metadata. Control CLI adds `--control`; no mixed source overlays or branch rewind. Reuse CLI is `--reuse-build DIR --output FRESH_DIR`. Build identities include the current full src-tree, exact factory wiring, generated header/whole-TU wrapper, compiler inputs and binary. Reuse refuses changes. The test-only wrapper appends one quiescent owned Runtime counter setter to exercise MAX exhaustion; it writes no GAME owner state.

Four builds/runs passed: 208 main executions, 12 MAX rows, 24 domain rows, 22 Program contract groups. Both executors and public Sessions actually execute; typed callbacks are diagnostic services. Independent rational rounding checks outputs. Default semantics match after aligning case ordinals; cross-config semantic records match. NaN/Inf are refused upstream in the finite native-query transport. Reverse Session resource conflicts are explicitly source-only. Four existing GSC suites passed two rounds/ten run steps.

Protocol passed 226 malformed-output refusals, sixteen exact generated-input tamper/restores, and four CLI exit2 children. Protocol and source preparation failures are separately qualified in [attempt notes](attempt-notes.json). No failed native component build/run was concealed.

## Production build and ENGINE boundary

The frozen `fullbuild_e41.py` reproducer is retained losslessly in [raw evidence](packed/raw-index.json). Its `build` subcommand invokes unchanged `tools/build_windows.py` and flags, captures each successful GAME group before historical headers are overwritten, and checks 54 historical609A /5 current /1 historical713A TUs. It verifies all four PE32 outputs and eighteen changed source inputs. A build command is in the manifest named by build-summary. A fresh ordinary production build is also available through:

```powershell
python -B tools/build_windows.py --output build/reproduce/windows-x86
```

Actual ENGINE probe uses the frozen E0029 dedicated ENGINE and fresh E0041 plain GAME, original Steam Main read-only, fixed general profile, Training root, and a hard30-second owned-process deadline. Reproduce the retained `run_float32_randomfloat_engine_probe_v2.py` from repository root with `PYTHONPATH` pointing to `tools/tests` and arguments `--original-game <Steam installation> --game-dll <fresh GAME> --build-manifest <fullbuild manifest> --output <new directory> --float32 0|1 --timeout 30`. Original16PK3 hashes and source/binary identity are checked before/after. Both runs completed exit0 without timeout.

With `+set g_cod1GscFloat32RandomFloat 0`, stock preflight still refuses randomfloat at line350. Explicit1 passes that boundary and refuses GetMoveDelta at line752. These logs do not identify the later call's owning module/function. They prove compiler admission advancement, not a randomfloat draw, completed graph or world/startup acceptance. ENGINE raw logs remain private/hash-only; resource/script payloads are excluded from publication.

The cvar defaults to0. Explicit1 selects a copied port PC53/RN policy only before Program/Runtime construction; it does not assert original ENGINE GetFloat/AddFloat coercion or ambient FP policy. Existing module/map/R232 arithmetic selections conflict deliberately. GAME config feature IDs/map/root indexes are preserved. Runtime flags/profiles/currentness are fenced across starts, resource hooks and callbacks. No active Session is upgraded from a cvar change.

## Integration and continuation

A four-module ZIP is generated after publication with the exact source commit, binary/config identities and an explicit test CFG; it excludes original assets, OpenAL and system DLLs. Its receipt remains outside Git to avoid a self-referential commit. `SOURCE_SHA` and `SRC_TREE` must agree with this production build. Client-side numeric/event/retirement checks, real shared RNG integration, campaign execution and full active server tick remain required.

Next: inspect existing R129 GetMoveDelta admission independently of the broad map-source-float bundle, which conflicts with the new scalar lane. Existing descriptor requires selected move-delta capability; Program requires animation-data/namespace; Session requires EMPTY current namespace/execution/provider; GAME provider loads generic_human and21 declared leaves. Establish real campaign consumers/catalog/leaf coverage and preserve current owner fences. Do not copy the Training-specific enable shortcut. Handler absence is not inferred.

Independent follow-up is the source-grounded real GAME RNG primitive cut retained as `rng_owner_component_plan.md`: public EntityMapBegin, exact public cvar reflection, OwnerBegin and Draw15/DrawPair; no raw private owner/entity/MapReady/Actor writes. Verify shared interleaving, no reseed, epoch retirement and consumed late failures. A typed diagnostic adapter to that owner still differs from the full live GscTestRandomFloatSame host.

CPU/wall/memory describe whole functional child processes. No A/B speed experiment, isolated native cost, original timing equivalence, FPS or full-tick claim is made. Simulation remains50ms/20Hz. Automation remains ACTIVE every30minutes.

[Lossless retention](retention-verdict.json) · [independent readback](independent-final-readback.json) · [validation](validation-summary.json).
