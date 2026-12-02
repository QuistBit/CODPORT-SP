# Состояние автономной работы GAME

| Поле | Состояние на 2 декабря 2026 года |
|---|---|
| Рабочая копия | `C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime` |
| Рабочая ветка | `optimization/native-game-runtime` |
| Исходная ветка | `architecture/native-actor-runtime` |
| Base SHA | `be32540c857f6b099eade25f843065263eb19c6b` |
| Последний принятый коммит до итерации | `0d9776522aef0bc9b3c65344792e0e3ed02aef1c` |
| Итерация | `0009` |
| Этап | P0, bounded real-resource ENGINE/GAME invocation завершён |
| Текущая подзадача | NGR-0004 DONE для GRAPH, E0011 PASS_BOUNDED_GRAPH, NGR-0005 pose BLOCKED |
| Проверки текущего опыта | Реальный ENGINE/GAME graph publication PASS, continuation refused, семь protocol cases PASS и реальный watchdog PASS |
| Производственное состояние | Принятая версия `0d97765`, существующая сборка src-tree `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4` |
| Автоматизация | `codport-sp-game`, активна каждые 30 минут в этом чате |

Актуальная вершина определяется Git. Поле последнего принятого коммита относится к состоянию до текущей итерации. Запуск продолжает работу под процессным mutex по [регламенту](AUTOMATION.md).

**Текущая работа**

E0011 принят только для bounded GRAPH на реальных ENGINE/GAME и оригинальных Steam ресурсах. Окончательный запуск `graph-accepted` завершился с exit 0 и `GRAPH_PUBLISHED_CONTINUATION_REFUSED`. Опубликованы receipt 1, nodes 199, links 2234, BeginRefs 20, до continue target_status 2. Продолжение отказало в `maps/_load` на строке 51 с `state field/script receiver requires an entity or level`, конкретный operand не установлен. Session не started, после continue graph check отсутствует, frame-smoothing receipt `opened=0`. Полный активный тик не подтверждён, settling GAME_RUN_FRAME при startup этим счётчиком не исключаются. [Результат](evidence/iteration-0009/graph-probe.json) · [Фактические логи](evidence/iteration-0009/engine-logs.json)

E0007 сохраняет решение REJECTED и восстановленный production. Повтор подхода требует новых значимых доказательств. История и выборки доступны в [решении](evidence/iteration-0005/decision.json) и [журнале опытов](EXPERIMENTS.md).

Следующий точный шаг — P6/NGR-0604, интегрировать уже принятые original-resource witness/group suites в `tools/tests/run_native_game_runtime.py` через явный `--main`. Использовать существующие runners, изолированные outputs, exact binary/resource hashes и logs. Приёмка требует полного central report и явного отказа при missing assets. Коммерческие resource bytes не публиковать. Это автоматизация проверок итерации 0008, без повторного исследования. После продолжить P1/NGR-0104 outer native owner/provider chain. E0007 не повторять. Pose probe NGR-0005 BLOCKED, отсутствует требуемый `scripts/gsc_tests/r236_turret_pose_probe.gsc`. [План интеграции](evidence/iteration-0009/next-regression-integration.md) · [Границы запуска](evidence/iteration-0009/headless-probe-boundaries.md) · [Передача](HANDOFF.md)

Сохранены два exploratory graph-процесса и два процесса окончательного runner, accepted graph и watchdog. Семь protocol checks прошли. Реальный watchdog 1 с завершил и reap собственный child, итоговый exit 1, WolfSP после проверки отсутствует. Final graph CPU 76,46875 с и wall 78,2119586 с охватывают startup, ресурсы, constructors, отказ continue и shutdown. Это не время тика и не performance-сравнение. Production diff пустой, полная сборка переиспользована. [Protocol](evidence/iteration-0009/protocol-checks.json) · [Provenance](evidence/iteration-0009/input-manifest.json)

Предыдущая итерация 0008 приняла E0010 с 1595 cases, quiet/ASan, 13 suites, geometry-stratified baseline и original-resource validation. Эти результаты и ограничения сохраняются отдельно. [Компонент](evidence/iteration-0008/resource-components.json) · [Baseline](evidence/iteration-0008/baseline.json) · [Original resources](evidence/iteration-0008/original-resources.json)

