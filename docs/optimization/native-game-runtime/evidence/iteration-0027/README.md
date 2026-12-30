# E0029 — actual-source GETEYE exact snapshots

**ACCEPTED**, итерация0027, NGR-0114 DONE. Parent `cbf730dab5f914e8b3a469a635d28ebc18bfaa4a`, control src-tree `f0c1edaf5900c40a11e7094f2b9f03e78fa92554`, accepted candidate `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a`. Автоматизация ACTIVE каждые30 минут. [Критерии до patch/timing](acceptance.md) · [Решение](decision.json) · [Collector](validation-summary.json)

Изменены только два ActorEyeSnapshots `!memcmp` expressions на existing R242ExactATRBytesEqual. Сохранены полные Actor13376/Entity3128 включая padding, ActorLookScope и actor-before-body short-circuit order, три snapshot sites/шесть predicates успешного caller, allocations/request/reply/providers/math/FP/fences. Exact header/backend/shared/client/originalGSC не менялись. Control построен до patch, candidate из actual modified source без overlay. [Source reverse](candidate-source.json) · [Patch](candidate.patch) · [Точная граница](geteye-source-boundary.md)

## Проверки и область результата

Шесть builds — control/candidate×counted/CPU-quiet/ASan. Каждая сторона прошла canonical4/semantic-quiet1/MSVC x86 ASan1, всего12 fresh functional children×834=10008 case executions, stderr пустой. Tiny18 содержат12 counted path checks и6 CPU-quiet zero-observation checks. Central15 suites/16 runs PASS. Fresh834 cases проверяют выбранные mutation/FP/provider/buffer/refusal paths, а exhaustive per-byte/guard-page exact backend evidence reuse unchanged из E0018 (5 focused children), нового focused run нет. [Control](components-control.json) · [Candidate](components-candidate.json) · [Differential](differential.json) · [Focused reuse](reused-exact-proof.json)

Actual EyeInvoke/Look bodies и GAME layouts исполняются в fixture-bounded replay. Underlying Matrix provider/resources/clocks/VM authorities сохраняют явно описанные leaves; это не полный GETEYE production provider chain. В allocations и callback/validation paths сокращений нет. Предыдущие E0005 matrix-origin, E0007 warm-plan и E0014 composition footprint — другие изменения, их evidence здесь не подменяет свежую проверку.

Collector принял19 actual compiler dependency records,31 generator manifests и1123 distinct current compiler/SDK inputs. Сохранены124 lossless raw logs,2 private original-resource contexts удалены. Superseded/rejected attempts этой итерации нет. Все final commands/defines/Includes/source/fragment/binary hashes связаны input manifest. [Manifest](input-manifest.json) · [Central](central.json)

## Формальное измерение

Pilot6 children N1000000, minCPU6,53125с, зафиксировал workload до formal. Formal48 children/48000000 операций,8 alternating AB/BA pairs каждой face/turret/unmounted route, N1000000 каждого child, minCPU6,0625с. Собственных parallel heavy jobs во время formal не было. Каждая route прошла median paired CPU≤−3%, ≥6/8wins и max peakWS/pagefile≤control max+1MiB, без ARCHITECTURAL_ONLY.

| Route | CPU control→candidate, мкс/op | Median paired CPU delta | Wins | Wall control→candidate, мкс/op |
|---|---:|---:|---:|---:|
| face | 13,9765625→6,6796875 | −51,594552% | 8/8 | 14,11549775→6,77057225 |
| turret | 13,0859375→6,2265625 | −52,194071% | 8/8 | 13,28142440→6,29467075 |
| unmounted | 13,5234375→7,3437500 | −45,528431% | 8/8 | 13,69637660→7,44990935 |

Все24 пары дали меньший candidate CPU; paired median не равен отношению независимых medians. Paired wall medians delta —−50,994506/−51,848482/−45,416874%. Max peakWS control/candidate одинаков:9875456/9871360/9875456B по routes; pagefile одинаков или candidate ниже4096B. Это process-page variation, не уменьшение структуры или allocations. [Raw pairs/samples](paired.json) · [Независимый пересчёт](paired-independent-summary.json) · [Pilot](pilot.json)

GetProcessTimes user+kernel CPU относится ко всему child с setup/hot loop/exact checks/cleanup, wall и peakWS/pagefile измеряются отдельно. Accepted speed claim ограничен этими component workloads. Полный активный SV тик, FPS, прохождение кампании и original performance equivalence не приняты. Simulation остаётся50мс/20Гц.

