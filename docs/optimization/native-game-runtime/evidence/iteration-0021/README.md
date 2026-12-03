# E0023 — private ExactCurrent Scope factor

Итерация 0021/NGR-0113. E0023 принят — **ACCEPTED**, NGR-0113 DONE. Родительский коммит `36eb7831fc845e111321b05988885ad3c3e92788`, control src-tree `962e362c161c4392f6a2e8e661cfd87c64a3b680`, принятый candidate src-tree `eae7fc69f713d46159eed88441b5c9c26d36d975`. Изменён только private Scope factor в `stance-vm.inc`, SHA-256 `d09fb0fd53082bb3981f00e89a4982f0e0f82b56865b7fd360d504d03f3390ee`. Raw Current сохраняет имя, function-pointer identity и входной Scope. Все post-callback guards, порядок prechecks, request-by-value, checking/cancelled и membership-before-dereference сохранены. [Решение](decision.json), [предварительные критерии](acceptance.md), [source/lifetime proof](exact-current-boundaries.md).

## Результаты

Performance использует actual E0021 CPU-quiet на 8 cells legacy/stack×read/setter×1/32, N65536. Сохранены ScriptBytes, resource inputs, начальные состояния, budgets,64native calls/batch,wait0.05,normal50msadvances и compiler configuration. Formal128 children/8388608 operations:8 AB/BA pairs каждой cell. Pilot16 использовался отдельно, minimum formal child CPU2,1875 с. Собственные тяжёлые jobs завершены до timing.

До patch/timing закреплены независимые gates: каждая stack cell требует median paired CPU delta≤−3% и≥6/8 wins, каждая legacy cell≤+2%, maximum candidate peakWS≤maximum control peakWS+1048576B в каждой cell, каждый child CPU≥1 с. Все semantic/source/ASan/CPU/memory gates PASS, fallback ARCHITECTURAL_ONLY/STRUCTURAL_ONLY не использовался. Pair delta считается как `(candidate_cpu/control_cpu−1)×100%`, медиана берётся по восьми парам. Она не равна отношению независимых median CPU columns.

| Cell | CPU control→candidate, мкс/op | Median paired CPU delta | Wins | Wall control→candidate, мкс/op | CPU delta range |
|---|---:|---:|---:|---:|---:|
|read1/legacy|82,25441→79,27418|-5,42902%|7/8|83,74889→82,00124|-13,82716…2,92398%|
|read1/stack|44,10744→41,60404|-5,48048%|7/8|44,91554→42,50208|-11,70213…4,00000%|
|setter1/legacy|82,85046→81,89678|-0,72886%|4/8|84,47773→83,01194|-8,95954…5,15152%|
|setter1/stack|40,41195→37,43172|-8,18027%|7/8|40,69408→38,08535|-11,69591…6,25000%|
|read32/legacy|83,08887→78,79734|-6,27986%|7/8|83,99671→81,14407|-12,65207…4,37318%|
|read32/stack|44,34586→41,00800|-7,56757%|8/8|45,21702→41,39050|-11,34021…-1,80723%|
|setter32/legacy|76,53236→73,31371|-2,60586%|7/8|77,62539→74,83782|-8,74636…4,26829%|
|setter32/stack|39,57748→35,88200|-5,97871%|8/8|39,74936→36,57929|-15,38462…-2,97619%|

Измерен whole-child GetProcessTimes user+kernel CPU; wall и peakWS/pagefile сохранены отдельно. Включены startup/catalog parsing/script compilation/priming/VM array-index-checksum/native caller work/advances/final oracle/cleanup, PK3 preparation вне child. Individual paired CPU range−15,38462…+6,25% оставлен видимым. Stack выигрыш 5,48048…8,18027% относится к этому component workload, не к полному активному SV тику, FPS или original performance equivalence. Legacy medians отрицательны, но setter1 имеет 4/8 wins и принимается по своему no-regression gate. Memory columns — максимумы process peaks, экономия payload allocations не заявляется.

Полные CPU/wall/memory/dispersion и восемь memory comparisons сохранены в [paired report](paired.json) и[постоянной методике](../../BENCHMARKS.md). Control и candidate — разные pinned binaries и manifests, а не две сборки из candidate checkout.

Финальный differential выполнил 36 actual normal-API guard scenarios на control/candidate: canonical4+semantic-quiet1+ASan1 каждой стороны, всего 12 процессов. Все case dictionaries совпали. Проверены полные Actor13376/Sentient152/Entity3128, request bytes, callback order/count/typed arguments/results/errors и stage-aware setter contract. Единственное cross-process исключение — ASLR pointer Entity.targetname в bytes2548…2551. Внутри каждого run полный raw Entity oracle сохраняется; остальные bytes не нормализуются. Semantic quiet включает observations и не является performance CPU-quiet.

