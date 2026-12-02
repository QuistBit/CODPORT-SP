# Состояние автономной работы GAME

| Поле | Состояние на 3 декабря 2026 года |
|---|---|
| Рабочая копия | `C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime` |
| Рабочая ветка | `optimization/native-game-runtime` |
| Исходная ветка | `architecture/native-actor-runtime` |
| Base SHA | `be32540c857f6b099eade25f843065263eb19c6b` |
| Последний принятый коммит до итерации | `0398466138b0784ed67fa76796e18c5729fd821a` |
| Итерация | `0011` |
| Этап | P1/P3/P6, конечный FACE resource-entry baseline принят |
| Текущая подзадача | NGR-0104 IN_PROGRESS, E0013 ACCEPTED_BASELINE, E0014 TODO |
| Проверки текущего опыта | 468 cases в четырёх canonical раундах, quiet и x86 ASan PASS, central 15 suites/16 runs PASS, 32 baseline-процесса PASS |
| Производственное состояние | Принятая версия `0398466`, существующая сборка src-tree `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4` |
| Автоматизация | `codport-sp-game`, активна каждые 30 минут в этом чате |

Актуальная вершина определяется Git. Поле последнего принятого коммита относится к состоянию до текущей итерации. Запуск продолжает работу под процессным mutex по [регламенту](AUTOMATION.md).

**Текущая работа**

E0013 принят как конечный baseline actual `ActorFaceTagRead/Resource` под actual Current/Fence с original Foley composition, четыре models, восемь model/parts, 104 bones и TAG_EYE 77. Исполнены C1AD14_Create/cache/staging/free и управляемые FS callbacks с mutation/unwind/retry cases. 468 cases прошли в четырёх canonical процессах, одном quiet и одном x86 ASan с пустым stderr. Canonical/ASan accounting подтверждает 4989 allocations и frees, final live 0. Прежние 15 central suites дали ещё 16 functional runs. [Итог](evidence/iteration-0011/validation-summary.json) · [Компонент](evidence/iteration-0011/resource-components.json)

32 quiet baseline-процесса, восемь повторов warm/cold при 1/32 owners, выполнили 3206400 queries. Медианы CPU мкс/operation — warm 9,1015625/7,734375 и cold 3847,65625/3945,3125. Область включает fixture call-template copy, stdio FS, actual resource/reset/fences. Все owners используют одну composition/cache, вывод о linear scaling и полном Matrix/tick не делается. Четыре calibration и четыре counted процесса учтены отдельно. [Методика](BENCHMARKS.md) · [Baseline](evidence/iteration-0011/baseline.json)

E0007 сохраняет решение REJECTED и восстановленный production. Повтор подхода требует новых значимых доказательств. История и выборки доступны в [решении](evidence/iteration-0005/decision.json) и [журнале опытов](EXPERIMENTS.md).

Следующий точный шаг — E0014 в NGR-0104, проверить отдельный production-кандидат удаления только duplicate private `C1FActorTagCall.composition` и присваивания. Читать собственный immutable `actorBefore.modelComposition`, сохранить owned cache-slot key, полный key compare и все fences. Размер поля 2052 байта, actual sizeof/alignment и allocation bytes измерить компилятором. До решения нужны control/candidate 468 cases, owner/central regressions, quiet/ASan, полная сборка и сравнимые A/B B/A warm/cold при 1/32 owners. Кандидат в итерации 0011 не вносился, ускорение не доказано. [Доказательство и план](evidence/iteration-0011/next-candidate.md)

Actual wrong x86 EXE с exit0 отказал из-за отсутствующего benchmark receipt, partial failed report сохранён. Все девять private directories удалены. Provenance содержит 18 binary records, 12 dependency manifests, 25 generator manifests и 83 raw log pairs. Strict Source/Includes/hash checks и прежний resource verifier для двух builds PASS. [Protocol](evidence/iteration-0011/protocol-checks.json) · [Manifest](evidence/iteration-0011/input-manifest.json) · [Граница](evidence/iteration-0011/face-resource-boundaries.md)

