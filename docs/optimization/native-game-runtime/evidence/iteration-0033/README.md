# E0035 — INCOMPLETE actual ENGINE observer checkpoint

Parent `6cf792c2a629955c5f2fb43f70b947c186f3d9b2`, production src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a` unchanged. Decision `INCOMPLETE_ACTUAL_ENGINE_PUBLIC_OBSERVER_PROOF`, experiment_completed=false/full_acceptance=false. Collection status=passed означает только проверенные provenance/checkpoint gates. Original pre-native acceptance сохранён и полностью не выполнен. B2A DONE, общий B2/B2B TESTING, NGR-0117/B IN_PROGRESS. [Acceptance](acceptance.md) · [Validation](validation-summary.json) · [Manifest](input-manifest.json) · [Collection-only attempts](collection-attempts.json)

## Проверенный результат и ограничения

В завершённом plain Training run actual ENGINE подтверждены epoch 1, entity_count 233, captured/validated 105/105 и 10 reservations, все current/read. У всех наблюдённых actors alive=1, nativeDataInitialized=1, initialized=0; DObj present/busy/models/topology=0 и GenericPresent=0. Это реальные public allocation/lease authorities, не warmed provider, GetEye или VM/tick permission. Plain legacy-reference Training дал настоящий graph receipt 1/199/2234/20. Это actual ENGINE services, без fixture initialization или fake Ready. Observer extent ограничен public lease/pool snapshots; whole GAME memory не сравнивается.

Два самостоятельных plain/ASan ABI units выполнили 130 source-pinned forwarding calls. Test-only vmMain export alias оставляет original vmMain/dllEntry linked; normal command плюс семь int arguments/return пересылаются без подмены. Private-command recognition добавляет read-only Argv trap; прежний syscall trace не заявляется. ABI units не являются actual ENGINE ASan bootstrap. [Source boundary](source-boundary.md) · [Harness audit](harness-source-audit.md)

Обе actual ASan ENGINE попытки остановлены watchdog 180/600 s после одного partial valid state без graph publication. Пустой diagnostic stderr не является завершённым sanitizer pass. Bounded source loops не доказывают runtime progress или стоимость; Sampler сообщил OpenProcess error87 до получения context; actual stack samples=0, hardened follow-up helper не запускался. Plain/ASan completed-observable equivalence имеет status not_comparable/equal=null, а не PASS или semantic difference. Original acceptance gates сохранены, full_acceptance=false, experiment_completed=false. GAME+observer instrumented, ENGINE EXE uninstrumented. Оба failed attempts и их partial receipts/source/runtime pins сохранены отдельно от completed plain run. [Watchdog protocol](asan-watchdog-attempt.md) · [Diagnosis boundary](graph-diagnostic-boundary.md) · [Guard census](graph-guard-census.md) · [Comparison](scoped-engine-equivalence.json)

## General-profile failures

Training general profile остановился на randomfloat line 350; точный original module/operand ещё не установлен. Burnville отказал раньше на canonical actor-module declaration. Оба до SS_GAME, поэтому exit 0 и completion marker не доказывают observer success. Отдельный existing E0029 legacy-reference Training profile выбран явно, не является general-route fix и не переносится скрыто на Burnville. [General settings](settings.json) · [Reference settings](reference-settings.json) · [Reference attempt](reference-attempt.md)

Metadata-only read локализовал original actor_ally_airborne_BAR_82nd и mixed-case module из pak5.pk3. Burnville имеет 12 raw/12 ASCII-lower unique suffixes без collisions, ниже module capacity 32; это отдельно от 122 actor declarations/одновременных allocations. Runtime error сам classname не печатает. Asset payloads/GSC не изменены и не публикуются. [Blockers](bootstrap-blockers.md)

## Provenance и process bookkeeping

Проверены 120 reused GAME objects/IR, 6 новых objects/dependency records и 4 links: два observer DLL и два forwarding EXE. GAME заново не компилировался. Collector связал 978 current source/header bridge records, 65 unique fresh compiler inputs, 71 source bodies/23 files и 23 lossless process records. Protocol: 822 ENGINE-receipt negatives, 254 forwarding-receipt negatives, 16 input tamper/restored и 2 actual native CLI refusals. ASan protocol — wire-only с явно указанным plain ENGINE reference, не ASan bootstrap. Reused 60 GAME IR/config не означают новую GAME компиляцию или исполнение всех bodies. Новые objects — два observer и четыре forwarding proxy/main; четыре links — два test DLL и два unit EXE. Private runtime содержит pinned E0029 WolfSP, intended observer DLL и compiler-matched ASan runtime только для ASan. Dedicated domain не требует OpenAL/client modules. Implicit CRT/system DLL bytes не individually pinned. Исторический E0029 manifest сохранён в обеих точных версиях: physical CRLF и published Git LF, с exact CRLF-to-LF/JSON equality bridge; сам historical file не менялся. E0033–E0035 остаются raw-byte strict. [Legacy text bridge](legacy-E0029-manifest-bridge.json) · [Launcher design](launcher-design.md)

| Процесс | CPU, с | Wall, с | Peak WS, B | Peak pagefile, B | Outcome |
|---|---:|---:|---:|---:|---|
| Plain ENGINE + plain GAME/observer | 40.562500 | 42.384162 | 377196544 | 536027136 | Verified plain checkpoint |
| ASan GAME/observer, watchdog 180 s | 176.062500 | 180.171564 | 649551872 | 1071034368 | FAILED / incomplete |
| ASan GAME/observer, watchdog 600 s | 584.281250 | 600.133174 | 650711040 | 1072082944 | FAILED / incomplete |

Сохранены 6 superseded/failed attempts. Эти metrics не сравнивают одинаково завершённую работу и не являются performance A/B, ASan overhead, handler CPU или speed/full-tick/campaign result. Нового four-module build/archive нет, accepted E0029 reference действует.

## Воспроизведение проверяемых частей

Требуются retained E0033 plain/ASan 60-object proofs или их отдельное воспроизведение, текущий frozen source 5aee и MSVC x86. Каждый output новый. Original resources остаются в Steam installation.

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
python -B tools/tests/run_actor_engine_observer_test.py --build-dir build/observer-repeat/plain
python -B tools/tests/run_actor_engine_observer_test.py --build-dir build/observer-repeat/asan --asan
python -B tools/tests/run_actor_engine_observer_forwarding_test.py --observer-build build/observer-repeat/plain --build-dir build/observer-repeat/forward/plain
python -B tools/tests/run_actor_engine_observer_forwarding_test.py --observer-build build/observer-repeat/asan --build-dir build/observer-repeat/forward/asan
python -B tools/tests/run_actor_engine_observer_probe.py --observer-build build/observer-repeat/plain --game 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty' --settings docs/optimization/native-game-runtime/evidence/iteration-0033/reference-settings.json --profile legacy-reference --maps training --output build/observer-repeat/plain-engine --timeout 180
```

