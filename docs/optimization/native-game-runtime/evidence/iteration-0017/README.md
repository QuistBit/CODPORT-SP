# E0019 — production GAME stance replay

Итерация0017/NGR-0109, parent `09582351ab08d266b63a3adb99fbc704adb8229f`. [Решение](decision.json) — `ACCEPTED_COMPONENT_BASELINE`. Whole production stance adapter, actual registry/entity helpers, data/path kernel и полные GAME layouts воспроизводятся без графического клиента. Production src-tree `962e362c161c4392f6a2e8e661cfd87c64a3b680` не изменён. [Критерии до измерений](acceptance.md), [аудит и границы](stance-query-boundaries.md), [итог](validation-summary.json).

336cases прошли canonical×4, quiet×1 иMSVC x86 ASan×1, stderr пустой. Матрица192read:156accepted (60allowed1/96allowed0),36отказов;12valid setter combinations. Дополнительно проверены callback mutation, retirement/slot reuse, time/epoch/reset, отказ выделения, nonce overflow, nested entry, NULL/private outputs и cleanup/recovery. Реальные Session/VM admission и graph flags заданы fixtures;4path-provider cases не исполняют Pathfinder. Последний read-buffer callback не имеет последующего GAME scope check; тест явно сохраняет source-faithful допуск при искусственной mutation+authority=true. Это не доказательство корректности полного caller lifecycle. [Компоненты](components.json), [первичные логи](component-logs.json).

| Workload | CPU, мкс/операцию, медиана | CPU min…max, с/child | Wall, мкс/операцию, медиана | Peak working set, байт |
|---|---:|---:|---:|---:|
| read,1actor |4.7421875|4.65625…5.359375|4.83190255|9015296|
| setter,1actor |4.1562500|4.078125…4.421875|4.30057425|9015296|
| read,32actors |5.2343750|5.06250…5.703125|5.40749650|9019392|
| setter,32actors |4.3906250|4.31250…4.578125|4.55552220|9019392|

[Formal baseline](baseline.json):24quiet child, по6каждой cell,1000000операций/child, всего24000000; порядок cells чередуется прямой/обратный. Все child CPU≥4.078125с. [Pilot](pilot.json):4child, только калибровка. Это один source baseline разных workloads, не A/B-кандидаты и не ускорение. Process user+kernel CPU включает startup/owner priming/cleanup, per-iteration request construction, CHECK/checksum и controlled callbacks; это не изолированный native handler CPU. Wall и peak pagefile сохранены отдельно. Собственные компиляции/suites завершены до timing. VPS CommonKVM/4logicalCPU/8GB, AVX2, MSVC14.52.37025 x86/SDK10.0.26100.0; подробности в [manifest](input-manifest.json). Полный GAME tick/кампания/соответствие CPU оригиналу не установлены.

[CountedN64×4cells](counts.json) подтвердил: один malloc/free frame16896байт на query; read5leases/5Current/2Buffers и4full scopes (8actor/entity exact calls/66016байт); setter4/4/2 и3scopes (6calls/49512байт). Эти exact bytes исключают отдельные CRT comparisons request/seal/lease/sentient. Frame zero16896байт плюс5×40read/4×40setter lease zero. Explicit memcpy calls0 в данных no-goal workloads **не учитывают** C aggregate assignments snapshots: их отсутствие не заявляется. Flags provider0 в timing, controlled path cases отдельно. Нельзя считать эти byte/call totals CPU attribution или основанием автоматически удалять guards/zeroing.

Strict provenance:18binaryrecords,12compilerdependency manifests,19generator manifests,75rawlogrecords. Фактические compiler command/build ID, whole stance reverse-body proof, registry layout/core extraction, headers и raw source/fragment hashes сверены.2private central resource directories удалены. Central15suites/16runs PASS и [resource dependency verifier](existing-resource-dependencies.json) PASS. [11negative protocol checks](protocol.json) отвергают malformed types/checksum/counters/buildID, actual exit0 functional child без benchmark receipt и явно injected diagnostic stderr успешного64query child. Инъекции протокола не являются production failures.

Полная4module сборка E0018 проверена по прежнему source tree,4binary hashes и3configuration hashes: [reference](production-build-reference.json). Новая модульная сборка/архив в E0019 не создавались. Ранее подготовленный E0018 архив остаётся актуальным для этого production tree. Full campaign startup сохраняет прежний внешний blocker `maps/_load:51`/player lifecycle; нового graph smoke не выполнялось.

## Воспроизведение

В корне репозитория из MSVC x86 developer environment, Python3; directories должны быть новыми либо пустыми:

```powershell
python tools/tests/run_actor_stance_query_test.py --build-dir build/stance-repeat/canonical
python tools/tests/run_actor_stance_query_test.py --timing --build-dir build/stance-repeat/quiet
python tools/tests/run_actor_stance_query_test.py --asan --build-dir build/stance-repeat/asan
python tools/tests/benchmark_actor_stance_query.py --binary build/stance-repeat/canonical/actor-stance-query.exe --output-dir build/stance-repeat/counts --queries 64 --rounds 1 --counted
python tools/tests/benchmark_actor_stance_query.py --binary build/stance-repeat/quiet/actor-stance-query.exe --output-dir build/stance-repeat/pilot --queries 1000000 --pilot-only
python tools/tests/benchmark_actor_stance_query.py --binary build/stance-repeat/quiet/actor-stance-query.exe --output-dir build/stance-repeat/baseline --queries 1000000 --rounds 6
python tools/tests/run_native_game_runtime.py --main 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main' --build-dir build/stance-repeat/central --rounds 1 --output build/stance-repeat/central.json
python tools/tests/verify_native_game_resource_manifest.py build/stance-repeat/central.json
```

Central commands выполнить до timing. Для принятой серии4fresh canonical executions/quiet/ASan exact commands и stderr сохранены в components/manifest/logs. Сам stance component не требует commercial resources; central original-resource suites используют pinned Steam PK3 приватно, bytes не публикуются. Quiet manifest, checksum/layout/build identity и нулевые observations обязательны; child CPU<1с требует отдельной новой calibration серии.

Следующий NGR-0110 — finite actual Session→VM→Sessionquery→GAME bootstrap с normal public API и minted Task/Frame/call IDs. Нужны actual R211 namespace catalogs и реальные stance Current/NativeBuffers/SessionHostTime bodies, только явно controlled resource/certificate/entity leaves. Первый результат — успешные allowed1/allowed0/setter и lifecycle/refusal semantics; новые performance claims/production patches отдельно. Конкретные API, source locations, scaffold symbol collisions и условия BLOCKED описаны в [следующем шаге аудита](stance-query-boundaries.md#ngr-0110-следующая-реальная-authority-граница).