E0012/NGR-0604 принят. Central resource integration дала 80 positive native runs и восемь negative checks, шесть private directories удалены. Strict compiler provenance gate прошёл отдельно от functional acceptance. Эти доказательства, default 13/resource 15 suites и accepted resource identities сохраняются. [Итог](evidence/iteration-0010/validation-summary.json) · [Protocol](evidence/iteration-0010/protocol-checks.json) · [Dependency gate](evidence/iteration-0010/resource-dependency-checks.json)

Итерация 0009 приняла E0011 только для bounded GRAPH, receipt 1, nodes 199, links 2234, BeginRefs 20 и pre-continue target_status 2. Продолжение отказало в maps/_load на строке 51, конкретный operand не установлен. Session не started, post-check отсутствует, frame-smoothing receipt `opened=0` не исключает startup settling GAME_RUN_FRAME. Семь protocol cases и реальный watchdog PASS. Полный активный тик не подтверждён. [Результат](evidence/iteration-0009/graph-probe.json) · [Protocol](evidence/iteration-0009/protocol-checks.json) · [Provenance](evidence/iteration-0009/input-manifest.json)

Предыдущая итерация 0008 приняла E0010 с 1595 cases, quiet/ASan, 13 suites, geometry-stratified baseline и original-resource validation. Эти результаты и ограничения сохраняются отдельно. [Компонент](evidence/iteration-0008/resource-components.json) · [Baseline](evidence/iteration-0008/baseline.json) · [Original resources](evidence/iteration-0008/original-resources.json)

**Принятые результаты и сборка**

Итерация 0002 приняла float query replay и regression/measurement-инфраструктуру, E0003 отклонён. Итерация 0003 приняла GETEYE matrix translation E0005 по компонентным критериям и полной сборке. Подробная история, исходные выборки и ограничения находятся в [журнале опытов](EXPERIMENTS.md), [BENCHMARKS.md](BENCHMARKS.md) и evidence [0002](evidence/iteration-0002/input-manifest.json) и [0003](evidence/iteration-0003/input-manifest.json).

Полная MSVC x86 сборка `WolfSP.exe`, `qagamex86.dll`, `cgamex86.dll`, `uix86.dll` итерации 0003 имеет статус PASS. Её src-tree — `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4`. Локальный архив `CODPORT-SP-native-game-runtime-32f213b-windows-x86.zip` создан в outputs этого чата, SHA-256 `ec8d2b0801f0e1aaca1444e6b317c0d1d576d45b8fd21337986bb66220d96cec`. Актуальность новой полной сборки определяется производственным diff текущей итерации. [Манифест четырёх модулей](evidence/iteration-0003/build-manifest.json) · [Передача сборки](HANDOFF.md)

**Границы и блокеры**

E0004 проверял реальные GETEYE adapters при явно отмеченных matrix/resource/clock/VM fixtures. E0006 расширяет baseline на конкретный GAME bone provider/cache. Реальный полный provider/resource chain, обычный GAME startup и полный активный SV тик требуют отдельных подтверждений. [Текущие границы](HANDOFF.md)

Оригинальные ресурсы доступны в `C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main`, найдено 16 PK3. Asset dependency разрешена. Original-resource Training witness и три group providers прошли побитовое сравнение model/world данных, дополнительный original-group MSVC x86 ASan PASS. Извлечённые коммерческие файлы остаются только в ignored build, evidence содержит результаты, хеши и имена. [Original resources](evidence/iteration-0008/original-resources.json)

Полный campaign headless остаётся BLOCKED по server startup/player lifecycle. Обычный campaign owner отклоняет dedicated, продолжение startup ожидает локального игрока. Bounded GRAPH публикация подтверждена отдельно от отказавшего продолжения и полного campaign. Pose probe BLOCKED по отсутствующему r236 script. Доступность оригинальных ресурсов учитывается отдельно от этих blockers.

Итерация 0010 опубликована в `0398466138b0784ed67fa76796e18c5729fd821a`. Итерация 0011 завершила E0013 конечной baseline-приёмкой. Измерения относятся к 2 декабря UTC, текущее состояние — 3 декабря по местному времени. Production diff пустой, полная сборка src-tree 71dd23 переиспользована. Новое ускорение и полный GAME acceptance отсутствуют. SHA публикации определяется вершиной Git собственной ветки.

Публикуемый SHA определяется по Git после отправки собственной ветки. Для публикации доступен GitHub connector с `force:false` и `expected_sha`, проверкой идентичности дерева, fetch и soft sync.
