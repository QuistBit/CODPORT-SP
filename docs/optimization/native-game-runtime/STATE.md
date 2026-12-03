# Состояние автономной работы GAME

| Поле | Состояние на 3 декабря 2026 года |
|---|---|
| Рабочая копия | `C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime` |
| Рабочая ветка | `optimization/native-game-runtime` |
| Исходная ветка | `architecture/native-actor-runtime` |
| Base SHA | `be32540c857f6b099eade25f843065263eb19c6b` |
| Последний принятый коммит до итерации | `5b08f2e37e083799553437326b48bf6c88087058` |
| Итерация | `0024`, завершена |
| Этап | P2/P3/P6, production Look64 experiment |
| Текущая подзадача | E0026 ACCEPTED, NGR-0203 DONE |
| Сделано | Actual-source semantic/count/ASan, formal CPU/memory, full-build/graph и strict collector PASS |
| Незавершённое | NGR-0204 consumer/cost/certificate proof, отдельные campaign/pose/gameplay проверки |
| Производственное состояние | Принят src-tree `f0c1edaf5900c40a11e7094f2b9f03e78fa92554`, narrow private64 Look staging без dense Clone |
| Автоматизация | `codport-sp-game`, активна каждые 30 минут в этом чате |

Актуальная вершина определяется Git. Поле последнего принятого коммита относится к состоянию до текущей итерации. Запуск продолжает работу под процессным mutex по [регламенту](AUTOMATION.md).

**Принятый результат E0026**

Принята exact production реализация private64 Look staging без dense Clone для native-on same-tick unmounted/non-detached frame=0 YAW_LIMITS. Control собран до patch, candidate — из actual source с адаптированным generator, не из прежнего overlay. Dense validation, все fences/ranges/borrowed cleanup и stale importedRevision сохранены. Изменены только два private .inc файла Generic/Look, shared/client/arithmetic interfaces не менялись. [Критерии до patch/timing](evidence/iteration-0024/acceptance.md) · [Решение](evidence/iteration-0024/decision.json) · [Source proof](evidence/iteration-0024/production-source-body-proof.json)

До timing прошли 16 actual-source builds и 26 semantic children — proof 12, tiny benchmark 8 и прежний SETANIM 6. Все 31 permitted-API cases совпали, raw private-write counterexample сохранил ожидаемое различие. Central 15 suites/16 runs и четыре final counted children PASS. На операцию candidate имеет 23 explicit copy requests/17808 B против 25/142584 B control и Clone 0 против 1. Три snapshot allocations/17088 B, 2078 requested validation rows, два callbacks и прежний follow-up import сохранены. Эти счётчики не являются physical traffic или CPU attribution. Предыдущий counted driver report из-за postcheck Path/hash ошибки сохраняется как superseded.

Формальная серия N100000, 32 children/3200000 операций, 8 AB/BA пар каждой cell. Paired median CPU deltas для 1/32 owners — −31,291349/−36,062599%, по 8/8 wins, minimum child CPU 2,5 с. Медианы CPU control→candidate — 39,84375→27,890625 и 56,953125→35,46875 мкс/op, wall — 40,886315→28,367770 и 58,337786→36,550112 мкс/op. Все CPU/memory gates PASS, ARCHITECTURAL_ONLY не использован. Это whole-child component gain с setup/prime/request/checksum/final oracle/follow-up import/cleanup, не полный SV тик. [Paired data](evidence/iteration-0024/paired.json) · [CPU/wall/memory/CLI](BENCHMARKS.md)

Полная четырёхмодульная сборка и bounded graph PASS. Graph сохранил receipt1/nodes199/links2234/BeginRefs20/target2 и прежний maps/_load:51 refusal, Session не started. Strict collector подтвердил 35 записей бинарников, 26 dependency manifests, 71 generator manifests, 119 raw log records и cleanup 21 final private contexts. Protocol прошёл 574 typed checks, 4 actual CLI refusals и 2 real driver failures до assets. Два superseded reports и два их contexts учтены отдельно. [Итог](evidence/iteration-0024/validation-summary.json) · [Manifest](evidence/iteration-0024/input-manifest.json) · [Graph](evidence/iteration-0024/graph-smoke.json)

