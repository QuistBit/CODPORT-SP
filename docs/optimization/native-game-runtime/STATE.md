# Состояние автономной работы GAME

| Поле | Состояние на 2 декабря 2026 года |
|---|---|
| Рабочая копия | `C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime` |
| Рабочая ветка | `optimization/native-game-runtime` |
| Исходная ветка | `architecture/native-actor-runtime` |
| Base SHA | `be32540c857f6b099eade25f843065263eb19c6b` |
| Последний принятый коммит до итерации | `ad2b52c11b9af227a3e5efd0517ae11d27f92065` |
| Итерация | `0010` |
| Этап | P6, original-resource integration завершена |
| Текущая подзадача | NGR-0604 DONE, E0012 ACCEPTED_INTEGRATION |
| Проверки текущего опыта | 80 positive native runs, восемь negative checks, strict dependency provenance и cleanup шести private directories PASS |
| Производственное состояние | Принятая версия `ad2b52c`, существующая сборка src-tree `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4` |
| Автоматизация | `codport-sp-game`, активна каждые 30 минут в этом чате |

Актуальная вершина определяется Git. Поле последнего принятого коммита относится к состоянию до текущей итерации. Запуск продолжает работу под процессным mutex по [регламенту](AUTOMATION.md).

**Текущая работа**

E0012 принят как интеграция existing original-resource witness/group suites в central driver через явный `--main`. Report schema 2 сохраняет 13 default suites без assets и выбирает 15 при Main. Фактические witness/provider markers, resource identity и прежние bitwise/phase checks прошли. Выполнены 64 native runs на 15 suites в четырёх раундах, 14 на прежних 13 suites без assets и два resource runs под Python `-O`. Итого 80 positive native runs, два preparation `--names` отдельно. [Итог](evidence/iteration-0010/validation-summary.json) · [Central report](evidence/iteration-0010/components.json)

Восемь negative checks PASS, включая actual native exit0 synthetic-only без witness marker, corrupt resource SHA refusal под `-O` и отсутствующий compiler dependency manifest. Все шесть private input directories удалены, failed reports/logs сохранены. Retained provenance содержит 32 compiled binary records, 20 emitted dependency manifests, из них шесть resource, 26 generator manifests и 126 raw log pairs. Обязательный read-only `verify_native_game_resource_manifest.py` проверяет compiler provenance отдельно от functional acceptance. [Protocol и cleanup](evidence/iteration-0010/protocol-checks.json) · [Dependency gate](evidence/iteration-0010/resource-dependency-checks.json) · [Manifest](evidence/iteration-0010/input-manifest.json)

E0007 сохраняет решение REJECTED и восстановленный production. Повтор подхода требует новых значимых доказательств. История и выборки доступны в [решении](evidence/iteration-0005/decision.json) и [журнале опытов](EXPERIMENTS.md).

Следующий точный шаг — P1/NGR-0104, actual `ActorFaceTagRead/Resource` под принятыми Current/Fence с original Foley composition, четыре models, восемь model/parts, 104 bones и TAG_EYE 77. Проверить cold/cache-hit и owner/generation/input/resource/map-reset mutations после FS open/read/close, отказ без stale publication/leak и корректный retry после unwind. Production C1AD14_Create/cache сохраняется, неисполненные clock/Session readiness явно задать fixtures. Затем separate counted/quiet baseline, без production-кандидата до lifetime/reentry proof. [Точный план](evidence/iteration-0010/next-face-resource-replay.md)

Итерация 0009 приняла E0011 только для bounded GRAPH, receipt 1, nodes 199, links 2234, BeginRefs 20 и pre-continue target_status 2. Продолжение отказало в maps/_load на строке 51, конкретный operand не установлен. Session не started, post-check отсутствует, frame-smoothing receipt `opened=0` не исключает startup settling GAME_RUN_FRAME. Семь protocol cases и реальный watchdog PASS. Полный активный тик не подтверждён. [Результат](evidence/iteration-0009/graph-probe.json) · [Protocol](evidence/iteration-0009/protocol-checks.json) · [Provenance](evidence/iteration-0009/input-manifest.json)

Предыдущая итерация 0008 приняла E0010 с 1595 cases, quiet/ASan, 13 suites, geometry-stratified baseline и original-resource validation. Эти результаты и ограничения сохраняются отдельно. [Компонент](evidence/iteration-0008/resource-components.json) · [Baseline](evidence/iteration-0008/baseline.json) · [Original resources](evidence/iteration-0008/original-resources.json)

**Принятые результаты и сборка**

Итерация 0002 приняла float query replay и regression/measurement-инфраструктуру, E0003 отклонён. Итерация 0003 приняла GETEYE matrix translation E0005 по компонентным критериям и полной сборке. Подробная история, исходные выборки и ограничения находятся в [журнале опытов](EXPERIMENTS.md), [BENCHMARKS.md](BENCHMARKS.md) и evidence [0002](evidence/iteration-0002/input-manifest.json) и [0003](evidence/iteration-0003/input-manifest.json).

Полная MSVC x86 сборка `WolfSP.exe`, `qagamex86.dll`, `cgamex86.dll`, `uix86.dll` итерации 0003 имеет статус PASS. Её src-tree — `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4`. Локальный архив `CODPORT-SP-native-game-runtime-32f213b-windows-x86.zip` создан в outputs этого чата, SHA-256 `ec8d2b0801f0e1aaca1444e6b317c0d1d576d45b8fd21337986bb66220d96cec`. Актуальность новой полной сборки определяется производственным diff текущей итерации. [Манифест четырёх модулей](evidence/iteration-0003/build-manifest.json) · [Передача сборки](HANDOFF.md)

**Границы и блокеры**

E0004 проверял реальные GETEYE adapters при явно отмеченных matrix/resource/clock/VM fixtures. E0006 расширяет baseline на конкретный GAME bone provider/cache. Реальный полный provider/resource chain, обычный GAME startup и полный активный SV тик требуют отдельных подтверждений. [Текущие границы](HANDOFF.md)

Оригинальные ресурсы доступны в `C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main`, найдено 16 PK3. Asset dependency разрешена. Original-resource Training witness и три group providers прошли побитовое сравнение model/world данных, дополнительный original-group MSVC x86 ASan PASS. Извлечённые коммерческие файлы остаются только в ignored build, evidence содержит результаты, хеши и имена. [Original resources](evidence/iteration-0008/original-resources.json)

Полный campaign headless остаётся BLOCKED по server startup/player lifecycle. Обычный campaign owner отклоняет dedicated, продолжение startup ожидает локального игрока. Bounded GRAPH публикация подтверждена отдельно от отказавшего продолжения и полного campaign. Pose probe BLOCKED по отсутствующему r236 script. Доступность оригинальных ресурсов учитывается отдельно от этих blockers.

Итерация 0009 опубликована в `ad2b52c11b9af227a3e5efd0517ae11d27f92065`. Итерация 0010 завершила E0012/NGR-0604. Production diff пустой, numeric C sources не менялись, полная GAME сборка src-tree 71dd23 переиспользована. Нового ASan не запускали, original ASan E0010 сохраняется отдельно. Direct-child CPU/wall/memory — функциональные diagnostics, новая performance-оценка и полный GAME acceptance отсутствуют. SHA публикации определяется вершиной Git собственной ветки.

Публикуемый SHA определяется по Git после отправки собственной ветки. Для публикации доступен GitHub connector с `force:false` и `expected_sha`, проверкой идентичности дерева, fetch и soft sync.
