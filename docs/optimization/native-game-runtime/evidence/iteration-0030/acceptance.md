# E0032 — private validated FACE sampler

Итерация 0030, NGR-0116. Parent `ad0f2c0a984a20f002717a0b96f7a81bf7b4545f`, control src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a`. Протокол v2 согласован с root после source-аудита и записан до actual production patch и timing. Это критерии будущего опыта, а не утверждение PASS.

## Гипотеза и точная граница

В известном non-scripted/sourcePose0 вызове GF Matrix уже владеет полными Actor/Entity snapshots. Private worker может повторно использовать эти снимки внутри непрерывного участка без внешних callbacks, убрав две повторные allocation/copy операции публичного sampler. E0031 counted 2 allocations и 16504 requested bytes дают гипотезу, но не атрибуцию CPU.

Private v2 также пропускает только повторные public buffer/overlap/GenericPrivate predicates для уже допущенного borrowed input и собственных local values/times. GF entry ранее исполняет transitive GoalBuffers→StorageProtected→TurretStoragePrivate→GenericPrivate. Между admission, GF capture и private projection нет FS, пользовательского Current или иного reentry. Predicate closure не вызывает host methods и не пишет GAME; GoalLease пишет только локальный lease. TurretClipRange получает build=NULL в рассматриваемых private paths. Срок доказательства не пересекает callback, FS, дальнейший provider или публикацию.

Допуск предполагает валидные живые borrowed objects, корректные immutable resource bounds и одновременно живые непересекающиеся C objects. Эквивалентность для stale/fabricated pointers, raw corrupt private extents и адресов предполагаемой будущей callee stack не заявляется. Private API не экспортируется и не принимает произвольные callback/буферы.

Сохраняются свежие lease, GenericPresent, полные header/notify-identity и Actor/Entity comparisons, time/epoch/tick/FaceReady, busy/cancelled/cleanup, все 56 projection nodes, weighted-leaf coverage и staged outputs. ClosureView получает LIVE published record после header validation. Public Sample сохраняет свои admission guards, две allocation/capture, оба произвольных callbacks и все post-callback проверки; общий projection должен обратно соответствовать исходному numeric span. Scripted/source-pose/jumper branches, public ABI, shared/client headers и simulation 50 мс/20 Гц не меняются.

[E0031 baseline](../iteration-0029/validation-summary.json) · [Source boundary](source-boundary.md)

## Порядок и обязательная семантика

Сначала сохранить и проверить actual control builds до production patch. Кандидат допускается только после source/purity/admission/lifetime proof. Требуются actual source/compiler/dependency readbacks контрольного и изменённого sampler, private helper, общего projection и всех включённых providers. Generated fixture обязана проверяемо reverse к соответствующему actual source; parent manifest сам по себе недостаточен.

Проверить original-resource GETEYE/FACE native и dense на 1/32 owners с headlook2041, numeric outputs/cache behavior/callback order, counted companion и cleanup. Отдельно проверить публичный sampler с обоими callback sites, отказами/изменением input/Actor/Entity/header/identity/time/epoch/owner, reset/reuse, alias/busy/ready/tick/coverage, allocation failure, неизменными outputs при отказе и valid retry. Номера намеренно удалённых private allocation sites не обязаны совпадать; причины отказов и public контракт сравниваются содержательно.

Canonical repeats, quiet functional path, MSVC x86 ASan, FP/числовая эквивалентность и existing central regressions обязательны. Сохранить фактическую область oracle и условия fault injection. Full GAME/Actor/Entity world equivalence, arbitrary raw-memory equivalence и all-allocation ledger не выводятся из checksum или partial observer.

## Workload и калибровка

Четыре cells — native1/dense0 × 1/32 owners. Каждая control/candidate пара использует одинаковые original56 resources, admitted setup, pose, prebuilt requests, fixed public backend, owner round-robin и N. Whole-child CPU включает setup/prime/independent dense-math oracle/checksum/cleanup; original extraction/hash preparation выполняется вне child в disposable private context. Resource payloads не публикуются.

Actual hot Invoke, Current chain, source/lease/fence/row guards и warm count0 Plan сохраняются. Старые EF spies/captures/fault/FNV scans не возвращаются в CPU-quiet loop; counted-only observers имеют отдельный companion. Backend фиксирован для public calls данного child, dense mathematical oracle его не переключает.

Pilot исполняет все control/candidate cells с единым N, кратным 32. Начальный N32768. При min process CPU <1,5 с новый общий N для всех cells — `32 * ceil(N * 1.65 / minCPU / 32)`; при minCPU=0 использовать 4N. CLI limit 10000000 не превышать. Выбор зависит только от minimum CPU, не от знака результата. Все pilot attempts и окончательный N сохраняются, N фиксируется до formal и внутри formal не меняется.

Formal — восемь чередующихся AB/BA pairs на каждую из четырёх cells, всего 64 child processes. Каждый formal child обязан иметь GetProcessTimes user+kernel CPU ≥1 с. Собственные компиляции, heavy hashing/collectors и другие управляемые тяжёлые jobs во время formal не выполняются. Сохраняются все порядки, repetitions, receipts, hashes, environment, CPU/wall и memory samples; QPC wall не переименовывается в CPU, setup/bookkeeping не вычитаются.

## Численные gates до timing

| Область | Обязательный gate |
|---|---|
| Native, 1 owner | Median paired CPU delta ≤−3% и не менее 6/8 wins |
| Native, 32 owners | Median paired CPU delta ≤−3% и не менее 6/8 wins |
| Dense, 1 owner | Median paired CPU regression ≤+2% |
| Dense, 32 owners | Median paired CPU regression ≤+2% |
| Память каждой из четырёх cells | Candidate maximum peak WS и maximum peak pagefile ≤ соответствующий control maximum +1048576 байт |
| Все formal children | CPU ≥1 с, полная серия и строгая проверка actual receipts/source identity |
| Семантика и provenance | Все объявленные source/callback/numeric/FP/cleanup/ASan gates PASS |

При невыполнении любого gate кандидат REJECTED и восстанавливается только собственный production hunk; patch/raw results сохраняются. ARCHITECTURAL_ONLY или иного автоматического fallback нет. Повтор для поиска удобного результата не допускается без нового существенного основания и отдельного протокола.

При performance PASS production acceptance дополнительно требует fresh MSVC x86 сборку WolfSP/GAME/CGAME/UI с actual candidate src-tree, copied inputs/header и module hashes, bounded ENGINE/GAME graph smoke и collector/source-provenance closure. Архив четырёх модулей создаётся после публикации с действительным SOURCE_SHA, без original assets; неизвестные commit/archive hashes не угадываются.

Component gain относится только к declared warm workload. Полный активный SV tick, campaign/player lifecycle, r236 pose, dynamic call frequency, VM/Session/source-pose authority и клиентская интеграция остаются отдельными границами. E0007 Plan shortcut и E0014 footprint decision не пересматриваются. Автоматизация ACTIVE каждые 30 минут.
