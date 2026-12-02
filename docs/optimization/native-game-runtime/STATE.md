# Состояние автономной работы GAME

| Поле | Состояние на 3 декабря 2026 года |
|---|---|
| Рабочая копия | `C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime` |
| Рабочая ветка | `optimization/native-game-runtime` |
| Исходная ветка | `architecture/native-actor-runtime` |
| Base SHA | `be32540c857f6b099eade25f843065263eb19c6b` |
| Последний принятый коммит до итерации | `317433eff6f7db6f8fd769bbcb36f08f5707fc55` |
| Итерация | `0014` |
| Этап | P1/P3/P6, bounded sampled SETANIM attribution принято |
| Текущая подзадача | E0016 ACCEPTED_ATTRIBUTION, NGR-0106 DONE, следующий NGR-0107 TODO |
| Проверки текущего опыта | 193+5 cases, central15/16, counted6,96children/13549376 operations, overhead/stability и strict collector PASS |
| Производственное состояние | Принят E0014, src-tree `5c53f3c6a396a7021f6cc498f72c7ba1f54f3ce1`, полная MSVC x86 сборка четырёх модулей PASS |
| Автоматизация | `codport-sp-game`, активна каждые 30 минут в этом чате |

Актуальная вершина определяется Git. Поле последнего принятого коммита относится к состоянию до текущей итерации. Запуск продолжает работу под процессным mutex по [регламенту](AUTOMATION.md).

**Текущая работа**

E0016 принят как bounded ACCEPTED_ATTRIBUTION того же actual Invoke/Transaction/Core. Profiling только fixture, original ATR2078/five clips, target1691/branch1614 и прежняя controlled-authority граница сохранены. Counted/quiet/profiled configs различаются явно, disabled/nonsampled observation и source bodies проверены. Production-кандидата и speed claim нет. [Решение](evidence/iteration-0014/decision.json) · [Граница](evidence/iteration-0014/profile-boundaries.md)

96 children выполнили 13549376 operations, восемь AB/BA quiet/profiled пар×6 cells, median CPU overhead от −0,588235% до +4,695513%, все ≤+5%. Other крупнейший8/8 каждой cell, stability gate PASS. В native cells raw other54,92–67,19% sampled wall и10,81–11,82мкс/sample включает measured bookkeeping2,266–2,306мкс и прочую perturbation/unclassified work. Это не CPU и не именованная GAME функция. Individual paired CPU range −9,375…+12,578616%, near-boundary specialized32 сохранены, retries не требовались. [Данные](evidence/iteration-0014/paired.json) · [Разбор bookkeeping](evidence/iteration-0014/attribution-reading.json)

E0007 сохраняет решение REJECTED и восстановленный production. Повтор подхода требует новых значимых доказательств. История и выборки доступны в [решении](evidence/iteration-0005/decision.json) и [журнале опытов](EXPERIMENTS.md).

E0014 принят только как ARCHITECTURAL_ONLY, private call сокращён на 2048 байт. Его semantic/full-build/no-regression gates прошли, speed gate FAIL из-за warm1 wins 5/8 при требуемых 6/8. Доказанное ускорение не заявляется. Принятые functional/paired/graph evidence сохранены отдельно. [Решение](evidence/iteration-0012/decision.json) · [Итог](evidence/iteration-0012/validation-summary.json)

Canonical4/quiet1/profiled4/ASan-profiled1 проверили193 прежних и5 profiler cases, ASan stderr пустой. Central15/16, counted6cells с exact E0015 formulas и12 protocol refusals PASS. Pilot12children CALIBRATED отдельно, minimum quietCPU2,46875с, formal acceptance на нём не основана. Period127, N native1/32=200025/203200, dense1/32=20066/20320 и owner coverage соблюдены. [Итог](evidence/iteration-0014/validation-summary.json) · [Методика и CLI](BENCHMARKS.md)

Следующий точный шаг — NGR-0107, fixture-only detail native other на ordinary/specialized×1/32. Entry_dispatch/fence_guards/mg_prepare/mg_row_guard/ordinary_closure/cleanup/bookkeeping/residual должны точно partition top-level other, старые top totals сохраняются. Восемь quiet/profiled AB/BA пар×4 native cells, CPU overhead≤+5% и source-phase stability≥6/8, bookkeeping/residual видимы. Без source cost proof NO_CANDIDATE_COST_PROOF/INCONCLUSIVE и независимая готовая задача, без бесконечной детализации. Три malloc не выбраны. [Точный план](evidence/iteration-0014/next-other-attribution.md)

Strict provenance PASS, четыре build группы с28 body proofs иGoalBuffers reverse proof каждой, actual compiler commands/build_id/source/binary links проверены. Сохранены19 binary records,13 dependency manifests,25 generator manifests и162 raw log records,11 private contexts удалены. [Manifest](evidence/iteration-0014/input-manifest.json) · [Protocol](evidence/iteration-0014/profile-protocol.json)

E0015/NGR-0105 сохраняет ACCEPTED_COMPONENT_BASELINE, final193 cases canonical×4/quiet/ASan, central15/16,36 quiet процессов/5040000 operations и strict collector PASS. Только исправленная final fixture допустима для profiling, ранний size0 fixture timing superseded. [Итог E0015](evidence/iteration-0013/validation-summary.json) · [Counters](evidence/iteration-0013/counter-formulas.json) · [Superseded](evidence/iteration-0013/superseded-fixture.json)

