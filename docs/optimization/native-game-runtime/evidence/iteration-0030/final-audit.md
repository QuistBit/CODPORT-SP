# E0032: итоговый независимый аудит

**REJECTED, production восстановлен.** Кандидат private FACE sampler не выполнил заранее объявленные native CPU/wins gates. Самостоятельно повторно проверены все 64 raw benchmark receipts, арифметика, порядок пар и оба memory gates; итог совпал с [решением](decision.json). Проверка выполнена pure-read, новых native jobs аудит не запускал.

## Измерения и решение

[Независимый пересчёт](independent-performance-audit.json), SHA256 `1f578fcad3b873681fe0844429f4ffde98a4b32a84746a9c85c91b171211a72b`, заново группирует raw control/candidate samples и вычисляет каждую пару как `100*(candidate/control−1)`. На cell приходится восемь пар (четыре AB и четыре BA); все 64 exit0/stderr-empty/typed receipts проверены frozen validator и связаны с manifest/build-ID и hashes двух CPU-quiet binaries. Samples не отбрасывались.

| Backend / owners | Median paired CPU delta | Wins | Gate |
|---|---:|---:|---|
| Native / 1 | −3,6977762803% | 5/8 | FAIL: требуется ≥6 wins |
| Native / 32 | −0,6536226931% | 5/8 | FAIL: требуется ≤−3% и ≥6 wins |
| Dense / 1 | −4,0056360709% | 5/8 | PASS: regression ≤+2% |
| Dense / 32 | −4,9638802890% | 8/8 | PASS: regression ≤+2% |

В каждой cell peak working set и peak pagefile candidate ниже control maximum; оба независимых gates ≤control+1MiB прошли. CPU minimum равен 1,5 с. Общий N32768 зафиксирован после единственного pilot из восьми child (minimum 1,515625 с) до formal; formal — 64 child, 2097152 queries. CPU — user+kernel прямого процесса, wall проверен отдельно. Setup/decode/prime/oracles/checksum/cleanup включены; elapsed subtraction отсутствует. Это VPS whole-child component experiment, не полный SV tick и не сопоставимость с оригинальной игрой.

Уменьшение requested ledger подтверждено [counted comparison](counter-comparison.json): на query убраны две allocation/free и 16504 allocation bytes, четыре explicit memcpy requests/17064 bytes и два GoalBuffers calls. Остальные заявленные guarded-pipeline counters совпали. Это не изолированная CPU атрибуция, physical memory traffic или достаточное основание принять кандидат при провале native gates. ARCHITECTURAL_ONLY fallback отсутствует.

## Source, тесты и provenance

Испытанный src-tree `53ac76c77863e305218eb77927a229fbf0c9f8b3` сохранён как [patch](tested-candidate.patch) и lossless [source snapshot](tested-candidate-sources.json). [Actual source audit](actual-source-audit.md) и [source proof](actual-source-proof.json) подтвердили точный reverse двух файлов, неизменные public admission/captures/оба callbacks/cleanup, общий исходный numeric span и закрытую private lifetime до первого внешнего Current/FS. Старые E30/E31 sources не редактировались. Private admission proof ограничен валидными живыми C objects/private bounds; это не сертификат через callback и не эквивалентность произвольного raw corruption.

Final-v2: шесть actual-source builds, 12 functional children × (12 inherited +30 public cases) =504 case executions, включая canonical×4, CPU-quiet×1 и ASan-quiet×1 каждой стороны; 24 tiny CLI children. Public full outputs/sentinels, callback counts и typed receipts проверены source/harness review. Численный span точен под объявленными pointer/exit substitutions и не вводит FP arithmetic. Directed-rounding/hostile-FPU runtime всей FACE композиции не заявляется.

Инициализированный owned names prefix и full owner0 snapshot проверяются явно; это не full32 Actor/Entity world equality. Case29 — raw payload teardown actual XAnimRetire/GenericFreeOwned leaves + header clear, затем fresh-world rebuild: не полный GenericRetire или entity delete/slot reuse. Receipts исправлены на29 same-world recoveries и1 fresh-world recovery; ошибочно подписанные первые controls сохранены как SUPERSEDED. Name/parent corruption выполняется при NativeAnim0 и не разрешает повреждение immutable native topology.

Финальный [collector](validation-summary.json) сохраняет 21 binary records, 15 actual dependency records, 55 generator manifests, 566 distinct compiler inputs, 195 lossless log records и readback всех 6 source chains (180 actual-body +6 private-helper +6 diagnostic-clone bindings; 24 typed layouts). Parent manifests имеют generation-only роль. Central15 suites/16 runs, 3214 typed protocol negatives,6 input-tamper checks/restore и18 CLI refusals прошли. Все10 final private contexts и7 contexts у7 superseded attempts удалены; original resource payload не публикуется. Наличие superseded failed attempts не скрыто и не подменено финальным PASS.

## Проверенное восстановление

Финальные `validation-summary.json` и `decision.json` совпадают: `REJECTED`, `production_changed=false`, `production_ready=false`, `production_speed_claim=false`, `restoration_verified=true`. [Restoration receipt](restoration.json), SHA256 `e0eb140f28d38bd5aeffe441c8f108f2c27eeb142b00a8d1605d83a7f0fb64a1`, дополнительно проверен независимыми pure reads. Production diff HEAD/index/worktree пуст, untracked production inputs отсутствуют. Оба restored raw файла побайтно равны prepatch CRLF snapshots и после единственной CRLF→LF нормализации равны HEAD и index blobs.

Принятый production src-tree остаётся прежним E0029/E0031 `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a`. Candidate input-manifest/source audits намеренно сохраняют историческую tested-candidate identity; это не принятая production версия. Finalizer читает доказательства/исходники и пишет только evidence metadata, source не восстанавливает самостоятельно. Новая full-module сборка, graph smoke и новый архив отклонённого кандидата не выпускались.

Новых source/collector blockers не найдено. Следующий шаг — другой обоснованный unresolved P1 механизм; этот private-sampler кандидат не повторять без существенных новых доказательств. Полная кампания, player/r236/source-pose authority и активный полный тик остаются за пределами приёмки.

## Публикационный preflight

Root проверил standard staged whitespace check с исключением ровно `tested-candidate.patch`. В строке8 этого byte-frozen unified diff находится штатная single-space пустая context line; для самого patch отдельно прошли `core.whitespace=-blank-at-eol` diff check и `git apply --check` на восстановленном control. Это scoped исключение для сохранения точных patch bytes/SHA, а не утверждение безусловного global default-check PASS; `.gitattributes` не менялся.

Scoped `.gitignore` rule `/docs/optimization/native-game-runtime/evidence/iteration-0030/*-logs/*.log` исключает из повторной публикации отдельные stdout/stderr, уже сохранённые losslessly в raw-log JSON. Оригинальные файлы логов не удалялись, указанные в receipts локальные пути остаются доступны. JSON, patch и frozen test sources при этой подготовке не менялись.
