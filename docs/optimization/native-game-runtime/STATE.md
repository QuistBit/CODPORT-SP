# Состояние автономной работы GAME

| Поле | Состояние на 3 декабря 2026 года |
|---|---|
| Рабочая копия | `C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime` |
| Рабочая ветка | `optimization/native-game-runtime` |
| Исходная ветка | `architecture/native-actor-runtime` |
| Base SHA | `be32540c857f6b099eade25f843065263eb19c6b` |
| Последний принятый коммит до итерации | `36eb7831fc845e111321b05988885ad3c3e92788` |
| Итерация | `0021`, завершена |
| Этап | P1/P3/P6, private ExactCurrent Scope factor |
| Текущая подзадача | E0023 ACCEPTED, NGR-0113 DONE |
| Сделано | Все semantic/source/callback/ASan/CPU/memory gates, полная сборка, graph smoke и profiler compatibility PASS |
| Незавершённое | Проверка output receipt E0023 перед продолжением, NGR-0201 Look baseline TODO, полный SV тик |
| Производственное состояние | Принят src-tree `eae7fc69f713d46159eed88441b5c9c26d36d975`, изменён только private factor в stance-vm.inc |
| Автоматизация | `codport-sp-game`, активна каждые 30 минут в этом чате |

Актуальная вершина определяется Git. Поле последнего принятого коммита относится к состоянию до текущей итерации. Запуск продолжает работу под процессным mutex по [регламенту](AUTOMATION.md).

**Принятый результат E0023**

Private validated body устраняет два чистых callback-free Scope повтора в Exact→known Current. Имя, function-pointer identity и входной Scope у `r243_stance_current`, порядок prechecks и все post-callback Scopes сохранены. Actual differential из 36 cases прошёл в 12 процессах control/candidate: canonical4, semantic-quiet1 и ASan1 каждой стороны. Полные case dictionaries, callback traces и Actor/Sentient/Entity совпали. Только четыре байта Entity.targetname2548…2551 нормализованы для cross-process ASLR, внутри каждого run полный raw oracle сохранён. [Решение](evidence/iteration-0021/decision.json) · [Source proof](evidence/iteration-0021/source-body-proof.json) · [Differential](evidence/iteration-0021/exact-components.json)

Formal A/B выполнил 8388608 операций в 128 процессах, по 8 пар каждой из 8 cells, N65536. Stack medians read1/setter1/read32/setter32 —−5,48048/−8,18027/−7,56757/−5,97871%, wins7/7/8/8. Каждая stack cell прошла заранее закреплённые≤−3% и≥6/8wins, все legacy cells прошли≤+2%, все memory gates≤control maximum+1MiB PASS. Минимальный CPU child —2,1875с. Это измеримый выигрыш данного whole-child component workload, не полный тик или original performance equivalence. [Критерии до patch](evidence/iteration-0021/acceptance.md) · [Paired data](evidence/iteration-0021/paired.json) · [CPU/wall/memory/CLI](BENCHMARKS.md)

Control и candidate benchmark прошли по 6 процессов, результаты и external counters равны. Old22caller/336GAME suites в 3 configs, central15suites/16runs и resource verifier PASS. Logical-Current compatibility прошла quiet4/profiled4/profiledASan1, positive21/18 и whole22 count278, partition/reverse proofs PASS. Mixed `current_boundary` объявлен явно, нового profile timing claim нет. Strict collector подтвердил 36 записей бинарников,84dependency manifests,73generator manifests,240raw logs,69negative checks и24final private contexts cleanup. Три superseded dev contexts удалены отдельно и не участвовали в performance. [Итог](evidence/iteration-0021/validation-summary.json) · [Manifest](evidence/iteration-0021/input-manifest.json) · [Compatibility](evidence/iteration-0021/profiler-compat.json)

**Следующий точный шаг**

Сначала найти E0023 source/archive receipt в outputs JSON/report. Если receipt отсутствует после аварии, восстановить packaging из проверенной E0023 сборки и фактического опубликованного Git SHA, проверить src-tree и module hashes, записать SOURCE_SHA/archive hash без догадки о будущем commit. Затем перейти к NGR-0201.

NGR-0201 TODO/P2 — bounded native-on, warm, same-tick Look YAW_LIMITS baseline: actual ActorLookApply и arithmetic header поверх existing Core/ATR2078/layout/clone replay. Метод меняет Look64 при отсутствии node commands, но сегодня всё равно достигает dense Clone. Сначала подтвердить этот путь без forced native-off, проверить все2078node/notify/name bits, Look64 и остальное состояние, callback1/2 refusal/reset/lease/revision/import и cleanup. Измерить clone/pool/alloc/copy/dense rows/import отдельно, затем CPU/wall/memory на1/32owners. Простой direct whitelist запрещён до private64 staging/lifetime/rollback proof: текущий Apply может записать live state до final fence. [Точный план](evidence/iteration-0021/exact-current-boundaries.md) · [Задачи](TASKS.md)

**Сборка и передача**

Полная MSVC x86 сборка WolfSP/GAME/CGAME/UI PASS. Actual copied stance SHA совпадает с `d09fb0fd53082bb3981f00e89a4982f0e0f82b56865b7fd360d504d03f3390ee`, src-tree `eae7fc69f713d46159eed88441b5c9c26d36d975`. Новый bounded graph smoke сохранил receipt1/nodes199/links2234/BeginRefs20,target2 и прежний maps/_load51refusal, Session не started. Полный активный тик не принят. [Build manifest](evidence/iteration-0021/build-manifest.json) · [Graph smoke](evidence/iteration-0021/graph-smoke.json)

Пакет `CODPORT-SP-native-game-runtime-E0023-windows-x86.zip` формируется после source commit с фактическим SOURCE_SHA, четырьмя module hashes, configuration/+set/manual checks, без original resources/OpenAL. Source/archive receipt и действительный hash будут в outputs JSON/report. Неизвестные commit/archive SHA здесь не задаются. Исторический E0018 archive сохранён отдельно. [Передача сборки](HANDOFF.md) · [Воспроизведение](evidence/iteration-0021/README.md)

**Сохранённые результаты и блокеры**

E0022 остаётся accepted native-region evidence, E0021 — actual-caller baseline, E0020 — normal caller proof. Их raw QPC/VM-mode differences не являются новым CPU gain. E0014 ARCHITECTURAL_ONLY сохраняет прежний failed speed gate, E0003/E0007 REJECTED не повторяются без новых данных. История находится в [журнале опытов](EXPERIMENTS.md).

Оригинальные 16PK3 доступны в `C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main`. Private resources не публикуются, большие raw logs сохраняются lossless zlib+base64 с raw SHA/length. NGR-0003 campaign headless BLOCKED по startup/player lifecycle, NGR-0005 pose probe BLOCKED по отсутствующему r236 script. Full campaign, client integration и полный активный тик остаются отдельными проверками. Цель ~2мс с прежними50мс/20Гц не достигнута.

SHA публикации определяется вершиной Git собственной ветки. Публикация через GitHub connector сохраняет `force:false`/`expected_sha`, tree identity, fetch и soft sync.
