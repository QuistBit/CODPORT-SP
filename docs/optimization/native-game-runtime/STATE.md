# Состояние автономной работы GAME

| Поле | Состояние на 3 декабря 2026 года |
|---|---|
| Рабочая копия | `C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime` |
| Рабочая ветка | `optimization/native-game-runtime` |
| Исходная ветка | `architecture/native-actor-runtime` |
| Base SHA | `be32540c857f6b099eade25f843065263eb19c6b` |
| Последний принятый коммит до итерации | `a772b2a9b52cb12f7312ecbed4e232227e6d510a` |
| Итерация | `0012` |
| Этап | P1/P3/P6, duplicate private FACE composition устранена |
| Текущая подзадача | E0014 ARCHITECTURAL_ONLY, NGR-0104 IN_PROGRESS, следующий NGR-0105 TODO |
| Проверки текущего опыта | Semantic/full build, 64 paired процесса, footprint/no-regression, bounded graph smoke и strict provenance PASS, speed gate FAIL |
| Производственное состояние | Принят E0014, src-tree `5c53f3c6a396a7021f6cc498f72c7ba1f54f3ce1`, полная MSVC x86 сборка четырёх модулей PASS |
| Автоматизация | `codport-sp-game`, активна каждые 30 минут в этом чате |

Актуальная вершина определяется Git. Поле последнего принятого коммита относится к состоянию до текущей итерации. Запуск продолжает работу под процессным mutex по [регламенту](AUTOMATION.md).

**Текущая работа**

E0014 принят только как ARCHITECTURAL_ONLY. Удалены duplicate private `C1FActorTagCall.composition` и лишнее присваивание, чтения используют собственный immutable `actorBefore.modelComposition`. Owned cache-slot key, полный byte compare и все guards сохранены, два fixture updates следуют production layout. Call 19736→17688, reduction 2048 байт при поле 2052 из-за alignment. Cache entry 64344 и allocation counts сохранены. [Решение](evidence/iteration-0012/decision.json) · [Review](evidence/iteration-0012/composition-candidate-review.md)

До кода и результатов объявлены общие критерии. Все semantic/build checks PASS, actual call/allocation bytes сокращаются минимум на 2048, physical binding/accepted receipts/Fence и allocation counts сохраняются. Median CPU regression не выше +3% отдельно в каждой warm1/warm32/cold1/cold32 cell. Для утверждения ускорения дополнительно нужны aggregate warm median не выше −2%, минимум 12/16 warm wins и минимум 6/8 в каждой warm cell. Если speed gate не пройден при выполненных footprint/no-regression и semantic/build gates, разрешена только приёмка ARCHITECTURAL_ONLY по пользовательскому §8 без утверждения ускорения. Иначе REJECT с восстановлением собственного candidate hunk. [Полные критерии](EXPERIMENTS.md)

E0007 сохраняет решение REJECTED и восстановленный production. Повтор подхода требует новых значимых доказательств. История и выборки доступны в [решении](evidence/iteration-0005/decision.json) и [журнале опытов](EXPERIMENTS.md).

Candidate прошёл четыре canonical раунда по 468 cases, quiet и x86 ASan с пустым stderr, central 15 suites/16 runs и полную сборку. 64 paired процесса выполнили 6412800 operations, все четыре no-regression gates PASS. Aggregate warm median −5,9114735%, wins 12/16, но warm1 wins 5/8 ниже 6/8. Speed gate FAIL, доказанное ускорение не заявляется. Область включает fixture template copy и stdio FS, полный Matrix/tick не подтверждён. [Итог](evidence/iteration-0012/validation-summary.json) · [Методика](BENCHMARKS.md)

Следующий точный шаг — P1/NGR-0105, actual `ActorGenericInvoke→ActorGenericTransactionCore` SETANIM replay с готовым typed request, direct sparse SET и dense compatibility control. Native sparse/journal уже существуют, повторять их внедрение не нужно. Разделить fallback reasons, clone bytes, pool hit/miss, dense iterations, journal changes, allocations и ownership checks. Сначала branch/cost receipts и correctness/baseline на 1/32 owners, VM/Session marshalling и campaign frequency отдельно. [Точный план](evidence/iteration-0012/next-setanim.md)

Четыре counted процесса, strict collector и bounded new ENGINE/GAME graph smoke PASS. Graph receipt 1, nodes 199, links 2234, BeginRefs 20, target_status 2, original maps/_load line 51 продолжение отказало как прежде. Семь private input dirs удалены. Provenance содержит 18 candidate binary records, 12 dependency manifests, 25 generator manifests и 112 raw log records. [Manifest](evidence/iteration-0012/input-manifest.json) · [Graph smoke](evidence/iteration-0012/graph-smoke.json)

