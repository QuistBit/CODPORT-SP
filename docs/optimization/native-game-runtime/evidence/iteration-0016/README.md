# E0018 — принятая exact-byte проверка полных snapshots

Итерация0016/NGR-0108, родитель `2754d9bd18a56690f5bb307f243f25ebc8c1772a`. [Решение](decision.json) — **ACCEPTED**: только четыре Boolean-сравнения actor/entity внутри `ActorGenericTransactionCore` используют существующий производственный `R242ExactATRBytesEqual`. Размеры13376/3128байт, padding, allocations/copies, порядок двух callback fences, request/ref/lease CRT и все guards сохранены. [Patch](candidate.patch), [whole-file proof](four-site-proof.json), [независимый аудит](exact-fence-boundaries.md).

| Native component | CPU control→candidate, мкс/операцию | Медиана парной CPU-разницы | Победы |
|---|---:|---:|---:|
| ordinary,1owner |11.093750→7.441406|−33.1507%|8/8|
| specialized,1owner |10.937500→7.324219|−33.8632%|8/8|
| ordinary,32owners |14.375000→10.214844|−30.7134%|8/8|
| specialized,32owners |14.101563→9.589844|−30.7473%|8/8|

[Формальная серия](paired.json):64child processes,32чередующиеся A/B и B/A пары,400000операций на каждый child, всего25600000. Порядок cells также меняется. Все четыре cells прошли заранее установленный gate:≥5% медианное CPU improvement и≥6/8wins. Минимальный CPU child2.78125с; startup/prefill/cleanup входят в CPU, распаковка ресурсов — вне измерения. Wall-результаты сохранены отдельно, не используются как замена CPU. Peak working set одинаков для обеих сторон:10256384байт при1owner,15581184при32. VPS CommonKVM/4logicalCPU/8GB, AVX2 доступен, MSVC14.52.37025 x86, WindowsSDK10.0.26100.0; подробности окружения в [manifest](input-manifest.json). Pilot8процессов использовался только для калибровки и не заменяет эти32пары.

[Итог проверок](validation-summary.json): focused actual-header proof по1685893сравнения в каждом из4fresh canonical процессов и1ASan; control иcandidate каждый4canonical+1quiet+1ASan ×193+5+3cases; central15suites/16runs;12countedchildren с идентичными receipt/layout/counters/reallocations для control/candidate во всех6cells;5negative protocol checks. ASan stderr пуст. Проверены23binaryrecords,17compilerdependency manifests,33generator manifests,145rawlogrecords и удаление14private asset directories. [Логи](component-logs.json), [protocol negatives](comparison-protocol.json), [resource dependencies](existing-resource-dependencies.json).

Production src-tree кандидата `962e362c161c4392f6a2e8e661cfd87c64a3b680`; control `5c53f3c6a396a7021f6cc498f72c7ba1f54f3ce1`. В generator/report поле `source_tree` отражает родительский HEAD на момент сборки. Фактически скомпилированный кандидат установлен отдельно через hashes source/fragments, body reverse proofs, build IDs, actual compiler dependencies и candidate index src-tree. Для control исходный Generic host сохранён до изменения и проверен против родителя, другие идентичные исходники сверены в рабочей копии. Сырые и normalized text hashes имеют разные явно описанные роли.

[Все4модуля](build-manifest.json) собраны. [Реальный ENGINE/GAME bounded graph smoke](graph-smoke.json) опубликовал199nodes/2234links/20begin_refs, receipt1/target_status2, exit0; затем прежний отказ `maps/_load:51` из-за entity/level receiver. Session не started. Полный активный GAME tick, кампания, non-AVX hardware dispatch и non-vector compile fallback этой итерацией не подтверждены. Компонентный replay использует настоящие Invoke/Core/XAnim/Clone/parser и оригинальный ATR2078/five clips; current/controller/frame/resources заданы fixture, VM/Session/mounted/detached вне scope.

## Воспроизведение

В корне репозитория, после импорта MSVC x86 (`. .\tools\build_windows.ps1; Initialize-MsvcEnvironment`) и с Python3:

```powershell
$main = 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main'
python tools/tests/run_exact_bytes_test.py --build-dir build/reproduce-E0018/exact
python tools/tests/run_exact_bytes_test.py --build-dir build/reproduce-E0018/exact-asan --asan
python tools/tests/run_actor_setanim_transaction_test.py --main "$main" --build-dir build/reproduce-E0018/candidate/canonical
python tools/tests/run_actor_setanim_transaction_test.py --main "$main" --build-dir build/reproduce-E0018/candidate/quiet --timing
python tools/tests/run_actor_setanim_transaction_test.py --main "$main" --build-dir build/reproduce-E0018/candidate/asan --asan
python tools/tests/run_native_game_runtime.py --main "$main" --build-dir build/reproduce-E0018/central --rounds 1 --output build/reproduce-E0018/central.json
python tools/tests/verify_native_game_resource_manifest.py build/reproduce-E0018/central.json
```

Для control собрать те же3конфигурации родителя `2754d9b` в отдельной изолированной копии. Не перезаписывать candidate binary/generated fragments. Формальная команда принимает эти два actual quiet binaries; пути control/candidate должны соответствовать реальным местам сборки:

```powershell
python tools/tests/compare_actor_setanim_transactions.py --control '<control-copy>/build/reproduce-E0018/control/quiet/actor-setanim-transaction.exe' --candidate build/reproduce-E0018/candidate/quiet/actor-setanim-transaction.exe --main "$main" --output-dir build/reproduce-E0018/paired
python tools/tests/benchmark_actor_setanim_transaction.py --binary build/reproduce-E0018/candidate/canonical/actor-setanim-transaction.exe --main "$main" --output-dir build/reproduce-E0018/candidate-counts --ordinary-queries 64 --specialized-queries 64 --dense-queries 64 --rounds 1 --counted
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File tools/build_windows.ps1 -Output build/reproduce-E0018/windows-x86
python tools/tests/run_native_game_probe.py --runtime build/reproduce-E0018/windows-x86/bin --game 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty' --output build/reproduce-E0018/graph-smoke --timeout 120
```

Counted command выполнить также для control. Одиночный CLI functional run — сокращённая повторная проверка; принятые4canonical rounds и fresh-dispatch repetitions вместе с точными командами каждого child сохранены в [control](components-control.json), [candidate](components-candidate.json), [focused](exact-components.json) и [input manifest](input-manifest.json). Не запускать compilation/suites одновременно с timing. Новый output/build-dir должен быть пустым; исходные ресурсы не изменяются и не публикуются.

Пакет существенного этапа: `CODPORT-SP-native-game-runtime-E0018-windows-x86.zip`,4modules+launchers/config+SOURCE_SHA+manifest+README, без коммерческих ресурсов. Точный опубликованный SHA записывается в пакет после публикации, а не угадывается заранее. Игровые проверки: обычный/специализированный SETANIM на разных картах, animation/notetrack events, reentry/rollback/deletion/slot reuse, transitions/save-load, все остальные потребители Core и полный tick CPU. Параметры `+set` и hashes модулей находятся в build manifest. Клиентская интеграция требует отдельной приёмки.
