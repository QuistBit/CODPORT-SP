# E0031 — true-quiet actual GetEye/FACE baseline

**ACCEPTED_BOUNDED_GETEYE_FACE_BASELINE**, итерация 0029, NGR-0115B DONE. Parent `669ea3ec11970a2f851611711f406d8da83741dc`, production src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a` не изменён. Части A/B задачи NGR-0115 завершены, broader NGR-0104 остаётся открытой. Это baseline существующих NativeDObj1/dense0, нового production gain нет. E0030 evidence и протокол до pilot сохранены без изменений, автоматизация ACTIVE каждые 30 минут. [Acceptance](acceptance.md) · [Decision](decision.json) · [Validation](validation-summary.json)

## Что измерено

Реальный принятый путь GetEye→Unmounted→non-scripted/sourcePose0 Face Matrix→sample/resource/2078 Acquire/cache/Plan/Build/World. Запрашивается TAG_EYE77 на original104-bone assembly, native использует 9 нужных rows. Original headlook2041 и pose фиксированы; 1/32 owners делят одну composition. N — общее число queries, round-robin и кратно32. Backend фиксирован для всех public Tag/Eye calls, включая prime; независимый dense-math oracle его не переключает.

Clock/private Frame/eligibility и broad storage/map/FS/outer Current остаются bounded fixtures. Source/scripted/jumper/MG и VM/Session/live campaign authority не приняты. [Source boundary](quiet-source-boundary.md)

Whole-child interval включает decode оригинальных ресурсов, setup/primes, полные fixture oracles, hot loop, checksum и cleanup. Extraction original56 выполняется до child в удаляемом temporary context. В loop остаются volatile-loaded actual Invoke и opaque volatile Current/gate, accepted count, три raw vector words и owner checksum. SET/reset/pose stepping в loop нет. Это warm fixed-pose workload, а не модель первого запроса после каждого нового pose при20Гц или текущей частоты campaign queries.

Обе новые конфигурации обходят старые EF spies/ledger/EFTryAlloc/Current fault hooks, EFacts/cache/Plan/Sample/Build observers, Matrix64/DensePose captures, EFQuery/EFPair и per-query generic FNV scans. BF counters существуют только у companion. Все production Scope/Fence/buffer/lease/private/Acquire/math/CRT операции сохранены, включая Plan с count0. E0007 shortcut не возвращался. [Source audit](quiet-source-audit.md) · [Readback](source-chain-readback.json)

## Functional и provenance

Три builds и шесть default children по12 cases —72 case executions: counted4, CPU-quiet1, ASan-quiet1. Отдельно выполнены 12 tiny CLI children с N128, четыре cells каждой конфигурации. Это не новый прогон старого21-case suite; frozen E0030 proof126 cases/312 matches переиспользован отдельно. Protocol PASS —737 typed negatives, два input-integrity refusals с восстановлением и9 CLI exits2. [Components](components.json) · [Protocol](protocol-checks.json) · [Reused proofA](reused-proof-receipt.json)

Collector принял12 actual dependency records,31 generator manifests,392 distinct current compiler/SDK inputs,90 source-body bindings,12 typed layouts и3 SET/Core/Acquire ancestry readbacks. Сохранены105 lossless process records. Все7 accepted private contexts удалены: component3, central2, pilot1, formal1. Composition contexts содержали по56 original resources. Три dev contexts и4 superseded attempts сохранены отдельно; commercial bytes не публикуются. [Manifest](input-manifest.json) · [Compiler deps](compiler-dependencies-01.json) · [Generators](generator-manifests-01.json) · [Logs](raw-logs-01.json) · [Superseded](superseded-attempts.json) · [Audit](final-audit.md)

## Результаты baseline

Один pilot по4 cells: N32768,131072 queries, minCPU1,578125с≥1,5с. Формула увеличения N не понадобилась. Общий N32768 закреплён до formal. Завершены32 children/16 pairs/1048576 queries —8 alternating AB/BA pairs на owner cell, каждый CPU≥1с (minimum1,609375с). Собственных parallel heavy jobs не было. Acceptance SHA `c0711c2c94e67a7941a8f60935f2d6e3549292cd1f13d745ead00677acc3ccc1` не изменялся. [Calibration plan](calibration-plan.json) · [Pilot](pilot-01.json) · [Formal](formal.json) · [Independent summary](paired-independent-summary.json) · [Statistics](statistics-check.json)

| Owners | Existing backend | Median CPU, мкс/query | Median wall, мкс/query | Process CPU range, с |
|---|---|---:|---:|---:|
| 1 | native1 | 50,783157 | 52,392613 | 1,609375…1,765625 |
| 1 | dense0 | 101,089478 | 103,257784 | 3,093750…3,546875 |
| 32 | native1 | 76,055527 | 77,141382 | 2,265625…2,687500 |
| 32 | dense0 | 132,322311 | 134,402338 | 4,015625…4,640625 |

| Owners | Paired median CPU native/dense | Paired median wall native/dense | MaxWS native/dense, B | Max pagefile native/dense, B |
|---|---:|---:|---:|---:|
| 1 | 0,49651025 | 0,50365928 | 20287488/20279296 | 18407424/18407424 |
| 32 | 0,58017601 | 0,57520402 | 25743360/25546752 | 26849280/26849280 |

Парные ratios не являются отношением независимых medians. Это диагностическое сравнение существующих режимов, а не новый revision gain; численных speed/wins/memory-improvement gates не было. Все samples/ranges/order и VPS dispersion сохранены. CPU user+kernel измерен отдельно от wall. Peaks относятся ко всему child/setup/oracle, не payload savings или isolated Invoke CPU. Умножать этот warm baseline на historical/static frequency для full-tick saving нельзя.

## Counters и cleanup

На query —4alloc/4free и50696 requested bytes,7 Current callbacks,17 Scope,40 buffer и24 lease checks;3 FaceFence/6 FaceCurrent. В native warm path выполняются1 Acquire/1 cache/1 Plan, но planned rows/import/sample/build равны0. Dense выполняет full sample/build104 bones. Explicit macro-covered memcpy requests —60calls/34676B у native,257calls/51088B у dense. Не включены C struct assignments, calloc zeroing и minimal checksum extraction; это не physical traffic или CPU attribution.

Старый EF ledger обойдён, !efLive0 не подтверждает новое heap tracking. Cleanup обоснован actual private ownership/retirement checks, горячим counted balance4/4, ASan и неизменённым E0030 tracked-lifetime proof. Нового universal allocation ledger/leak proof нет. Generic FNV — in-process32 Generic headers/nodes/notify/initialized name prefix, не exact whole Actor/Entity/GAME state. [Declared scopes](validation-summary.json)

## Следующий этап

Нового production изменения/full-module build/archive нет, предыдущая accepted E0029 source5aee остаётся reference. NGR-0116 сначала изучает existing history/purity/admission/writer map для private validated FaceSample с known pure Uninterrupted. Potential2alloc/16504B не означает CPU saving. Требуется сохранить все56/weighted-leaf checks, live published ClosureView после header validation, public API/external callback/fence/lease contracts. Snapshot reuse допустим только внутри closed interval, не через shallow-copy или cross-callback certificate. Candidate и будущие paired gates не разрешаются автоматически. [Source context](quiet-source-boundary.md)

## Воспроизведение

Каждая builder CLI по умолчанию компилирует одну конфигурацию и запускает один default12-case child. Принятая серия внешним orchestrator повторяла counted binary в4 свежих children; CPU-quiet и ASan-quiet — по одному. Tiny CLI и formal выполнялись отдельно. Все exact commands/orchestrator sources сохранены в evidence.

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
python -B tools/tests/run_actor_eye_face_benchmark_test.py --main 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main' --build-dir build/eye-face-baseline-repeat/counted
python -B tools/tests/run_actor_eye_face_benchmark_test.py --main 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main' --build-dir build/eye-face-baseline-repeat/quiet --timing
python -B tools/tests/run_actor_eye_face_benchmark_test.py --main 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main' --build-dir build/eye-face-baseline-repeat/asan --timing --asan
```

Pilot и formal используют тот же verified quiet directory, новые output/log paths и общий N, выбранный до formal. Здесь показан N32768 принятого прогона; в новой среде сначала выполнить заявленную калибровку.

```powershell
python -B tools/tests/benchmark_actor_eye_face.py --build-dir build/eye-face-baseline-repeat/quiet --main 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main' --iterations 32768 --output build/eye-face-baseline-repeat/pilot.json --pilot-only
python -B tools/tests/benchmark_actor_eye_face.py --build-dir build/eye-face-baseline-repeat/quiet --main 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main' --iterations 32768 --output build/eye-face-baseline-repeat/formal.json
```

E0030 `--timing` остаётся semantic-quiet старого proof, это другой tool. Source/authority ограничения, full campaign/player lifecycle, r236 pose и full active tick остаются отдельно; этот прогон не проверяет actor update/render frequency. [Orchestrators](orchestrator-sources.json) · [State](../../STATE.md)