Прежний actual benchmark прошёл по 6 процессов каждой стороны, результаты и внешние callback counters равны. Old22caller/336GAME каждый в 3 configs, central15 suites/16 runs и resource dependency verifier PASS. Dev parser slot/schema/full-state oracle исправлены до timing, ранние результаты SUPERSEDED. Все 6 финальных differential configurations собраны заново. Полный каталог R43–R57 не объявляется пройденным по reduced-model tests. [Exact report](exact-components.json), [36 reference cases](exact-reference-cases.json), [control source](control-source.json), [candidate source](candidate-source.json), [patch](candidate.patch).

E0022 profiler compatibility прошла 9 процессов. Logical Current boundary объявлена явно: raw Current включает entry admission, validated helper на Exact path не включает Exact prechecks. Raw-local bypass исключает двойной wrapper entry; реальные raw guards и callback identities сохраняются. Positive logical entries21/18, whole22 receipt278Current и physical-QPC/partition/reverse/quiet-off/ASan gates PASS. Это совместимость наблюдаемости, **нового profile timing нет**. Новая mixed boundary делает старые raw E0022 durations несопоставимыми; уменьшение wrapper count не считается ускорением. [Compatibility report](profiler-compat.json).

Strict collector PASS:36 binary records,84 compiler dependencies,73 generator manifests,240 raw log records,24 final private directories removed и 3 superseded dev contexts отдельно.69 negative checks включают 55 structural,6 differential,5 CLI,2 real driver failures и 1 source gate. [Validation](validation-summary.json), [protocol](protocol.json), [input manifest](input-manifest.json).

## Lossless logs и provenance

[Component logs](component-logs.json) используют два объявленных `encoding`. Для `utf-8` raw bytes восстанавливаются как UTF-8 bytes поля `content`. Для `zlib+base64` нужно декодировать base64 из `content`, затем распаковать zlib. После любого варианта сравнить длину raw bytes с `bytes` и SHA-256 с `sha256` каждой stdout/stderr записи до дальнейшего текстового декодирования. Большие payloads сжаты losslessly, небольшие могут оставаться UTF-8. Отсутствующее stream-поле не является payload. Нельзя нормализовать CRLF или сравнивать compressed hash вместо raw hash.

Снимки `control-stance-vm.inc` и `candidate-stance-vm.inc` имеют `-text` в локальном `.gitattributes`. Это сохраняет raw CRLF и соответствующие SHA при Git checkout. Source-body normalization имеет отдельную роль и не заменяет raw snapshot hashes.

## Полная сборка и интеграционные границы

Все четыре MSVC x86 модуля PASS, accepted src-tree `eae7fc69f713d46159eed88441b5c9c26d36d975`. Actual copied GAME input соответствует candidate stance SHA, source/dependency/config provenance закреплена в [build manifest](build-manifest.json).

| Модуль | Bytes | SHA-256 |
|---|---:|---|
|WolfSP.exe|1985536|`5c809675ab8e6d6dcf3ac36ed83033ea0d8410249eb14547e14e3fb25348a80c`|
|qagamex86.dll|3972608|`9fad6dbf218be5e3d5edf9c214e0fdd0e2ed8d643b2be5a4d29f22a07ba0f946`|
|cgamex86.dll|1221632|`240f1be699adb09c23b21217940809deb031a2f6f2f7dd91021de04184d1c623`|
|uix86.dll|318976|`1d867bb051efb16aa02f6d90cbeb4745d294789c3843f0965d82a76a77fd94d2`|

[Bounded graph smoke](graph-smoke.json) — GRAPH_PUBLISHED_CONTINUATION_REFUSED, receipt1/nodes199/links2234/BeginRefs20,target_status2. Прежний maps/_load:51 receiver refusal сохраняется, Session не started. Reported parent HEAD — контрольная metadata; runtime_build_source указывает пересобранный candidate. Это не прохождение кампании и не full active tick.

Пакет `CODPORT-SP-native-game-runtime-E0023-windows-x86.zip` создаётся root после публикации с actual SOURCE_SHA, четырьмя модулями/config/README и без коммерческих ресурсов. Не утверждается, что архив уже создан; его фактический hash записывается во внешнем Git отчёте.

Параметры gameplay: `+set sv_fps 20 +set g_cod1GscStackVm 1 +set sv_framerate_smoothing 1 +set g_cod1FrameProfile 1 +set sv_gscTickProfile 1 +set logfile 2 +set com_asyncLog 1`. Отдельно нужны normal campaign stance read/setter/script events, callback refusal/reentry/wait, actor deletion/slot reuse, save/restore/transitions, полный активный тик и клиентская интеграция.

## Воспроизведение

