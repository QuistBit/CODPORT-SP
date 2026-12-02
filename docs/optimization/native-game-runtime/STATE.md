# Состояние автономной работы GAME

| Поле | Состояние на 2 декабря 2026 года |
|---|---|
| Рабочая копия | `C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime` |
| Рабочая ветка | `optimization/native-game-runtime` |
| Исходная ветка | `architecture/native-actor-runtime` |
| Base SHA | `be32540c857f6b099eade25f843065263eb19c6b` |
| Последний принятый коммит до итерации | `e10b5ddadec62f9032147d2c0c6bf6a39eec1bc9` |
| Итерация | `0008` |
| Этап | P1/P3/P6, Turret/Generic/clip/bank ranges |
| Текущая подзадача | Итерация 0008 закрыта, E0010 PASS, следующий приоритет P0 real-resource GAME probes |
| Проверки текущего опыта | 1595 cases/quiet/ASan PASS, 13 suites/56 центральных процессов, stratified baseline и original-resource tests PASS |
| Производственное состояние | Принятая версия `e10b5dd`, src-tree `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4` |
| Автоматизация | `codport-sp-game`, активна каждые 30 минут в этом чате |

Актуальная вершина определяется Git. Поле последнего принятого коммита относится к состоянию до текущей итерации. Запуск продолжает работу под процессным mutex по [регламенту](AUTOMATION.md).

**Текущая работа**

E0010 завершил конечный actual Turret/Generic/XAnim/Names/Clip range baseline с реальными layouts, DecodePair/packing, выбранным reset и sealed Create test. Fixture использует 42 Generic и 44 Turret pairs синтетических one-bone clips, actor capacity 32, clone pool 2, вручную подготовленные sparse arrays capacity 3. Прочие Init/partial body leaves контролируются, полная private chain и GAME остаются отдельными границами. [Карта](evidence/iteration-0008/resource-storage-boundaries.md)

E0007 сохраняет решение REJECTED и восстановленный production. Повтор подхода требует новых значимых доказательств. История и выборки доступны в [решении](evidence/iteration-0005/decision.json) и [журнале опытов](EXPERIMENTS.md).

Следующий приоритет — P0/NGR-0004, существующие real-resource GAME probes на найденном Steam Main. Проверить gate/config существующих dedicated graph prepare/continue/check или pose probes, подготовить ограниченный production запуск с оригинальными ресурсами, сохранить фактический startup/log и результаты. Полный campaign startup/player lifecycle остаётся отдельной границей. Очередной synthetic range leaf автоматически не выбирается.

Четыре канонических раунда по 1595 cases, quiet и MSVC x86 ASan прошли. С существующей regression получены 13 suites и 56 центральных функциональных процессов. Финальные 80 baseline-процессов выполнили 40000000 queries с раздельными geometry strata. Во всех десяти финальных strata наблюдалось по восемь samples, g0-t0 для outside/empty и g1-t0 для holes. Ранее обнаруженный g1-t1 сохранён только как диагностика остановленного замера. [Компонент](evidence/iteration-0008/resource-components.json) · [Baseline](evidence/iteration-0008/baseline.json)

Предыдущая итерация 0007 приняла E0009 с 195 cases, quiet/ASan, 12 suites и 32 baseline-процессами. Её адресные range checks и counters имеют ограниченный scope. [Компонент](evidence/iteration-0007/storage-components.json) · [Baseline](evidence/iteration-0007/baseline.json) · [Карта](evidence/iteration-0007/controller-storage-boundaries.md)

Предыдущая итерация 0006 приняла конечный FACE Current/Fence baseline E0008 с 168 cases, quiet/ASan, 11 suites и 32 baseline-процессами. Его scope и результаты сохраняются отдельно. [Компонент](evidence/iteration-0006/face-components.json) · [Baseline](evidence/iteration-0006/baseline.json) · [Карта границ](evidence/iteration-0006/face-owner-boundaries.md)

Предыдущая итерация 0005 сохранила расширенные 384 cases, quiet/ASan, gated paired tool и отклонённый E0007. Её функциональные процессы, 96 performance-процессов и 48384000 queries документированы отдельно. [Проверки предыдущего этапа](evidence/iteration-0005/components-candidate.json) · [Quiet/ASan](evidence/iteration-0005/standalone-checks.json) · [Парные данные](evidence/iteration-0005/paired.json)

**Принятые результаты и сборка**

Итерация 0002 приняла float query replay и regression/measurement-инфраструктуру, E0003 отклонён. Итерация 0003 приняла GETEYE matrix translation E0005 по компонентным критериям и полной сборке. Подробная история, исходные выборки и ограничения находятся в [журнале опытов](EXPERIMENTS.md), [BENCHMARKS.md](BENCHMARKS.md) и evidence [0002](evidence/iteration-0002/input-manifest.json) и [0003](evidence/iteration-0003/input-manifest.json).

Полная MSVC x86 сборка `WolfSP.exe`, `qagamex86.dll`, `cgamex86.dll`, `uix86.dll` итерации 0003 имеет статус PASS. Её src-tree — `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4`. Локальный архив `CODPORT-SP-native-game-runtime-32f213b-windows-x86.zip` создан в outputs этого чата, SHA-256 `ec8d2b0801f0e1aaca1444e6b317c0d1d576d45b8fd21337986bb66220d96cec`. Актуальность новой полной сборки определяется производственным diff текущей итерации. [Манифест четырёх модулей](evidence/iteration-0003/build-manifest.json) · [Передача сборки](HANDOFF.md)

**Границы и блокеры**

E0004 проверял реальные GETEYE adapters при явно отмеченных matrix/resource/clock/VM fixtures. E0006 расширяет baseline на конкретный GAME bone provider/cache. Реальный полный provider/resource chain, обычный GAME startup и полный активный SV тик требуют отдельных подтверждений. [Текущие границы](HANDOFF.md)

Оригинальные ресурсы доступны в `C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main`, найдено 16 PK3. Asset dependency разрешена. Original-resource Training witness и три group providers прошли побитовое сравнение model/world данных, дополнительный original-group MSVC x86 ASan PASS. Извлечённые коммерческие файлы остаются только в ignored build, evidence содержит результаты, хеши и имена. [Original resources](evidence/iteration-0008/original-resources.json)

Полный campaign headless остаётся BLOCKED по server startup/player lifecycle. Обычный campaign owner отклоняет dedicated, продолжение startup ожидает локального игрока. Доступные graph/pose probes сохраняют собственные условия приёмки. Доступность оригинальных ресурсов учитывается отдельно от этого lifecycle blocker.

Итерация 0007 опубликована в `e10b5ddadec62f9032147d2c0c6bf6a39eec1bc9`. Итерация 0008 закрыта ограниченной baseline-приёмкой E0010 и новой original-resource validation. Production diff пустой, src-tree соответствует сборке и архиву итерации 0003. Manifest содержит 12 dependency records, 13 suite binary entries и три original-test binaries, сохранены 276 raw logs. [Manifest](evidence/iteration-0008/input-manifest.json) · [Журналы](evidence/iteration-0008/component-logs.json)

Публикуемый SHA определяется по Git после отправки собственной ветки. Для публикации доступен GitHub connector с `force:false` и `expected_sha`, проверкой идентичности дерева, fetch и soft sync.