Предварительно закреплены 8 AB/BA пар каждой 1/32-owner cell, fixed N после pilot ≥1 CPU с. Главный speed gate — median paired CPU ≤−3% и ≥6/8 wins каждой cell, candidate peakWS/pagefile ≤control maximum+1 MiB. Заранее разрешён ARCHITECTURAL_ONLY без speed claim, только если все semantic/source/full-build/integration gates PASS, Clone устранён и каждая CPU cell ≤+2% при тех же memory limits. Иначе сохранить evidence и восстановить только собственные production hunks. Полная сборка/graph подтверждают candidate до production принятия, archive — после publication с actual SOURCE_SHA.

**Принятый ограниченный proof E0025**

Компонентный overlay настоящего Core проверил private64 proposal для native-on same-tick unmounted/non-detached YAW_LIMITS с frame=0. Шесть builds, control/proposed × canonical/semantic CPU-quiet/ASan, дали 12 functional children, по canonical×4, quiet×1 и ASan×1 каждой стороны. Каждый исполнил 24 inherited и 32 новых cases. Во всех процессах 31 permitted-API case совпал по return/callback order/state digest. Один raw private-write case сохраняет намеренное различие dense/proposal. Universal raw-memory или byte-identical pointer-header equivalence не заявлена. [Приёмка до runtime](evidence/iteration-0023/acceptance.md) · [Proof](evidence/iteration-0023/proof.json) · [Решение](evidence/iteration-0023/decision.json)

Сохранены dense validation/fences, Clone refusal preconditions, отдельные proposal/captured triple ranges, borrowed cleanup и stale importedRevision. Prepublication refusal oracle сравнивает полный header/revision, owned state и GAME records. Captured ranges и proposal проверены после reset внутри callback. Generation/serial fault не выдаётся за полное recreate/slot reuse, resource_guard отказывает в Build до callbacks и не подтверждает late active-assets refusal. В просмотренных разрешённых API не найден обходящий busy/revision/cancel writer, контракт ограничен этим source/writer map. [Границы](evidence/iteration-0023/private-look-proof-boundaries.md) · [Writer map](evidence/iteration-0023/public-writer-map.md)

Strict collector подтвердил 21 запись бинарников, 6 proposal и 9 central dependency manifests, 62 raw log records и cleanup 8 final private contexts. Проверены 406 typed negatives, 12 actual CLI exit2 refusals и central 15 suites/16 runs. Пять dev builds и четыре их contexts сохранены отдельно как superseded. Production src-tree eae7fc69 не изменён, `production_ready=false`, performance experiment, speed claim, новый module build/архив отсутствуют. [Итог](evidence/iteration-0023/validation-summary.json) · [Manifest](evidence/iteration-0023/input-manifest.json) · [Dev evidence](evidence/iteration-0023/superseded-dev.json) · [README](evidence/iteration-0023/README.md)

**Принятый результат E0024**

Actual Transaction→Core→ActorLookApply и целый MSVC x86 Look arithmetic header исполняются на GAME layouts и original ATR2078. Native-on=1, warm same-tick unmounted YAW_LIMITS достигает dense Clone без forced-off. Outer LookInvokeCore/LookBegin/Fence, VM/Session, controller/source broker и frame/resource/current authority этим replay не подтверждаются. Все 24 cases прошли canonical×4, quiet×1 и ASan×1 с пустым stderr, tiny N128 проверен для 1/32 owners в трёх конфигурациях. Прямой kernel FP oracle прошёл четыре rounding modes, это отдельная проверка kernel, не outer admission. Сохранены Look64, все 2078 nodes и logical names, весь notify и initialized owned name prefix, прочее состояние и callback/refusal/reset/lease/revision guards. Неинициализированный capacity tail не объявляется семантическим output. [Итог](evidence/iteration-0022/validation-summary.json) · [Границы](evidence/iteration-0022/look-limits-boundaries.md)