E0013 принят как конечный baseline, 468 cases canonical/quiet/ASan, central 15 suites/16 runs и 32 baseline-процесса PASS. Private cleanup и strict provenance подтверждены. Его численные результаты и пределы сохраняются отдельно, выполненное исследование не повторяется. [Итог](evidence/iteration-0011/validation-summary.json) · [Baseline](evidence/iteration-0011/baseline.json) · [Граница](evidence/iteration-0011/face-resource-boundaries.md)

E0012/NGR-0604 принят. Central resource integration дала 80 positive native runs и восемь negative checks, шесть private directories удалены. Strict compiler provenance gate прошёл отдельно от functional acceptance. Эти доказательства, default 13/resource 15 suites и accepted resource identities сохраняются. [Итог](evidence/iteration-0010/validation-summary.json) · [Protocol](evidence/iteration-0010/protocol-checks.json) · [Dependency gate](evidence/iteration-0010/resource-dependency-checks.json)

Итерация 0009 приняла E0011 только для bounded GRAPH, receipt 1, nodes 199, links 2234, BeginRefs 20 и pre-continue target_status 2. Продолжение отказало в maps/_load на строке 51, конкретный operand не установлен. Session не started, post-check отсутствует, frame-smoothing receipt `opened=0` не исключает startup settling GAME_RUN_FRAME. Семь protocol cases и реальный watchdog PASS. Полный активный тик не подтверждён. [Результат](evidence/iteration-0009/graph-probe.json) · [Protocol](evidence/iteration-0009/protocol-checks.json) · [Provenance](evidence/iteration-0009/input-manifest.json)

Предыдущая итерация 0008 приняла E0010 с 1595 cases, quiet/ASan, 13 suites, geometry-stratified baseline и original-resource validation. Эти результаты и ограничения сохраняются отдельно. [Компонент](evidence/iteration-0008/resource-components.json) · [Baseline](evidence/iteration-0008/baseline.json) · [Original resources](evidence/iteration-0008/original-resources.json)

**Принятые результаты и сборка**

Итерация 0002 приняла float query replay и regression/measurement-инфраструктуру, E0003 отклонён. Итерация 0003 приняла GETEYE matrix translation E0005 по компонентным критериям и полной сборке. Подробная история, исходные выборки и ограничения находятся в [журнале опытов](EXPERIMENTS.md), [BENCHMARKS.md](BENCHMARKS.md) и evidence [0002](evidence/iteration-0002/input-manifest.json) и [0003](evidence/iteration-0003/input-manifest.json).

Текущая полная MSVC x86 сборка `WolfSP.exe`, `qagamex86.dll`, `cgamex86.dll`, `uix86.dll` E0014 PASS, src-tree `5c53f3c6a396a7021f6cc498f72c7ba1f54f3ce1`. Copied GAME include SHA совпадает с принятым production. Manifest фиксирует четыре binary hashes, config, `+set` и ручные gameplay checks. Архив `CODPORT-SP-native-game-runtime-E0014-windows-x86.zip` формируется в outputs после публикации с фактическим SOURCE_SHA, без original resources/OpenAL. Исторический архив E0005 сохранён отдельно. [Текущий build manifest](evidence/iteration-0012/build-manifest.json) · [Передача сборки](HANDOFF.md)

**Границы и блокеры**

E0004 проверял реальные GETEYE adapters при явно отмеченных matrix/resource/clock/VM fixtures. E0006 расширяет baseline на конкретный GAME bone provider/cache. Реальный полный provider/resource chain, обычный GAME startup и полный активный SV тик требуют отдельных подтверждений. [Текущие границы](HANDOFF.md)

Оригинальные ресурсы доступны в `C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main`, найдено 16 PK3. Asset dependency разрешена. Original-resource Training witness и три group providers прошли побитовое сравнение model/world данных, дополнительный original-group MSVC x86 ASan PASS. Извлечённые коммерческие файлы остаются только в ignored build, evidence содержит результаты, хеши и имена. [Original resources](evidence/iteration-0008/original-resources.json)

Полный campaign headless остаётся BLOCKED по server startup/player lifecycle. Обычный campaign owner отклоняет dedicated, продолжение startup ожидает локального игрока. Bounded GRAPH публикация подтверждена отдельно от отказавшего продолжения и полного campaign. Pose probe BLOCKED по отсутствующему r236 script. Доступность оригинальных ресурсов учитывается отдельно от этих blockers.

Итерация 0011 опубликована в `a772b2a9b52cb12f7312ecbed4e232227e6d510a`. Итерация 0012 завершила E0014 по заранее объявленным критериям как ARCHITECTURAL_ONLY. Доказанного нового ускорения и полного GAME acceptance нет. SHA публикации определяется вершиной Git собственной ветки.

Публикуемый SHA определяется по Git после отправки собственной ветки. Для публикации доступен GitHub connector с `force:false` и `expected_sha`, проверкой идентичности дерева, fetch и soft sync.
