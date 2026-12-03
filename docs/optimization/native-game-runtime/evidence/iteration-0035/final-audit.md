# E0037: independent final audit

PASS для ограниченного baseline существующих CW/CAR/Mask checks. [Independent readback](independent-final-readback.json) выполнен после завершения timing quiet, без native/compiler jobs, sampling, input mutations или копирования коммерческих ресурсов. Production src tree остаётся `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a`, parent `7eea153f6da40a9f8c7814768ab14178475874c7`, собственная ветка `optimization/native-game-runtime`. `git diff HEAD -- src` и untracked src пусты; все защищённые клиентские/renderer/Pathfinder исходники внутри src неизменны. Историческое состояние refs master не реконструировалось этим helper; операций с refs/merge/rebase он не выполняет.

## Сохранение и source binding

Повторно разжаты все514 raw records/chunks из5 bounded JSON containers: суммарно11,494,185 исходных bytes, точные length/SHA и полное равенство фактическим raw files. Каждый chunk использован ровно один раз; ordinal/offset непрерывны, неподтверждённых записей нет. SHA256 [raw index](packed/raw-index.json): `4728dc1f46262f34df929e9db74caa0c2a2b39776952630f822270e69f8de793`, совпадает с pin в [collection verdict](packed/collection-verdict.json). Ещё10 opaque outputs удерживаются только hash/length pins; их содержимое не выдаётся за lossless raw payload. SDK/GAME binary payloads и оригинальные PK3/weapon bytes не распаковывались в доказательства.

Обе принимаемые standalone сборки build-v3 проверены по текущим source/fragment/support/header/tool/runtime/OBJ/EXE/MAP pins и точным compile/link commands. В каждой1 actual compiler capture,172 input-context rows,144 unique paths и24 static owned-import/data/Python input paths. Whole CW/CAR headers, actual Mask3parts1798B и exact Q_islower/Q_stricmpn2bodies559B связаны с реальными required Includes. Никакой GAME compilation или GAME initialization не принимается. Существующий actual E0035 PDB используется только как x86 type/field-offset corroboration: cwDef19440B, Mask snapshot19456B, receipt19300B; independent native parser отдельно требует source-derived sizes/offsets.

Current frozen C: `8d3f9ac071d4c632465bc23ece86fde7030d619f6ca79f1d25db149e130fcf23`; runner: `be1ed4f89916cb9a27356b7deba676ec81f5e482bb4e856aa1467188fbe39bd8`. Подробности closure и допущенного slot17 test binding в [source boundary](source-boundary.md), [source pins](source-pins.json) и [harness audit](harness-source-audit.md). Это не entity/health/Actor lease и не warm GAME authority.

## Функциональное покрытие

Независимый parser повторно проверил все42 canonical native stdout: ровно3 ordered records, exact key/type sets, build/configuration,48-row/43-family source/name/hash facts, x86 layout, фактические argv, stderr/exit/timeout и raw report SHA. Native results сравнены с reports; исходный runner validator не является единственным oracle этой проверки.

| Конфигурация | Принятые children | Различные байты последнего cwDef | Selected row cases | State cases | Recovery pairs |
| --- | ---: | ---: | ---: | ---: | ---: |
| plain | 4 | 19440 | 576 | 72 | 20088 |
| ASan | 38 | 19440 | 5472 | 684 | 25596 |

Plain ranges —4×4860; ASan —37×512+496. Union в каждой конфигурации точно[0,19440), без пропусков или перекрытия. Разное число повторений selected/state cases сохранено, не представлено как identical child matrix. Для каждого byte fault проверены refusal обеих уже primed compare leaves и успешная recovery pair после восстановления. Raw pointer faults не передаются fallback parser/build. CAR root-only refusal/Mask root acceptance и игнорирование valid flag прямым CacheMatches leaf сохранены.

