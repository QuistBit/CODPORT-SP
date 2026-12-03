# Состояние автономной работы GAME

| Поле | Состояние на 3 декабря 2026 года |
|---|---|
| Рабочая копия | `C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime` |
| Рабочая ветка | `optimization/native-game-runtime` |
| Исходная ветка | `architecture/native-actor-runtime` |
| Base SHA | `be32540c857f6b099eade25f843065263eb19c6b` |
| Последний принятый коммит до итерации | `2754d9bd18a56690f5bb307f243f25ebc8c1772a` |
| Итерация | `0016`, завершена |
| Этап | P1/P3/P6, full-snapshot equality |
| Текущая подзадача | E0018 ACCEPTED, NGR-0108 DONE |
| Сделано | Focused actual-header proof, control/candidate semantic/ASan, central regressions, quiet paired CPU, strict provenance, четыре модуля и bounded graph PASS |
| Незавершённое | NGR-0109 stance baseline TODO, broader provider chain и общая цель полного SV тика открыты |
| Производственное состояние | Принят src-tree `962e362c161c4392f6a2e8e661cfd87c64a3b680`, изменены только четыре Boolean comparisons в Generic Core |
| Автоматизация | `codport-sp-game`, активна каждые 30 минут в этом чате |

Актуальная вершина определяется Git. Поле последнего принятого коммита относится к состоянию до текущей итерации. Запуск продолжает работу под процессным mutex по [регламенту](AUTOMATION.md).

**Принятый результат**

E0018 использует существующий `R242ExactATRBytesEqual` для четырёх full actor/entity comparisons. Header, полные snapshots 13376/3128 байт с padding, allocations/copies, guard order, два callbacks и request/ref/lease CRT сохранены. Whole-file normalized replacement proof подтверждает только эти четыре выражения. [Решение](evidence/iteration-0016/decision.json) · [Source proof](evidence/iteration-0016/four-site-proof.json)

Focused canonical×4 fresh cold processes и ASan×1 выполнили по 1685893 actual comparisons. Control и candidate каждый прошли canonical×4/quiet×1/ASan×1 по 193+5+3 cases, central 15 suites/16 runs и 12 counted processes с одинаковыми receipts/counters. Формальные 64 quiet processes выполнили 25600000 операций, восемь AB/BA пар каждой из четырёх cells. Медианы парного CPU изменения ordinary1/specialized1/ordinary32/specialized32 составили −33,150731/−33,863240/−30,713421/−30,747332%, каждая cell дала 8/8 wins и прошла предварительные ≥5%/≥6 wins gates. Это выигрыш данного component workload, не full tick, FPS или original GAME equivalence. [Итог](evidence/iteration-0016/validation-summary.json) · [Методика и команды](evidence/iteration-0016/README.md) · [CPU/wall/memory](BENCHMARKS.md)

Strict collector проверил 23 binary records, 17 compiler dependency manifests, 33 generator manifests, 145 raw log records и удаление 14 private directories. Пять negative protocol cases PASS. Focused proof сохраняет bytes/guards/x87 control/status и MXCSR, но не подтверждает non-AVX hardware dispatch или non-vector compile fallback. VM/Session/current/controller/frame/resource authorities component fixture сохраняют отдельные границы. [Manifest](evidence/iteration-0016/input-manifest.json) · [Аудит](evidence/iteration-0016/exact-fence-boundaries.md)

**Следующий точный шаг**

NGR-0109 TODO/P1 — finite actual `r243_stance_game_query` read/setter replay, whole stance.inc/data/path kernel на actual GAME layouts и existing lease/current/reentry scaffold. Начальная матрица минимум 192 read и 12 valid setter cases, затем invalid/owner/callback/slot-reuse/cleanup boundaries. Path flag-provider authority явно контролируется, Pathfinder не меняется. Canonical/quiet/ASan/counted, separate read/setter CPU/wall/memory на 1/32 actors и provenance предшествуют production candidate. Архивные 598 calls/0,360 мс inclusive обосновывают приоритет и не переносятся на VPS. [Точный план](evidence/iteration-0016/next-stance-replay.md) · [Задачи](TASKS.md)

**Сборка и передача**

Полная MSVC x86 сборка `WolfSP.exe`, `qagamex86.dll`, `cgamex86.dll`, `uix86.dll` E0018 PASS, src-tree `962e362c161c4392f6a2e8e661cfd87c64a3b680`. Copied GAME include SHA совпадает с принятым production. Manifest фиксирует четыре binary hashes, config, `+set` и ручные gameplay checks. Пакет `CODPORT-SP-native-game-runtime-E0018-windows-x86.zip` формируется в outputs после публикации с фактическим SOURCE_SHA, без original resources/OpenAL. E0014 и более ранние архивы сохраняются как история. [Build manifest](evidence/iteration-0016/build-manifest.json) · [Передача сборки](HANDOFF.md)

Новый real ENGINE/GAME bounded graph smoke PASS, receipt 1/nodes199/links2234/BeginRefs20 и target_status2. Continue сохранил прежний отказ `maps/_load:51`, Session не started. Parent HEAD metadata отделена от фактически собранного runtime source. Это не приёмка campaign или полного активного тика. [Graph smoke](evidence/iteration-0016/graph-smoke.json)

**Сохранённые результаты и блокеры**

E0017 ACCEPTED_DETAIL_SOURCE_EVIDENCE и E0016 ACCEPTED_ATTRIBUTION остаются instrumented QPC-wall evidence с видимым bookkeeping, без CPU correction. E0015 accepted SETANIM baseline, E0013 accepted FACE baseline и E0012 accepted resource integration не исследуются заново. E0014 ARCHITECTURAL_ONLY сохраняет прежний failed speed gate, E0003/E0007 REJECTED не повторяются без новых значимых данных. Полная история и границы находятся в [журнале опытов](EXPERIMENTS.md), [BENCHMARKS.md](BENCHMARKS.md) и [HANDOFF.md](HANDOFF.md).

Оригинальные ресурсы доступны в `C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main`, 16 PK3. Asset dependency разрешена, original witness/group и ASan приняты отдельно. Коммерческие resource bytes остаются только в ignored/private build, публикуются результаты, хеши и имена. [Original validation](evidence/iteration-0008/original-resources.json)

NGR-0003 full campaign headless BLOCKED по startup/player lifecycle, обычный campaign owner отклоняет dedicated, продолжение ожидает локального игрока. NGR-0005 pose probe BLOCKED по отсутствующему r236 script. Bounded GRAPH публикация не устраняет эти blockers. Цель ~2 мс активного полного SV тика с сохранением 50 мс/20 Гц не достигнута.

SHA публикации определяется вершиной Git собственной ветки. Для публикации доступен GitHub connector с `force:false` и `expected_sha`, проверкой идентичности дерева, fetch и soft sync.