E0013 принят как конечный baseline, 468 cases canonical/quiet/ASan, central 15 suites/16 runs и 32 baseline-процесса PASS. Private cleanup и strict provenance подтверждены. Его численные результаты и пределы сохраняются отдельно, выполненное исследование не повторяется. [Итог](evidence/iteration-0011/validation-summary.json) · [Baseline](evidence/iteration-0011/baseline.json) · [Граница](evidence/iteration-0011/face-resource-boundaries.md)

E0012/NGR-0604 принят. Central resource integration дала 80 positive native runs и восемь negative checks, шесть private directories удалены. Strict compiler provenance gate прошёл отдельно от functional acceptance. Эти доказательства, default 13/resource 15 suites и accepted resource identities сохраняются. [Итог](evidence/iteration-0010/validation-summary.json) · [Protocol](evidence/iteration-0010/protocol-checks.json) · [Dependency gate](evidence/iteration-0010/resource-dependency-checks.json)

Итерация 0009 приняла E0011 только для bounded GRAPH, receipt 1, nodes 199, links 2234, BeginRefs 20 и pre-continue target_status 2. Продолжение отказало в maps/_load на строке 51, конкретный operand не установлен. Session не started, post-check отсутствует, frame-smoothing receipt `opened=0` не исключает startup settling GAME_RUN_FRAME. Семь protocol cases и реальный watchdog PASS. Полный активный тик не подтверждён. [Результат](evidence/iteration-0009/graph-probe.json) · [Protocol](evidence/iteration-0009/protocol-checks.json) · [Provenance](evidence/iteration-0009/input-manifest.json)

Предыдущая итерация 0008 приняла E0010 с 1595 cases, quiet/ASan, 13 suites, geometry-stratified baseline и original-resource validation. Эти результаты и ограничения сохраняются отдельно. [Компонент](evidence/iteration-0008/resource-components.json) · [Baseline](evidence/iteration-0008/baseline.json) · [Original resources](evidence/iteration-0008/original-resources.json)

**Принятые результаты и сборка**

Итерация 0002 приняла float query replay и regression/measurement-инфраструктуру, E0003 отклонён. Итерация 0003 приняла GETEYE matrix translation E0005 по компонентным критериям и полной сборке. Подробная история, исходные выборки и ограничения находятся в [журнале опытов](EXPERIMENTS.md), [BENCHMARKS.md](BENCHMARKS.md) и evidence [0002](evidence/iteration-0002/input-manifest.json) и [0003](evidence/iteration-0003/input-manifest.json).

Текущая полная MSVC x86 сборка `WolfSP.exe`, `qagamex86.dll`, `cgamex86.dll`, `uix86.dll` E0014 PASS, src-tree `5c53f3c6a396a7021f6cc498f72c7ba1f54f3ce1`. Copied GAME include SHA совпадает с принятым production. Manifest фиксирует четыре binary hashes, config, `+set` и ручные gameplay checks. Архив `CODPORT-SP-native-game-runtime-E0014-windows-x86.zip` создан в outputs с SOURCE_SHA `ae34de431fe5a97acd1528042918002853d530dd`, без original resources/OpenAL. SHA-256 архива `3ac9698a747e0d30b03173eee2ef9db41c45968e7864522f29735800cabca7e6`, 3572156 байт. Исторический архив E0005 сохранён отдельно. [Текущий build manifest](evidence/iteration-0012/build-manifest.json) · [Передача сборки](HANDOFF.md)

**Границы и блокеры**

E0004 проверял реальные GETEYE adapters при явно отмеченных matrix/resource/clock/VM fixtures. E0006 расширяет baseline на конкретный GAME bone provider/cache. Реальный полный provider/resource chain, обычный GAME startup и полный активный SV тик требуют отдельных подтверждений. [Текущие границы](HANDOFF.md)

Оригинальные ресурсы доступны в `C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main`, найдено 16 PK3. Asset dependency разрешена. Original-resource Training witness и три group providers прошли побитовое сравнение model/world данных, дополнительный original-group MSVC x86 ASan PASS. Извлечённые коммерческие файлы остаются только в ignored build, evidence содержит результаты, хеши и имена. [Original resources](evidence/iteration-0008/original-resources.json)

Полный campaign headless остаётся BLOCKED по server startup/player lifecycle. Обычный campaign owner отклоняет dedicated, продолжение startup ожидает локального игрока. Bounded GRAPH публикация подтверждена отдельно от отказавшего продолжения и полного campaign. Pose probe BLOCKED по отсутствующему r236 script. Доступность оригинальных ресурсов учитывается отдельно от этих blockers.

Итерация 0013 опубликована в `317433eff6f7db6f8fd769bbcb36f08f5707fc55`. Итерация 0014 завершила E0016/NGR-0106 только в bounded profiling scope. Production src-tree5c53 unchanged, сборка/архив E0014 актуальны, новой полной сборки/release нет. E0014 остаётся ARCHITECTURAL_ONLY, нового production-кандидата, speed claim и полного GAME acceptance нет. SHA публикации определяется вершиной Git собственной ветки.

Публикуемый SHA определяется по Git после отправки собственной ветки. Для публикации доступен GitHub connector с `force:false` и `expected_sha`, проверкой идентичности дерева, fetch и soft sync.
