# E0023 — критерии private ExactCurrent Scope experiment

Итерация 0021, NGR-0113. Parent `36eb7831fc845e111321b05988885ad3c3e92788`, control src-tree `962e362c161c4392f6a2e8e661cfd87c64a3b680`. Эти критерии закреплены до производственного patch и timing. Основание — принятое E0022 source evidence и [конкретный план private Scope](../iteration-0020/native-pipeline-profile-boundaries.md). Производственный кандидат пока не принят.

## Проверяемое изменение

Один private factor в `stance-vm.inc`: выделить validated body известного Current и устранить только два callback-free повтора чистого Scope на пути `R243StanceExactCallCurrent`. Raw `r243_stance_current` сохраняет имя, function-pointer identity и исходный входной Scope. Все проверки после внешних callbacks, порядок prechecks, request-by-value, checking/cancelled, membership-before-dereference и direct RawCurrent вызовы сохраняются. Новых ABI, структур, flags, долгоживущего checked capability или pointer cache через callback не вводить.

До patch проверить pure dependency graph, возможные writers, отсутствие внешнего кода между повторами и срок жизни borrowed state. E0022 raw QPC не является обещанной CPU экономией. Source, control/candidate binaries, compiler flags/dependencies, generated fragments, commands, build IDs и оригинальные resource hashes фиксируются отдельно. Control собирается и сохраняется до изменения source, нельзя пересобрать обе стороны из candidate checkout и объявить их A/B.

## Обязательная семантика

Exact semantic/source/callback/ASan checks должны пройти на обеих VM до performance acceptance. Actual normal Session API выдаёт живые Task/Frame/call identities. Проверяются одинаковые callback order/count/typed arguments/results/errors, accepted/allowed, final full Actor/Sentient/Entity, Task0, query timestamps, wait0.05 resume и cleanup.

Нужны отказы при NULL/wrong request, неверном callback/opaque nonce, changed request bytes, busy/checking/cancelled, реальной callback reentry, owner generation/slot reuse, map/resource/time changes и Task/Frame retirement. Недопустимы новые callbacks на invalid admission и пропуск проверки после существующего callback. Поздний Session отказ после полного GAME setter commit может сохранять mask, outward reply/script continuation должны отказывать по прежнему контракту. Нельзя требовать выдуманного rollback уже committed side effect.

Сопоставить затронутые cases с R43–R57, не объявляя весь исторический каталог пройденным по reduced-model tests. Actual22 caller,336 GAME,8-cell benchmark и применимые central/resource-dependency regressions сохраняются. Оригинальные GSC, master, Pathfinder, protected ENGINE/client/shared interfaces не меняются.

## Сопоставимые измерения

Performance использует actual E0021 **CPU-quiet** workload на восьми отдельных cells: legacy/stack × read/setter × 1/32 actors. N фиксирован на 65536 native operations на child, script-owned references,64 calls/batch,wait0.05 и normal advances по 50 мс. ScriptBytes, resource inputs, начальные состояния, бюджеты, аргументы и compiler configuration сопоставимы; стороны отличаются только проверяемым production diff и необходимыми явно описанными test adaptations.

В каждой cell выполнить 8 пар, чередуя A/B и B/A, всего 128 children. Каждый child обязан иметь CPU≥1 с. Собственные compilation/suites завершаются до timing, workload не меняется внутри серии, не удалять выбросы и не выбирать дополнительные повторы по желаемому знаку результата. Отдельно сохранять process user+kernel CPU, wall, peak working set/pagefile и весь разброс.

Для пары CPU delta равна `(candidate_cpu / control_cpu - 1) × 100%`. Медиана считается по восьми парным delta каждой cell, не по отношению независимых медиан CPU. Победа означает `candidate_cpu < control_cpu`; равенство не считается победой.

| Gate | Требование к каждой соответствующей cell |
|---|---|
|4 production stack cells | Median paired CPU delta≤−3% **и** не менее 6/8 wins в каждой read/setter×1/32 cell |
|4 legacy cells | Median paired CPU regression≤+2% в каждой read/setter×1/32 cell |
| Все 8 cells, память | Maximum candidate peak working set≤maximum control peak working set+1 MiB на cell |
| Все children | CPU≥1 с каждого child |
| Correctness | Exact semantic/source/callback/ASan checks PASS |

Для memory gate сравниваются максимумы peak working set восьми child runs каждой стороны в одной cell.1 MiB равен 1048576 байт; это не gate по медиане памяти и не сумма peaks разных процессов. Все численные условия применяются включительно и независимо для каждой cell.

## E0022 profiler compatibility

E0022 wrapper entry receipt21/18 не охватит private direct-helper path после factor. Его нельзя молча переиспользовать или считать уменьшение call count ускорением. Если нужна совместимость, допустим только явно объявленный logical-Current remap к helper с новым source/protocol proof и одинаковой логической границей. Такой remap проверяет наблюдаемость, не заменяет E0021 CPU-quiet A/B и не ослабляет callback/authority checks.

## Решение

При провале любого обязательного semantic/source/callback/ASan или численного gate — REJECT и восстановление только собственного production hunk. Patch, все raw reports, причина отказа и проверка восстановления сохраняются. Для этого microcandidate нет fallback STRUCTURAL_ONLY/ARCHITECTURAL_ONLY и нет принятия по одному source proof или raw QPC.

Если все gates пройдены, перед окончательной production приёмкой и публикацией выполнить полную доступную MSVC x86 сборку четырёх модулей и существующий bounded graph smoke. Для принятого production изменения подготовить архив с фактическим опубликованным SOURCE_SHA, module hashes, configuration, +set и manual gameplay checks, без коммерческих ресурсов. При отклонении нового production module build/archive не требуется. Bounded smoke и component A/B не принимают полный campaign, активный SV тик, FPS или original performance equivalence.