Предыдущая итерация 0007 приняла E0009 с 195 cases, quiet/ASan, 12 suites и 32 baseline-процессами. Её адресные range checks и counters имеют ограниченный scope. [Компонент](evidence/iteration-0007/storage-components.json) · [Baseline](evidence/iteration-0007/baseline.json) · [Карта](evidence/iteration-0007/controller-storage-boundaries.md)

Предыдущая итерация 0006 приняла конечный FACE Current/Fence baseline E0008 с 168 cases, quiet/ASan, 11 suites и 32 baseline-процессами. Его scope и результаты сохраняются отдельно. [Компонент](evidence/iteration-0006/face-components.json) · [Baseline](evidence/iteration-0006/baseline.json) · [Карта границ](evidence/iteration-0006/face-owner-boundaries.md)

Предыдущая итерация 0005 сохранила расширенные 384 cases, quiet/ASan, gated paired tool и отклонённый E0007. Её функциональные процессы, 96 performance-процессов и 48384000 queries документированы отдельно. [Проверки предыдущего этапа](evidence/iteration-0005/components-candidate.json) · [Quiet/ASan](evidence/iteration-0005/standalone-checks.json) · [Парные данные](evidence/iteration-0005/paired.json)

**Принятые результаты и сборка**

Итерация 0002 приняла float query replay и regression/measurement-инфраструктуру, E0003 отклонён. Итерация 0003 приняла GETEYE matrix translation E0005 по компонентным критериям и полной сборке. Подробная история, исходные выборки и ограничения находятся в [журнале опытов](EXPERIMENTS.md), [BENCHMARKS.md](BENCHMARKS.md) и evidence [0002](evidence/iteration-0002/input-manifest.json) и [0003](evidence/iteration-0003/input-manifest.json).

Полная MSVC x86 сборка `WolfSP.exe`, `qagamex86.dll`, `cgamex86.dll`, `uix86.dll` итерации 0003 имеет статус PASS. Её src-tree — `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4`. Локальный архив `CODPORT-SP-native-game-runtime-32f213b-windows-x86.zip` создан в outputs этого чата, SHA-256 `ec8d2b0801f0e1aaca1444e6b317c0d1d576d45b8fd21337986bb66220d96cec`. Актуальность новой полной сборки определяется производственным diff текущей итерации. [Манифест четырёх модулей](evidence/iteration-0003/build-manifest.json) · [Передача сборки](HANDOFF.md)

**Границы и блокеры**

E0004 проверял реальные GETEYE adapters при явно отмеченных matrix/resource/clock/VM fixtures. E0006 расширяет baseline на конкретный GAME bone provider/cache. Реальный полный provider/resource chain, обычный GAME startup и полный активный SV тик требуют отдельных подтверждений. [Текущие границы](HANDOFF.md)

Оригинальные ресурсы доступны в `C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main`, найдено 16 PK3. Asset dependency разрешена. Original-resource Training witness и три group providers прошли побитовое сравнение model/world данных, дополнительный original-group MSVC x86 ASan PASS. Извлечённые коммерческие файлы остаются только в ignored build, evidence содержит результаты, хеши и имена. [Original resources](evidence/iteration-0008/original-resources.json)

Полный campaign headless остаётся BLOCKED по server startup/player lifecycle. Обычный campaign owner отклоняет dedicated, продолжение startup ожидает локального игрока. Bounded GRAPH публикация подтверждена отдельно от отказавшего продолжения и полного campaign. Pose probe BLOCKED по отсутствующему r236 script. Доступность оригинальных ресурсов учитывается отдельно от этих blockers.

Итерация 0008 опубликована в `0d9776522aef0bc9b3c65344792e0e3ed02aef1c`. Итерация 0009 завершена ограниченной приёмкой E0011, SHA публикации определяется вершиной Git собственной ветки. Принятая сборка и provenance предыдущего этапа сохранены. Текущий manifest содержит SHA-256 16 PK3 и четырёх выбранных entries без коммерческих ресурсных байтов. [Manifest](evidence/iteration-0009/input-manifest.json)

Публикуемый SHA определяется по Git после отправки собственной ветки. Для публикации доступен GitHub connector с `force:false` и `expected_sha`, проверкой идентичности дерева, fetch и soft sync.