Формальная серия выполнила 600000 операций в 12 quiet процессах, N50000, по шесть повторов каждой cell с чередованием 1/32. Медианы whole-child CPU составили 40 и 60,9375 мкс/операцию, wall — 41,057941 и 62,533498 мкс. Минимальный CPU child — 1,9375 с. Включены setup/prime, формирование request, loop/checksum, полный final oracle, отдельный follow-up Acquire и cleanup. Это baseline одной revision, не isolated handler/clone CPU или выигрыш новой оптимизации. Pilot N20000 сохранён как слишком короткий, N50000 закреплён отдельной calibration до formal. [Критерии до timing](evidence/iteration-0022/acceptance.md) · [CPU/wall/memory/CLI](BENCHMARKS.md)

Counted companion N128 на обеих cells подтвердил на операцию три allocations/free с requested 17088 B, один clone с 124840 explicit copy bytes и pool hit, 25 explicit memcpy requests/142584 B, 2078 requested validation rows и два callbacks. В loop нет node journals/imports, отдельный follow-up импортирует по 2078 rows для 1/32 owners. Счётчики не включают весь compiler traffic и не доказывают physical reads. Strict collector подтвердил 21 запись бинарников, 15 dependency manifests, 34 generator manifests, 73 raw log records, 102 negative checks и cleanup 14 final private directories. Один superseded dev context учтён отдельно. Production src-tree eae7fc69 не изменён, нового ускорения, module build или архива нет. [Counts](evidence/iteration-0022/counts.json) · [Cost formulas](evidence/iteration-0022/cost-ledger.json) · [Manifest](evidence/iteration-0022/input-manifest.json) · [README](evidence/iteration-0022/README.md)

**Принятый результат E0023**

Private validated body устраняет два чистых callback-free Scope повтора в Exact→known Current. Имя, function-pointer identity и входной Scope у `r243_stance_current`, порядок prechecks и все post-callback Scopes сохранены. Actual differential из 36 cases прошёл в 12 процессах control/candidate: canonical4, semantic-quiet1 и ASan1 каждой стороны. Полные case dictionaries, callback traces и Actor/Sentient/Entity совпали. Только четыре байта Entity.targetname2548…2551 нормализованы для cross-process ASLR, внутри каждого run полный raw oracle сохранён. [Решение](evidence/iteration-0021/decision.json) · [Source proof](evidence/iteration-0021/source-body-proof.json) · [Differential](evidence/iteration-0021/exact-components.json)

Formal A/B выполнил 8388608 операций в 128 процессах, по 8 пар каждой из 8 cells, N65536. Stack medians read1/setter1/read32/setter32 —−5,48048/−8,18027/−7,56757/−5,97871%, wins7/7/8/8. Каждая stack cell прошла заранее закреплённые≤−3% и≥6/8wins, все legacy cells прошли≤+2%, все memory gates≤control maximum+1MiB PASS. Минимальный CPU child —2,1875с. Это измеримый выигрыш данного whole-child component workload, не полный тик или original performance equivalence. [Критерии до patch](evidence/iteration-0021/acceptance.md) · [Paired data](evidence/iteration-0021/paired.json) · [CPU/wall/memory/CLI](BENCHMARKS.md)

Control и candidate benchmark прошли по 6 процессов, результаты и external counters равны. Old22caller/336GAME suites в 3 configs, central15suites/16runs и resource verifier PASS. Logical-Current compatibility прошла quiet4/profiled4/profiledASan1, positive21/18 и whole22 count278, partition/reverse proofs PASS. Mixed `current_boundary` объявлен явно, нового profile timing claim нет. Strict collector подтвердил 36 записей бинарников,84dependency manifests,73generator manifests,240raw logs,69negative checks и24final private contexts cleanup. Три superseded dev contexts удалены отдельно и не участвовали в performance. [Итог](evidence/iteration-0021/validation-summary.json) · [Manifest](evidence/iteration-0021/input-manifest.json) · [Compatibility](evidence/iteration-0021/profiler-compat.json)