Из корня репозитория в PowerShell/Python3. Новые build/output/scratch directories должны быть отдельными. Source control собирается из изолированной копии parent `36eb7831fc845e111321b05988885ad3c3e92788` и сохраняется до patch. Нельзя пересобрать control из candidate checkout. Для exact differential `--vm-source` принимает сохранённый control/candidate stance-vm.inc; этот semantic quiet не является performance binary.

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
$main = 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main'
# Control-copy обозначает отдельную pinned копию родительской ревизии.
python tools/tests/run_actor_stance_exact_current_test.py --main "$main" --vm-source docs/optimization/native-game-runtime/evidence/iteration-0021/control-stance-vm.inc --build-dir build/exact-current-repeat/control
python tools/tests/run_actor_stance_exact_current_test.py --main "$main" --vm-source docs/optimization/native-game-runtime/evidence/iteration-0021/candidate-stance-vm.inc --build-dir build/exact-current-repeat/candidate
python tools/tests/run_actor_stance_exact_current_test.py --main "$main" --vm-source docs/optimization/native-game-runtime/evidence/iteration-0021/candidate-stance-vm.inc --timing --build-dir build/exact-current-repeat/candidate-semantic-quiet
python tools/tests/run_actor_stance_exact_current_test.py --main "$main" --vm-source docs/optimization/native-game-runtime/evidence/iteration-0021/candidate-stance-vm.inc --asan --build-dir build/exact-current-repeat/candidate-asan
python tools/tests/run_actor_stance_session_bench_test.py --main "$main" --timing --build-dir build/exact-current-repeat/candidate-cpu-quiet
```

Control CPU-quiet benchmark собирается тем же `run_actor_stance_session_bench_test.py --timing` в pinned parent copy. Повторить canonical/semantic-quiet/ASan для обоих source вариантов; принятые 4 canonical+1 quiet+1 ASan каждой стороны —12 свежих процессов по 36 cases. Один CLI runner по умолчанию исполняет один процесс.

Ниже — фактические retained benchmark binaries принятой серии, напрямую из[paired.json](paired.json). Для новой серии замените оба пути на соответствующие свежие pinned builds. Сначала pilot, затем formal в другом пустом output-dir; число pairs фиксировано driver, `--pairs` не используется.

```powershell
$control = 'build/native-game-runtime/iteration-0021/control/cpu-quiet/actor-stance-session-bench.exe'
$candidate = 'build/native-game-runtime/iteration-0021/candidate/cpu-quiet/actor-stance-session-bench.exe'
python tools/tests/benchmark_actor_exact_current.py --control "$control" --candidate "$candidate" --main "$main" --output-dir build/exact-current-repeat/pilot --queries 65536 --pilot-only
python tools/tests/benchmark_actor_exact_current.py --control "$control" --candidate "$candidate" --main "$main" --output-dir build/exact-current-repeat/paired --queries 65536
```

До timing закончить semantic/ASan/old22/336/central/resource checks. Не компилировать и не запускать собственные тяжёлые jobs параллельно measurements. Actual commands, binary/manifest hashes и build identities сохранены в reports. Original ATR извлекаются приватно, cleanup проверяется, коммерческие bytes не публикуются.

После timing отдельно проверить protocol gates:

```powershell
python -B tools/tests/verify_actor_stance_exact_current_protocol.py --repo . --guard-build-root build/native-game-runtime/iteration-0021/exact-final --benchmark-build-root build/native-game-runtime/iteration-0021 --main "$main" --output build/protocol-recheck.json --scratch work/protocol-recheck --allow-native
```

Пути относятся к retained final builds этой итерации. Для новых builds укажите их фактическую guard/benchmark layout. Protocol fault injections проверяют acceptance gate, не являются production failures.

## Восстановление packaging и следующий шаг

Root создаёт E0023 archive после source commit с фактическим SOURCE_SHA. Commit/archive SHA заранее не задаются. Source/archive receipt сохраняется в outputs JSON/report вне Git. Следующий запуск сперва проверяет receipt и восстанавливает packaging при его отсутствии; только после этого переходит к NGR-0201.


Следующий NGR-0201 TODO — bounded native-on, warmed same-tick Look YAW_LIMITS→ActorLookApply→existing Core dense2078 baseline. Нужен новый exact ActorLookApply replay на actual Look arithmetic/header, с independently verified dense branch,64-byte Look oracle, неизменными 2078 node/notify/name cells, callback/refusal/reset/revision/lease и cleanup. Clone/pool/allocation/copy/dense validation/import costs считаются отдельно до CPU/wall/memory repetitions. Простой whitelist ActorLookApply не предлагается: нынешний Apply пишет live64-byte lookCells до final fence и может нарушить rollback. Look cost ещё не измерена, SETANIM dense numbers не являются прогнозом. P2 patch в E0023 не выполнялся. [Точный план](exact-current-boundaries.md).
