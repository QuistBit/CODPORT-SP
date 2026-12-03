# E0024 — критерии state-only Look YAW_LIMITS baseline

Итерация 0022, NGR-0201. Parent `01b285ac34c17784d1d95193b9196d63ff87a5ad`, принятый src-tree `eae7fc69f713d46159eed88441b5c9c26d36d975`. Критерии закрепляются до измерений. Это baseline одной production revision, без нового кандидата и speed claim. Основание — [bounded P2 source plan](../iteration-0021/exact-current-boundaries.md).

## Конечная область

Исполнить actual Core/ActorLookApply и целый MSVC-x86 Look arithmetic header на полных GAME layouts и original ATR2078. Единственный исходный маршрут — native-on, warm, same-tick, unmounted `GSC_ACTOR_LOOK_YAW_LIMITS` на 1/32 owners. Старт допустим с valid ready0 Look state. Initial tree/catalog construction и priming отделяются от steady semantics и явно учитываются в границе измерения.

Нужно независимо доказать `native_enabled=1` и фактическую dense branch. Нельзя добиваться Clone выключением native mode или fixture-only dense switch. Existing E0015 Core replay — scaffold, а не уже пройденный exact LookApply тест. Full Look VM/Session/source-broker authority, active Look Step/pose provider, Face/MG/advance/notetrack и полный GAME tick за пределами первого state-only replay. Controlled admission/resource/current leaves отмечаются явно.

## Семантические gates

Проверить typed request, actual layouts/source и независимо ожидаемый 64-byte Look result. Все 2078 node/notify/name cells и не относящееся к Look состояние должны оставаться побитово прежними. Node command count для выбранного state-only метода должен быть нулём по фактическому result. Полный Actor/Entity/owner/revision контракт проверяется в его объявленных границах, pointer/ASLR исключения допускаются только как конкретно описанная cross-process нормализация при полном per-run oracle.

Обязательны callback1/2 success/refusal, reset/lease/generation/revision/source guard cases, отсутствие частичной публикации при отказе и корректный cleanup. Нативный owner после dense revision change может потребовать import/reconciliation. Это наблюдение проверяется отдельно, а не скрывается под pool hit. Общие clocks/events/ownership regression suites сохраняются в применимом scope.

Canonical/quiet/ASan должны пройти до CPU baseline. Whole production Core/LookApply/header bodies, generated fragments, compiler Sources/Includes/flags/commands, embedded configuration/build IDs и binary hashes связываются source proof. Observer facades не заменяют mutator, guards или arithmetic. Quiet и counted companion исполняют одинаковый production workload при явно описанном исключении наблюдателей.

## Counted companion

На 1/32 owners собрать отдельные наблюдения clone calls и pool hits/misses, actual allocations, explicit copy bytes, dense validation rows, semantic state hashes, callback/owner/revision events и последующий import. Указать, какие struct assignments и compiler copies не входят в explicit copy counter. Pool hit не означает отсутствие Clone work, allocations или последующего import. Byte/node totals не заменяют CPU attribution.

Нужны exact typed result/config/build-ID/owner-count/iteration receipts, ожидаемые semantic hashes и проверка private cleanup. Original resources извлекаются приватно, в Git публикуются только metadata/hashes/results. Начальная подготовка дерева не подмешивается в описание steady hit без явного scope.

## CPU baseline

Сначала выбрать fixed N отдельным pilot на обеих cells, 1 и 32 owners. Каждый quiet child должен иметь CPU≥1 с. Если интервал слишком мал, сохранить неудачную calibration и до formal series выбрать новый больший N отдельным pilot. N не меняется внутри formal series и не выбирается по желаемому соотношению cells.

Затем выполнить 6 quiet repeats каждой cell, всего 12 последовательных child processes. Порядок 1/32 owners чередуется прямой/обратный. Собственные compilation/suites завершаются до timing. Сохраняются process user+kernel CPU, отдельные wall time, peak working set/pagefile, диапазоны и медианы. Не вычитать setup или reference timing скрытым образом и не удалять выбросы.

Граница whole-child либо отдельного измеряемого интервала объявляется до серии. Construction/catalog parse/priming, request formation, production loop, final oracle и cleanup перечисляются явно. Quiet не должен скрывать стоимость per-iteration test checks. Это две нагрузки одной revision, а не A/B нового кандидата, их отношение не является ускорением или доказательством полного масштабирования.

## Решение и следующий gate

Принять конечный baseline только после semantic/ASan/source/provenance/count/quiet-repeat/private-cleanup gates PASS. При ограниченном или недоступном маршруте сохранить exact refused stage и причину, не ослаблять admission ради допуска. Производственного изменения в E0024 не предполагается, принятая E0023 сборка и архив остаются применимы при том же source tree, новое module build/archive без source change не требуется.

Direct whitelist `ActorLookApply` не предлагается. Сегодня Apply может записать live 64 bytes до final fence и изменить rollback при direct path. Только измеренная стоимость и отдельный private 64 staging/writer/lifetime/commit/rollback proof могут обосновать следующий production candidate с собственными численными gates. Public Look ABI, shared arithmetic/kernel headers, client DObj/camera, renderer, simulation50ms и original GSC не меняются. Full tick/campaign/FPS/original-equivalence claim отсутствуют.
