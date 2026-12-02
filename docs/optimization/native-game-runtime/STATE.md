# Состояние автономной работы GAME

| Поле | Состояние на 3 декабря 2026 года |
|---|---|
| Рабочая копия | `C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime` |
| Рабочая ветка | `optimization/native-game-runtime` |
| Исходная ветка | `architecture/native-actor-runtime` |
| Base SHA | `be32540c857f6b099eade25f843065263eb19c6b` |
| Последний принятый коммит до итерации | `1ad5181d8f8511264dd43e6b1f1631aa2fe48616` |
| Итерация | `0015` |
| Этап | P1/P3/P6, SETANIM detail source evidence принято |
| Текущая подзадача | E0017 ACCEPTED_DETAIL_SOURCE_EVIDENCE, NGR-0107 DONE, следующий NGR-0108 TODO |
| Проверки текущего опыта | Final5configs193+5+3/ASan, central15/16/counts6,64children/12903200 operations, overhead/source-stability и strict collector PASS |
| Производственное состояние | Принят E0014, src-tree `5c53f3c6a396a7021f6cc498f72c7ba1f54f3ce1`, полная MSVC x86 сборка четырёх модулей PASS |
| Автоматизация | `codport-sp-game`, активна каждые 30 минут в этом чате |

Актуальная вершина определяется Git. Поле последнего принятого коммита относится к состоянию до текущей итерации. Запуск продолжает работу под процессным mutex по [регламенту](AUTOMATION.md).

**Текущая работа**

E0017 принят как bounded ACCEPTED_DETAIL_SOURCE_EVIDENCE. Восемь fixture-only detail categories точно partition native other, source semantics/top categories и прежняя controlled-authority граница сохранены. Fence_guards largest8/8 каждой ordinary/specialized×1/32 cell, включая видимые bookkeeping/residual. Raw6,8457–7,2749мкс/sample и48,58–50,94%other относятся к instrumented wall всей фазы с двумя leases и полными guards, не к CRT memcmp CPU. Production patch не вносился. [Решение](evidence/iteration-0015/decision.json) · [Review](evidence/iteration-0015/detail-boundaries.md)

64 children выполнили12903200 operations, восемь AB/BA пар×4 native cells. Median CPU overhead ordinary1/32 +4,341737/+2,591787%, specialized1/32 +1,374619/+0,460829%, все≤+5%. Source stability PASS, retries0. Bookkeeping3,459–3,591мкс/sample,24,56–26,18%other, не вычитается для чистого GAME времени/CPU. Individual CPU range−9,523810…+12,345679% и VPS dispersion сохранены. [Итог](evidence/iteration-0015/validation-summary.json) · [Чтение результатов](evidence/iteration-0015/fence-reading.json)

Legacy basic build выявил fixture macro parameter ticks/struct.ticks collision, два parameters исправлены в delta. Ранние reports superseded, все пять final configs повторены — canonical4/quiet1/basics1/detailed4/ASan-detail1 по193+5+3 cases PASS, ASan stderr пустой. Central15/16 иcounts6 с exact E0015 formulas PASS. [Компонент](evidence/iteration-0015/detail-components.json) · [Superseded](evidence/iteration-0015/superseded-compile.json)

Pilot8children CALIBRATED отдельно от formal gates. Protocol2successful-native wrong routes+12corrupted detail receipts refused, legacy basic positive32samples/80reads=2560 PASS. Strict collector проверил5×(28body proofs+Goal reverse), actual commands/flags/buildIDs/receipts. Сохранены20 binaries/14deps/28generators/129raw logs,13 final private contexts удалены, два ранних superseded contexts отдельно. [Manifest](evidence/iteration-0015/input-manifest.json) · [Protocol](evidence/iteration-0015/detail-protocol.json)

E0007 сохраняет решение REJECTED и восстановленный production. Повтор подхода требует новых значимых доказательств. История и выборки доступны в [решении](evidence/iteration-0005/decision.json) и [журнале опытов](EXPERIMENTS.md).

E0014 принят только как ARCHITECTURAL_ONLY, private call сокращён на 2048 байт. Его semantic/full-build/no-regression gates прошли, speed gate FAIL из-за warm1 wins 5/8 при требуемых 6/8. Доказанное ускорение не заявляется. Принятые functional/paired/graph evidence сохранены отдельно. [Решение](evidence/iteration-0012/decision.json) · [Итог](evidence/iteration-0012/validation-summary.json)

E0016/NGR-0106 сохраняет ACCEPTED_ATTRIBUTION, 193+5 cases/ASan, central15/16, counts6,96children/13549376 operations и strict collector PASS. Other largest8/8 каждой cell включал bookkeeping, не определил production bottleneck. Его данные и VPS dispersion остаются reference, не переносятся как результат E0017. [Итог E0016](evidence/iteration-0014/validation-summary.json) · [Raw reading](evidence/iteration-0014/attribution-reading.json)

Следующий точный шаг — NGR-0108, proposed эксперимент ровно четырёх full actor/entity mismatch comparisons→`!R242ExactATRBytesEqual` на двух fences. Сначала focused actual-header SSE/доступный AVX/guard-page/FP/cold-dispatch proof. Полные snapshots/padding, allocations, guards/order и оба callbacks сохраняются, request/ref/lease CRT untouched. Затем actual Invoke/quiet/ASan/central и8AB/BA пар×4 cells. До принятия ≥5% median CPU improvement и≥6/8 wins КАЖДОЙ cell, all semantic/provenance/full4module build/graph smoke PASS. Любой провал REJECT/restore, ARCHITECTURAL_ONLY fallback отсутствует. Candidate ещё не реализован. [Точный план](evidence/iteration-0015/next-exact-fences.md)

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

Итерация 0014 опубликована в `1ad5181d8f8511264dd43e6b1f1631aa2fe48616`. Итерация 0015 завершила E0017/NGR-0107 только как bounded source evidence. Production5c53 unchanged, сборка/архив E0014 актуальны, нового fullbuild/release нет. E0014 остаётся ARCHITECTURAL_ONLY, нового production patch/speed claim/full GAME acceptance нет. SHA публикации определяется вершиной Git собственной ветки.

Публикуемый SHA определяется по Git после отправки собственной ветки. Для публикации доступен GitHub connector с `force:false` и `expected_sha`, проверкой идентичности дерева, fetch и soft sync.
