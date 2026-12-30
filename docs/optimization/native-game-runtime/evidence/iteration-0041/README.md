# E0043 / iteration0041

Bounded private Session API for independent declaration metadata. Parent: `b87c3f469655a537f4d0df3fc740443f53635340`; control src-tree: `73dc8ae6befdfcec9b1cdab81f223295b60dd173`; candidate src-tree: `9a8cbd364c1596a9f3c52b3db6bc90b5027a4b25`.

`gsc_session_select_declaration_namespace` selects copied1..8 named catalogs and their current certificate independently of root-map execution. It reuses production parsing, storage and Program/Runtime routing. New root-map co-selection is refused; old map mode and Actor code retain their guards. This API has no live GAME producer/config integration yet. Diagnostic certificates own catalog/declaration metadata only; they grant no genuine Actor cohort, GameInit, MapReady, decoded clip or animation execution authority.

Final acceptance uses four fresh `*-v4` configurations,128 namespace groups, plus two fresh-object RNG-owner builds,58 cases, and five existing GSC regression runs. Namespace ASan instruments all four component TUs; owner ASan instruments only fresh test main linked with60 plain `/GL` GAME objects. No full GAME ASan, startup, campaign, tick or speed acceptance follows. Both earlier failed attempts and test source revisions are retained in the raw pack. See [attempt notes](attempt-notes.json), [components](component-summary.json), [decision](decision.json), [build](build-summary.json), [protocol](protocol-summary.json) and [independent readback](independent-final-readback.json).

On this VPS use PowerShell in the repository. Initialize the installed x86 compiler once:

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
$ngrPython = 'C:/Users/Administrator/AppData/Local/Programs/Python/Python315/python.exe'
$ngrScratch = 'C:/Users/Administrator/Documents/Codex/2026-12-02/new-chat/work/native-automation/iteration-0041'
```

The immutable control is the complete parent `src` archive (1842 files), with no candidate overlays. `freeze_control_source.py` and its inventory receipt are retained. The final component commands, executed sequentially in A/B then B/A configuration order, were:

```powershell
& $ngrPython -B tools/tests/run_gsc_declaration_namespace_test.py --build-dir build/native-game-runtime/iteration-0041/control-plain-v4 --control
& $ngrPython -B tools/tests/run_gsc_declaration_namespace_test.py --build-dir build/native-game-runtime/iteration-0041/candidate-plain-v4
& $ngrPython -B tools/tests/run_gsc_declaration_namespace_test.py --build-dir build/native-game-runtime/iteration-0041/candidate-asan-v4 --asan
& $ngrPython -B tools/tests/run_gsc_declaration_namespace_test.py --build-dir build/native-game-runtime/iteration-0041/control-asan-v4 --control --asan
& $ngrPython -B "$ngrScratch/namespace_protocol_e43.py" --build-base build/native-game-runtime/iteration-0041 --output "$ngrScratch/protocol-v4"
```

Outputs must be fresh. For another run choose new safe directories and adapt the exact protocol build list in a separate reproducer. This order checks functionality; sanitizer/compiler configurations differ and are not a speed experiment. The candidate privately reads the winning `generic_human.atr` from the unchanged16 original Steam Main PK3s, checks it with production parser and independent metadata reference, and removes its readonly temporary copy. Neither the commercial ATR nor its source archive is published.

The unmodified four-module production recipe is `python -B tools/build_windows.py --output <fresh-dir>`. The retained `run_fullbuild_e43.py`/`fullbuild_e43.py` wrap that recipe to capture actual compile groups, Source/Includes, header generations, and60 object identities after compilation and before/after GAME LTCG link. The actual build output is `build/native-game-runtime/iteration-0041/windows-x86`, with manifest `build/native-game-runtime/iteration-0041/build-manifest.json`.

```powershell
& $ngrPython -B tools/tests/run_gsc_game_rng_owner_test.py --build-dir build/native-game-runtime/iteration-0041/owner-plain --game-build build/native-game-runtime/iteration-0041/build-manifest.json
& $ngrPython -B tools/tests/run_gsc_game_rng_owner_test.py --build-dir build/native-game-runtime/iteration-0041/owner-asan --asan --game-build build/native-game-runtime/iteration-0041/build-manifest.json
& $ngrPython -B "$ngrScratch/run_existing_gsc_e43.py" --go
```

These are the performed commands; preserve old outputs rather than overwrite them. RNG-owner fixture exercises genuine public GAME RNG functions and diagnostic Session adaptation on the fresh object set, without initializing a world or manually writing private owner state. Reuse verifies the frozen source/object/header/recipe identities; older E0042 executables cannot qualify this changed production tree.

`packed/raw-index.json` maps original paths and SHA256s to lossless zlib/base64 chunks. Reassemble a file by following its ordered `chunks` through `containers`, base64-decode each record's `content`, zlib-decompress, concatenate, and verify recorded length/SHA256. `opaque-inventory-*.json` records hashes only for binaries, object files and copied production inputs. Original commercial payloads and the copied complete control tree are absent. Top-level source audits are source-qualified and do not replace runtime acceptance.

A Windows x86 ZIP is created outside Git after publication with the exact source SHA, four verified binaries, configuration, build metadata and test limits. No new namespace cvar exists in this stage. Existing optional scalar test settings remain `+set g_cod1GscFloat32RandomFloat 1 +set sv_fps 20`; they do not enable live namespace integration. Original resources and runtime dependencies must be supplied separately. The previously observed original-script preflight boundary remains GetMoveDelta; this iteration does not claim an ENGINE preflight advancement. Required game checks remain genuine resource-bank intake/retirement, Actor construction/start, deletion/reuse, original events and campaign/full tick after later integration.

Next: D2B real GAME producer/currentness/catalog intake and generic tree-name matching in the existing fixed-three-slot MoveDelta catalog check; then genuine Actor lifecycle. D3 dynamic leaf/value-flow and decoded-resource coverage remain separate. Simulation remains50ms/20Hz; protected client/renderer/Pathfinder and original GSC are unchanged. Automation remains active every30minutes.
