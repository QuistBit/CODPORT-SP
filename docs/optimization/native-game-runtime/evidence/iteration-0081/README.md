# E0083 — independent loaded weapon-model query

Iteration81, parent `863c624e2c5cb2f902313f0fd72cdcb07795dd50`, base `be32540c857f6b099eade25f843065263eb19c6b`, source `068cb50eaeaf6fc1c1305339f7c61eddc973228c`. [Commands/resources/builds/results](validation-summary.json) · [GAME-private interface](private-interface.patch).

The preceding getWeaponModel:560 error correlates uniquely with accepted original pak5 animscripts/utility.gsc. Console module identity was not emitted; source hashes/call-line correlation are recorded without publishing source. Inspection confirmed that the existing Program/Runtime query and CW/GAME model provider already implement this native. Existing Session selection is limited to turret or root-map profiles. Genuine E0082 startup had already loaded48original definitions/43families before the error; resources were available, so enabling Actor/turret/map execution to obtain a global metadata lookup would be an unrelated grant.

Five private production files connect the existing query to an EMPTY independent declaration Session. The new selector copies the host and requires current declaration ownership, names/scalar capabilities and no turret/root-map execution. Program/Runtime native binding stays unchanged. A dedicated Session lease checks running Session ID, Runtime identity, logical time, host/certificate identity and resources across foreign calls; copied request/result bounds and reentry remain enforced. The previous map/turret paths remain selected only by their existing flags.

Actual early GAME selection uses the existing complete ordered CW registry, existing G_Cod1SelectCWWeaponModelsForProgram and existing GAME query. It requires a loaded nonempty bank and unchanged revision/count, validates semantic none through the real lookup and retains the captured early owner seal. ActorMapAvailable, map epoch/readiness, registry revision, table row/name/model checks and existing Game lookup semantics were not weakened. No new parser/table layout/model prefix/native ID, fake model string, Actor/turret grant, renderer operation or GSC edit.

## Verification

- 36cases per plain/ASan configuration,72total. Whole VM/Session TUs, actual CW parser/adapter and actual GAME lookup run with all48original WeaponDef inputs from the pinned original archive. Both executors test registered/case-insensitive names, none, unknown/empty names and real semantic-empty models; direct CW metadata is the expected result. The forwarding fault seam calls the real producer and exercises registry reset, public Session reentry, changed copied input, unterminated reply, invalid success2 and owner retirement. Invalid/missing-selector prerequisites, bad argument/arity, wait/resume and unload/stale-ID/reload are covered. Actual production Actor argument/map/text helper bodies are compiled from the recorded source spans with normalized newlines; physical map/owner endpoints are fixtures, not genuine Actor authority.
- 108existing declaration-duration cases fresh plain/ASan PASS because private Session layout/selection changed. Original XAnim/actual GAME query and prior lifetime/profile paths retain behavior.180accepted cases total. No unchanged original numeric oracle or unrelated suite replay.
- Standard x86 MSVC14.52 ENGINE/GAME/CGAME/UI PASS;5changed snapshots byte-identical,2actual consumer TU dependency records verified, exports dllEntry/vmMain unchanged. GAME4035072B SHA256 `bbf614bce4044843eb3e6089ce177651770fccdfbbae5d7dff569a139815b3d9`. Warning counts in summary. Whole GAME not ASan. Initial test-only inline-extractor and enum/reset-spelling failures were corrected before accepted runs; first production module build passed.
- One source-bound genuine dedicated early probe: old getWeaponModel refusal and new selection error absent; graph reaches **randomFloatRange:67**. Source correlation is animscripts/look.gsc, console itself module-unqualified. Exit0/no timeout/reaped, wall6.2438076s/CPU5.78125s, provider selected/all completion markers/immutable16PK3/runtime pins PASS. Existing semantic-none control and real early resource/Session selection succeeded. No real GSC model lookup, automatic ATR reads/postlink, Actor/world/runtime startup or campaign acceptance.

## Reproduction and limits

In the agreed x86 Native Tools prompt:

```powershell
python tools/tests/run_gsc_declaration_weapon_model_test.py --build-dir build/native-game-runtime/repro-e83-plain
python tools/tests/run_gsc_declaration_weapon_model_test.py --build-dir build/native-game-runtime/repro-e83-asan --asan
python tools/tests/run_gsc_declaration_length_test.py --build-dir build/native-game-runtime/repro-e83-length
python tools/build_windows.py --output build/native-game-runtime/repro-e83-windows
```

Run duration with --asan for its second configuration. Test uses the established pinned archive/48-definition asset helper; private extracted commercial inputs are verified and removed. The summary records actual native commands, CPU/wall/peak memory, all binary hashes and exact +set probe profile. Native/supervisor process diagnostics are not active GAME tick or acceleration; A/B was not applicable to this correctness wiring. No new archive/release/download service.

Next **NGR-0117B4B2R**: use saved randomFloatRange:67 source witness and existing R232 range/typed float32 selection contracts. Establish the exact original range getter/draw/subtract/multiply/add and rounding boundaries before implementation. Reuse E0081 GetFloat proof; do not blindly co-select the incompatible old scalar-arithmetic/range profile or relax typed capabilities. Connect the proved shared RNG consumer, sufficient components/build, then one changed-frontier probe. Do not repeat current refusal, closed GetFloat/duration/model study, broad census or new original capture without need.

Technical81/count17 since anchor64; full Training70–72 overdue/BLOCKED unchanged E0071 input, last attempt69/passnull. No new full Training attempt. This query joins pending integration. World map retirement/notify/full magicbullet and duration per-query resource overhead remain open. No shared/client/module ABI, renderer, Pathfinder, Master, GSC or50ms/20Hz changes; full campaign/performance not claimed.