## Сборка и передача

Full Windows x86 WolfSP/GAME/CGAME/UI build PASS на actual candidate5aee. Copied Generic/Look/exact-header rawSHA и emitted GAME dependencies проверены. Graph runtime связан с этим build, тогда как HEAD:src до commit отражал control. Bounded graph exit0 сохранил receipt1/nodes199/links2234/BeginRefs20/target2 и stock maps/_load:51 continuation refusal/noSession, не full campaign/player lifecycle. [Build](build-manifest.json) · [Graph](graph-smoke.json)

| Модуль | Bytes | SHA256 |
|---|---:|---|
| WolfSP.exe | 1985536 | `aaefc5c664582f00ec45a274bbf694e73d73eb4d925a4e2fac20c1b9d14ea75e` |
| qagamex86.dll | 3973120 | `003b66342c7d230549c16b6f8d50f580402c354c64a76b173c143b5c8b14799d` |
| cgamex86.dll | 1221632 | `906e683921225501825e15408aaab5b48881a7642d060f1c9679688f2ea05654` |
| uix86.dll | 318976 | `01b2b0c625c08aa054c837411eb676a93c89c659a1b65842e55d2a02ce31596c` |

Параметры gameplay diagnostics — `+set sv_fps 20 +set g_cod1GscStackVm 1 +set sv_framerate_smoothing 1 +set g_cod1FrameProfile 1 +set sv_gscTickProfile 1 +set logfile 2 +set com_asyncLog 1`. На подходящем Windows ПК проверить real-resource GETEYE face/turret/unmounted outputs/FP, callbacks/mutation/refusal/deletion/reset/reuse, notify/events, transitions/save-restore. Full active tick и client integration отдельно. Original Main/OpenAL в архив не включаются.

Root создаёт `CODPORT-SP-native-game-runtime-E0029-windows-x86.zip` после source publication с actual SOURCE_SHA и JSON receipt в outputs. Неизвестные commit/archive hashes заранее не задаются. Перед следующей итерацией проверить receipt; при отсутствии завершить упаковку уже принятого source. Затем NGR-0115 — actual GETEYE→FACE Matrix provider composition, reuse E0013+bone/cache, сначала source/lifetime/output proof и baseline с явными оставшимися authority leaves, без нового production candidate. Campaign/player и r236 pose blockers сохраняются. [Текущий state](../../STATE.md)

## Воспроизведение

A/B нужно строить в отдельной рабочей копии с common parent HEAD `cbf730dab5f914e8b3a469a635d28ebc18bfaa4a`: сначала control до двух-expression patch, затем actual candidate при том же HEAD. Из уже принятого candidate source нельзя получить control одним ложным flag. Builder проверяет exact source shape и не применяет overlay.

CLI ниже компилирует одну конфигурацию и по умолчанию запускает **один** functional child. В принятой серии внешний orchestrator запускал counted/canonical binary ещё в3 свежих children; semantic quiet и ASan по1 child каждой стороны. Tiny three-route проверки выполнялись отдельными children и не являются default runner action.

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
python -B tools/tests/run_actor_eye_snapshot_test.py --build-dir build/eye-repeat/control-counted
python -B tools/tests/run_actor_eye_snapshot_test.py --build-dir build/eye-repeat/control-quiet --timing
python -B tools/tests/run_actor_eye_snapshot_test.py --build-dir build/eye-repeat/control-asan --asan
```

После exact двух-expression source patch использовать новые directories и те же команды с `--candidate`. Для pilot и formal нужны retained CPU-quiet directories, не paths EXE. Output report/log paths должны быть новыми.

```powershell
python -B tools/tests/benchmark_actor_eye_snapshot.py --control build/eye-repeat/control-quiet --candidate build/eye-repeat/candidate-quiet --iterations 1000000 --output build/eye-repeat/pilot.json --pilot-only
python -B tools/tests/benchmark_actor_eye_snapshot.py --control build/eye-repeat/control-quiet --candidate build/eye-repeat/candidate-quiet --iterations 1000000 --output build/eye-repeat/paired.json
```

Full-module build и bounded graph воспроизводятся последовательно после semantic gates, отдельно от formal measurement. Никаких принудительных client/player bypass.

```powershell
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File tools/build_windows.ps1 -Output build/eye-repeat/windows-x86
python -B tools/tests/run_native_game_probe.py --runtime build/eye-repeat/windows-x86/bin --game 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty' --output build/eye-repeat/graph-smoke --timeout 120
```