**Следующий точный шаг**

Перед следующим этапом проверить E0026 source/archive receipt в outputs и восстановить упаковку при отсутствии. Затем NGR-0204 — actual consumer/cost map follow-up Acquire/import после metadata-only Look и отдельный identity/lease/revision/closure/generation/lifetime proof applicability существующего ActorXAnimAcceptMetadata. Частота и цена reconciliation требуют фактических данных, automatic certificate accept не внедрён. Campaign/player lifecycle и отсутствующий r236 pose script остаются отдельными blockers. [Принятые границы](evidence/iteration-0024/production-look-boundaries.md) · [Задачи](TASKS.md)

**Сборка и передача**

Полная E0026 MSVC x86 сборка WolfSP/GAME/CGAME/UI PASS, src-tree `f0c1edaf5900c40a11e7094f2b9f03e78fa92554`. Обе actual copied Generic/Look .inc и emitted GAME dependencies соответствуют candidate. Qagamex86.dll — 3973120 B, SHA256 `85796330505060b88d7b7bf700f98a15ebe9b76fe0cdf5aec832cdc252a75bfb`. Все четыре module hashes/config/+set/manual checks закреплены в manifest. Полный активный тик не принят. [Build manifest](evidence/iteration-0024/build-manifest.json) · [Graph smoke](evidence/iteration-0024/graph-smoke.json)

Пакет `CODPORT-SP-native-game-runtime-E0026-windows-x86.zip` создаётся после source publication с actual SOURCE_SHA, четырьмя module hashes и configuration. Source/archive receipt и действительный SHA будут в outputs JSON/report, неизвестный commit/archive hash здесь не задаётся. Original resources/OpenAL не включаются. Новый запуск сперва восстанавливает packaging при отсутствии receipt. [Воспроизведение и передача](evidence/iteration-0024/README.md)

Пакет `CODPORT-SP-native-game-runtime-E0023-windows-x86.zip` проверен после захвата mutex. SHA256 `25e8d7e4ad09c1bc62956fc3a334dddab9d3f12ea1892dee6051c4c62b58b1c5`, размер 3578404 байт, SourceSHA `01b285ac34c17784d1d95193b9196d63ff87a5ad`, 10 файлов. CRC, module hashes и source receipt PASS, packaging recovery не требуется. Original resources/OpenAL в пакет не входят. Для неизменённого E0024 source применима эта сборка, нового архива нет. [Проверка receipt](evidence/iteration-0022/prior-build-receipt.json) · [Build reference](evidence/iteration-0022/production-build-reference.json) · [Передача](HANDOFF.md)

**Сохранённые результаты и блокеры**

E0022 остаётся accepted native-region evidence, E0021 — actual-caller baseline, E0020 — normal caller proof. Их raw QPC/VM-mode differences не являются новым CPU gain. E0014 ARCHITECTURAL_ONLY сохраняет прежний failed speed gate, E0003/E0007 REJECTED не повторяются без новых данных. История находится в [журнале опытов](EXPERIMENTS.md).

Оригинальные 16PK3 доступны в `C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main`. Private resources не публикуются, большие raw logs сохраняются lossless zlib+base64 с raw SHA/length. NGR-0003 campaign headless BLOCKED по startup/player lifecycle, NGR-0005 pose probe BLOCKED по отсутствующему r236 script. Full campaign, client integration и полный активный тик остаются отдельными проверками. Цель ~2мс с прежними50мс/20Гц не достигнута.

SHA публикации определяется вершиной Git собственной ветки. Публикация через GitHub connector сохраняет `force:false`/`expected_sha`, tree identity, fetch и soft sync.
