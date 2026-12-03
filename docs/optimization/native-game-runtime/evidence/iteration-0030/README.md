# E0032 — private FACE sampler отклонён

Итерация 0030, NGR-0116 REJECTED. Parent `ad0f2c0a984a20f002717a0b96f7a81bf7b4545f`, restored production src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a`. Tested candidate `53ac76c77863e305218eb77927a229fbf0c9f8b3` не принят. [Решение](decision.json) · [Неизменный prepatch protocol](acceptance.md) · [Восстановление](restoration.json)

Гипотеза reuse GF-owned snapshots и повторного range admission внутри known callback-free non-scripted/sourcePose0 interval прошла bounded source/lifetime proof. Public arbitrary callbacks, свежие ownership guards, full 56 nodes/weighted-leaf projection и live ClosureView сохранялись. Предполагаются valid live C objects/resource extents; raw dangling/corrupt/future-stack pointers не входят в доказательство. [Source boundary](source-boundary.md) · [Actual-source audit](actual-source-audit.md)

## Результат и область

Control был собран до actual patch. Final-v2 control/candidate — 3 builds каждой стороны, canonical ×4/CPU-quiet ×1/ASan-quiet ×1, всего 12 fresh children ×42 = 504 case executions. Каждый содержит 12 inherited и 30 public sampler cases; 24 tiny CLI N128 отдельно. Public suite проверяет оба callback sites, selected mutations/refusals, alias/null/tick/coverage, public malloc failures и recovery.29 recoveries остаются в том же мире; case 29 — explicit payload teardown/fresh-world recovery, не actual GenericRetire/delete/slot recreation и не state equality всего мира. Только declared result.production_changed metadata нормализуется между сторонами после strict side validation; raw receipts сохранены. [Control](components-control.json) · [Candidate](components-candidate.json)

Protocol 3214 typed negatives+6 actual input tamper/restored+18 CLI exit2, central 15 suites/16 runs PASS. Clock/eligibility/broad authority остаются bounded fixtures; VM/Session/source-pose/full active tick не проверены. Directed hostile-FPU runtime всей композиции не заявляется. [Protocol](protocol-checks.json) · [Central](central-regressions.json)

Один 8-child pilot дал minCPU 1,515625 с, общий N32768 фиксирован до formal. Полная 64-child/32 pair серия дала 2097152 queries, minCPU 1,5 с; native/dense×1/32 owners, 8 AB/BA pairs каждой cell. Whole-child CPU/wall включают setup/decode/prime/oracles/checksum/cleanup, original 56 extraction вне child. Prebuilt requests, fixed backend и minimal checksum не отменяют production checks. [Calibration](calibration.json) · [Raw formal](paired.json)

| Backend / owners | CPU control→candidate, мкс/query | Wall control→candidate, мкс/query | Paired CPU median | Wins /8 | Gate |
|---|---:|---:|---:|---:|---|
| native / 1 | 51,498413→50,067902 | 52,266394→50,918828 | -3,697776% | 5 | FAIL |
| dense / 1 | 97,274780→94,890594 | 101,317271→98,688541 | -4,005636% | 5 | PASS |
| native / 32 | 72,002411→72,002411 | 73,806908→73,454585 | -0,653623% | 5 | FAIL |
| dense / 32 | 128,030777→119,924545 | 130,902975→123,653351 | -4,963880% | 8 | PASS |

Native с одним владельцем не прошёл порог ≥6 выигравших пар. Native с 32 владельцами не прошёл CPU ≤−3% и ≥6 пар. Обе dense cells и ограничения WS/pagefile прошли. Кандидат REJECTED по заранее заданным критериям, без ARCH fallback и без заявления нового ускорения. Подтверждённой регрессии не установлено. Не повторять опыт без новых существенных evidence. Все per-pair deltas, ranges и outliers сохранены; ratio абсолютных медиан не подменяет paired median. [Independent arithmetic](paired-independent-summary.json)

Counted allocations 4→2, requested 50696→34192 B; native explicit copies 60/34676→56/17612 B, dense 257/51088→253/34024 B, buffers 40→38, остальные counts unchanged. Это intercepted memcpy requests, не весь compiler/physical traffic и не CPU attribution. [Counters](counter-comparison.json)

Pre-restore collector проверил tested source, compiler/transform/reverse и raw logs; root затем восстановил только 2 owned source files/index. Finalizer отдельно подтвердил exact prepatch raw bytes и LF→Git blobs. Нового full-module build/graph/archive нет, прежний E0029 source 5aee / build остаётся reference. [Candidate validation](candidate-validation.json) · [Retained patch](tested-candidate.patch) · [Raw candidate sources](tested-candidate-sources.json) · [Final validation](validation-summary.json)

21 binary records, 15 actual dependency manifests, 55 generators, 566 distinct current inputs, 180 production body bindings+6 private helpers и отдельно 6 allocator diagnostic clones, 24 typed layouts и 195 lossless process records.10 final private contexts удалены; 7 superseded attempts/7 contexts сохранены отдельно с реальными exit/stderr. Ancestor manifests подтверждают generation/reverse, не отдельную compilation. Commercial payloads не публикуются. [Manifest](input-manifest.json) · [Superseded](superseded-attempts.json) · [Source bindings](source-chain-readback.json)

## Воспроизведение

Работать в изолированной checkout с production source 5aee и текущими тремя sampling tools. Сначала собрать control; затем применить только [tested-candidate.patch](tested-candidate.patch) и собрать candidate при том же HEAD/compiler. Control inputs проверяются по retained snapshots, candidate — по actual source. Не применять rejected patch к рабочей production ветке ради дальнейшей разработки.

Каждая builder CLI по умолчанию исполняет один 42-case child. Четыре canonical repeats, tiny children и paired series запускаются внешней orchestration; exact команды и scripts сохранены в [orchestrator sources](orchestrator-sources.json).

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
$main = 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main'
python -B tools/tests/run_actor_face_sampling_test.py --main $main --build-dir build/sampling-repeat/control/counted
python -B tools/tests/run_actor_face_sampling_test.py --main $main --build-dir build/sampling-repeat/control/quiet --timing
python -B tools/tests/run_actor_face_sampling_test.py --main $main --build-dir build/sampling-repeat/control/asan --timing --asan
# В изолированной checkout применить только tested-candidate.patch перед следующими командами.
python -B tools/tests/run_actor_face_sampling_test.py --main $main --build-dir build/sampling-repeat/candidate/counted --candidate
python -B tools/tests/run_actor_face_sampling_test.py --main $main --build-dir build/sampling-repeat/candidate/quiet --candidate --timing
python -B tools/tests/run_actor_face_sampling_test.py --main $main --build-dir build/sampling-repeat/candidate/asan --candidate --timing --asan
```

Pilot/formal используют новые output/log paths и общий N. Ниже N32768 завершённого опыта; в новой среде сначала выполнить predeclared minCPU-калибровку.

```powershell
python -B tools/tests/benchmark_actor_face_sampling.py --control build/sampling-repeat/control/quiet --candidate build/sampling-repeat/candidate/quiet --main $main --iterations 32768 --output build/sampling-repeat/pilot.json --pilot-only
python -B tools/tests/benchmark_actor_face_sampling.py --control build/sampling-repeat/control/quiet --candidate build/sampling-repeat/candidate/quiet --main $main --iterations 32768 --output build/sampling-repeat/paired.json
```

Raw log records содержат lossless `zlib+base64`: base64 decode → zlib decompress, затем проверить bytes/SHA256. Metadata original-resource hashes остаются доступными, payloads живут только в disposable temp contexts вне retained evidence/build и удалены. Следующий NGR-0117 — actual admission/provider closure/cost до нового candidate; automation ACTIVE каждые 30 мин. [State](../../STATE.md)