Не запускать третий долгий ASan retry по этому примеру. Две записанные попытки --timeout 180/600 завершились watchdog failure; следующий запуск требует заранее готового live-PID WOW64 sampler и source-cause plan. ASan protocol в этом checkpoint проверяет только ABI-unit/parser/tamper/CLI, явно ссылаясь на plain ENGINE reference; он не принимает ASan graph path.

Lossless descriptors декодируются base64 → zlib с bytes/SHA check. Ordered chunks собираются по ordinal/offset и полному hash. Build-report projection удаляет только duplicated inputs.reused_game_groups/objects, восстанавливаемые из immutable E0033 parent identity с inputs_key_order и точной json.dumps(indent=2, ensure_ascii=True)+LF serialization. Commercial asset payloads не retained.

## Продолжение

NGR-0117B2B TESTING: подготовить собственный live PID/ready WOW64 sampler и воспроизводимый actual stack/progress capture, связанный с module/symbol/source identity. Установить причинность ASan graph delay до любого третьего длинного запуска или optimization. NGR-0117B3 TODO — all-campaign actor classname/module-case census, actual FS и compiled module identity proof, затем bounded general stock-name correction с прежними guards/interfaces и без asset/GSC edits. NGR-0117B4 TODO — source-localize Training randomfloat module/expression/capability, без blind flag retries. Общий NGR-0117/B остаётся IN_PROGRESS; независимые source tasks не объявляются все внешне BLOCKED. Automation ACTIVE каждые 30 минут. [STATE](../../STATE.md)