Во всех92 reports по actual steps насчитаны4 compile и3 link attempts,88 native attempts плюс4 expected native CLI refusals=92 native processes. Принимаются только2 final compile/link builds. Сохранены3 неуспешных report: первоначальный omitted Q_stricmpn link, UTF-8 character/byte extraction compile и ASan4860-byte child timeout. Последний был reaped после60 секунд и не получает частичного покрытия. Уменьшение batch size объявлено заранее в [functional batching protocol](functional-batches-v2.json), без увеличения native watchdog и без смены production/harness bodies. Отдельный успешный one-byte diagnostic probe также исключён из canonical42.

## Измерения двух существующих путей

Независимо проверены32 свежих formal children:8 plain/ASan pairs на route, порядок AB затем BA чередуется, discarded rows0. Common N каждой пары закреплён до серии: CAR5248, Mask5760. Все checksum/source/input gates соблюдены; минимальный scoped thread CPU0.359375s выше protocol floor0.25s. Source/build/parameters frozen до formal, post-input pins неизменны. Сравнение остаётся coupled configuration baseline: plain GL/LTCG против ASan без LTO; это не изолированный sanitizer factor и не production candidate.

| Existing predicate | Median scoped CPU, plain µs/check | Median scoped CPU, ASan µs/check | Median scoped wall, plain µs/check | Median scoped wall, ASan µs/check | Median paired CPU ratio ASan/plain |
| --- | ---: | ---: | ---: | ---: | ---: |
| CAR_CacheMatches | 74.433117 | 3528.129764 | 73.063081 | 3573.838729 | 48.030833× |
| Cod1WeaponMaskCurrent | 70.529514 | 3774.685330 | 71.857639 | 3912.837266 | 53.519231× |

Ratio of cell CPU medians для CAR47.4× отличается от median paired ratio48.030833×; эти методики не смешаны. Для Mask оба дают53.519231×. Source extent933120 definition bytes/check остаётся logical requested input, не измеренным memory traffic.

Whole-child CPU/wall и обе peak-memory метрики пересчитаны отдельно из actual process records. Median whole-child CPU: CAR plain0.53125s/ASan18.8125s; Mask plain0.5546875s/ASan22.046875s. Maximum working set: CAR plain10,211,328B/ASan22,044,672B; Mask plain10,211,328B/ASan22,040,576B. Maximum pagefile usage: CAR plain7,344,128B/ASan296,292,352B; Mask plain7,348,224B/ASan296,292,352B. Это peak всего child, включая setup/runtime; не allocation delta одного predicate. Все per-child значения, spread, medians и pairs доступны в readback JSON.

## Inputs и refusal protocol

Все88 фактических private-resource contexts удалены; для каждого проверены48 member names/lengths/CRC/SHA, exact pak0 hash, lowercase actual VFS names против original ZIP spellings, private-list metadata и равенство peer resource-inputs.json. Canonical metadata scan охватывает16 исходных PK3 и подтверждает, что все48 selected members находятся в pak0. Оригинальные payloads в публикацию не включены.

[Protocol raw records](packed/raw-index.json) подтверждают51 distinct typed-wire refusals,8 input tamper/restoration checks,1 wrong-private-pak0 preflight refusal и4 actual CLI exit2/empty stdout+stderr. Все8 файлов восстановлены byte-exact. Wrong-bank test не менял установленную игру и не выдал assets. Independent audit не повторял эти native CLI children и не выполнял собственных input mutations.

## Практические пределы

Baseline даёт измеренную стоимость конкретного успешного48-row check на этом VPS и достаточную finite byte-regression базу. Он не устанавливает число таких вызовов в полном графе/тике, точную причину всех ASan задержек, численное соответствие оригиналу или ускорение production. Full E0035 ASan graph/equivalence, campaign и2ms full-tick acceptance остаются незавершёнными. Revision-only cache, ослабление same-revision corruption guards или перенос certificates через FS/service callbacks не приняты. Следующий candidate требует отдельно доказанного callback-free interval, writer/lifetime границ и собственного performance/correctness protocol.

Independent readback SHA256: `2839c05b937d6cd5a7e59af00d64a5ca3decce132036f07199601e01c03c9fa6`; embedded pure-helper source SHA256 `6379027a89166d2f27edf8b3b9f452a94b38fb85bb4082d10341fa7694a7a21b`. Первый запуск helper прошёл; source/measurement records не исправлялись для получения PASS.
