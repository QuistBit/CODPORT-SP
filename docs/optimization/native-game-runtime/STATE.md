# Состояние автономной работы GAME

| Поле | Состояние на 3 декабря 2026 года |
|---|---|
| Рабочая копия | `C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime` |
| Рабочая ветка | `optimization/native-game-runtime` |
| Исходная ветка | `architecture/native-actor-runtime` |
| Base SHA | `be32540c857f6b099eade25f843065263eb19c6b` |
| Последний принятый коммит до итерации | `c5c82906eb58de6b4c63b457a62259c288f074c3` |
| Итерация | `0023`, завершена |
| Этап | P2/P3/P6, private64 Look proposal proof |
| Текущая подзадача | E0025 ACCEPTED_BOUNDED_PROPOSAL_PROOF, NGR-0202 DONE |
| Сделано | Конечный dense/proposal differential, ASan, privacy/cleanup/source/protocol и strict collector PASS |
| Незавершённое | NGR-0203, отдельная приёмка точного production candidate, performance и integration |
| Производственное состояние | Принят src-tree `eae7fc69f713d46159eed88441b5c9c26d36d975`, нового production candidate нет |
| Автоматизация | `codport-sp-game`, активна каждые 30 минут в этом чате |

Актуальная вершина определяется Git. Поле последнего принятого коммита относится к состоянию до текущей итерации. Запуск продолжает работу под процессным mutex по [регламенту](AUTOMATION.md).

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

NGR-0203 требует отдельного acceptance.md до production patch/timing, exact source/differential/ASan/privacy gates и численных per-cell CPU/wins/memory thresholds с reject/restore правилом. Generator нужно адаптировать к source-patched actual Core и связать actual compiler inputs, прежний overlay proof нельзя вслепую применить как production patch. Сопоставимые native-on 1/32-owner A/B выполняются с fixed N после pilot ≥1 CPU с, 8 AB/BA пар каждой cell. Full four-module build, bounded graph и archive относятся к принятому production изменению. Сохраняются dense validation, все fences, writer/pointer boundaries и stale sparse import. Простой whitelist и автоматический ActorXAnimAcceptMetadata не приняты. [Proof boundaries](evidence/iteration-0023/private-look-proof-boundaries.md) · [Задачи](TASKS.md)

**Сборка и передача**

Полная MSVC x86 сборка WolfSP/GAME/CGAME/UI PASS. Actual copied stance SHA совпадает с `d09fb0fd53082bb3981f00e89a4982f0e0f82b56865b7fd360d504d03f3390ee`, src-tree `eae7fc69f713d46159eed88441b5c9c26d36d975`. Новый bounded graph smoke сохранил receipt1/nodes199/links2234/BeginRefs20,target2 и прежний maps/_load51refusal, Session не started. Полный активный тик не принят. [Build manifest](evidence/iteration-0021/build-manifest.json) · [Graph smoke](evidence/iteration-0021/graph-smoke.json)

Пакет `CODPORT-SP-native-game-runtime-E0023-windows-x86.zip` проверен после захвата mutex. SHA256 `25e8d7e4ad09c1bc62956fc3a334dddab9d3f12ea1892dee6051c4c62b58b1c5`, размер 3578404 байт, SourceSHA `01b285ac34c17784d1d95193b9196d63ff87a5ad`, 10 файлов. CRC, module hashes и source receipt PASS, packaging recovery не требуется. Original resources/OpenAL в пакет не входят. Для неизменённого E0024 source применима эта сборка, нового архива нет. [Проверка receipt](evidence/iteration-0022/prior-build-receipt.json) · [Build reference](evidence/iteration-0022/production-build-reference.json) · [Передача](HANDOFF.md)

**Сохранённые результаты и блокеры**

E0022 остаётся accepted native-region evidence, E0021 — actual-caller baseline, E0020 — normal caller proof. Их raw QPC/VM-mode differences не являются новым CPU gain. E0014 ARCHITECTURAL_ONLY сохраняет прежний failed speed gate, E0003/E0007 REJECTED не повторяются без новых данных. История находится в [журнале опытов](EXPERIMENTS.md).

Оригинальные 16PK3 доступны в `C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main`. Private resources не публикуются, большие raw logs сохраняются lossless zlib+base64 с raw SHA/length. NGR-0003 campaign headless BLOCKED по startup/player lifecycle, NGR-0005 pose probe BLOCKED по отсутствующему r236 script. Full campaign, client integration и полный активный тик остаются отдельными проверками. Цель ~2мс с прежними50мс/20Гц не достигнута.

SHA публикации определяется вершиной Git собственной ветки. Публикация через GitHub connector сохраняет `force:false`/`expected_sha`, tree identity, fetch и soft sync.
