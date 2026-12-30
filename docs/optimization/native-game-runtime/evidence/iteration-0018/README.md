# E0020 — настоящий stance caller Session→VM→Session→GAME

Итерация0018/NGR-0110, parent `b099c84311f5728d8351265ac52611dfe5fc63c5`. [Решение](decision.json) — `ACCEPTED_CALLER_COMPONENT`. Normal public API создаёт Session/program/runtime и исполняет скрипт с настоящими Task/Frame/call identities. Actual VM/Session stance Current, NativeBuffers и SessionHostTime больше не заменяются fixtures. Production src-tree `962e362c161c4392f6a2e8e661cfd87c64a3b680` не изменён. [Критерии](acceptance.md), [аудит и следующий шаг](stance-session-boundaries.md), [итог](validation-summary.json).

Исполняются4actual translation units: новый test C, gsc_fixture.c, gsc_session.c, gsc_native_imports.c. Game C использует exact registry/entity helpers/full layouts и whole g_cod1_r243_stance.inc. Normal mode40→R211namespace→R243stance→prepareProgram/runtime→optional stack-after-PREPARED→start/advance проходит без opaque Task/Session writes. Actual program identity связывается с public prepared-program identity, query logical time0/50 с normal host origin. Task serial0 и повторение object-local SessionID допустимы: authority доказывают live frame membership/normal API/scopes, не эвристика nonzero/global uniqueness.

22cases прошли canonical×4, quiet-semantic×1 иMSVC x86 ASan×1, stderr пустой. В каждом VM11cases:4positive и7refusal. Positives: allowed1, allowed0, setter→read, wait0.05/resume. Refusals: resource retirement внутри GAME; resource retirement после завершённого GAME setter; busy Session reentry; между wait/resume — slot reuse, resource retirement, backward host time и actor retirement. Отказы разделяются по stage start/advance и по Game accepted/reply/mask. Postcommit setter действительно оставляет mask5 при outer rejection и отсутствии outward script marker; это не partial GAME commit и не обещание внешнего rollback. [Компоненты/точные команды](components.json), [raw logs](component-logs.json).

Controlled leaves: source reader/release, entity lookup/liveness и setorigin result carrier, map/resource certificate и внешние изменения fixture world. Три unselected postcohort services имеют hard-failure definitions: любой вызов останавливает тест, их поведение не реконструировано этим стендом. Actual stance implementation/authority bodies не заменены. Legacy entity public mocks из старых float/stance C не входят в compiler includes. Смена/удаление entity между wait — controlled world mutation, не полный ENGINE lifecycle. Полный Game init, campaign/player startup, Pathfinder, оригинальные campaign GSC и полный серверный тик не исполняются.

R211 парсит3original ATR из pinned Steam PK3: generic_human82787байт, gear/wire по26. Сырые inputs освобождаются после namespace selection, принадлежащие Session catalogs сохраняются до destroy; ASan проверяет эту композицию. [Private extraction](assets-check.json), [consumer-failure cleanup/output guards](assets-protocol.json). Исходные коммерческие bytes не сохраняются в Git/build artifacts, только имена/hashes/cleanup receipts.

Fresh336GAME regressions canonical/quiet/ASan и central15suites/16runs PASS. [Resource dependency verifier](existing-resource-dependencies.json) PASS. Strict collector проверил21binaryrecord,24compilerdependency manifests,25generator manifests,50rawlogrecords и удаление8private resource directories. Whole GAME reverse-body proof, registry layout/core extraction, actual4TU source sets и actual stance-vm.inc/stance-session.inc compiler includes связаны с командами/compiler hashes/embedded buildID. [Input manifest](input-manifest.json), [GAME regressions](stance-regression.json).

[16protocol negatives](protocol.json) отвергают malformed bool/float/identity/config/case/time/rollback receipts, missing PASS/production-bind marker, actual exit0 другого GAME component и unexpected native CLI. Nonempty stderr после успешного actual22case child намеренно injected и отвергнут финальным acceptance gate; это не production failure. Ещё2asset protocol checks проверяют cleanup при явно injected consumer exception и отказ writing metadata в original installation. Частичные dev link/capability/oracle refusals сохранены локально; принята только final22case композиция. Пустой typed controls.setorigin правильно отклонял retained marker capability; Task0 исправлялся только в тестовом oracle.

CPU/wall/peak-memory каждого functional process сохранены как диагностика проверки. Quiet configuration E0020 сохраняет semantic observations и **не является CPU baseline**. Ускорение, полное прохождение, full tick и original CPU equivalence не заявляются. [Прежняя4module сборка E0018](production-build-reference.json) сверена по тому же production tree/4binary/3config hashes; нового module build/archive не создавалось.

## Воспроизведение

Из корня репозитория в MSVC x86 developer environment, Python3; directories новые либо пустые:

```powershell
$main = 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main'
python tools/tests/run_actor_stance_session_test.py --main "$main" --build-dir build/stance-session-repeat/canonical
python tools/tests/run_actor_stance_session_test.py --main "$main" --timing --build-dir build/stance-session-repeat/quiet-semantic
python tools/tests/run_actor_stance_session_test.py --main "$main" --asan --build-dir build/stance-session-repeat/asan
python tools/tests/run_actor_stance_query_test.py --build-dir build/stance-session-repeat/game-regression
python tools/tests/run_native_game_runtime.py --main "$main" --build-dir build/stance-session-repeat/central --rounds 1 --output build/stance-session-repeat/central.json
python tools/tests/verify_native_game_resource_manifest.py build/stance-session-repeat/central.json
```

Single canonical CLI — сокращённая повторная проверка; принятые4fresh executions и GAME regression3configs сохранены в reports. `--build-only --build-dir` не требует ресурсов. Native EXE с лишними args возвращает2 до resource reads. `--timing` здесь лишь имя semantic configuration, наблюдения сохраняются. Original resources читаются из Main приватно, installation/GSC не изменяются.

Следующий NGR-0111 — actual caller baseline legacy/stack×read/setter×1/32actors. Использовать небольшие64call batches и wait0.05, normal50мс advance и прежние budgets, cached script references и один final oracle. Нужен **новый** observation-free CPU configuration с counted companion/source equivalence; E0020 semantic quiet нельзя использовать для CPU series. Сначала functional/count/provenance, затем pilot/repeated CPU/wall/memory. Никакого заранее выбранного production patch или удаления guards по byte counts. [Конкретный план и source budget limits](stance-session-boundaries.md).
