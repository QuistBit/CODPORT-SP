# Следующий шаг: sampled attribution того же SETANIM Invoke/Core

Конечная задача **NGR-0106** для следующей итерации: добавить **только в component fixture** редкое exclusive wall profiling actual Invoke/Transaction/Core и отделить capture, private-range и SET journal work. NGR-0105 завершена приёмкой E0015 component baseline. Производственный кандидат в profiling этап не входит. Исходная семантическая карта и ограничения — [setanim-transaction-boundaries](setanim-transaction-boundaries.md); использовать только финальную исправленную E0015 fixture, а не [SUPERSEDED_FIXTURE](superseded-fixture.json).

[Final validation](validation-summary.json) — PASS: canonical 193 cases ×4, quiet, ASan, central 15 suites/16 runs и 36 quiet processes с 5 040 000 operations. Минимальный process CPU — 2,25 с. [Baseline](baseline.json) и [подтверждённые counter formulas](counter-formulas.json) относятся к прежнему finite component seam; production не изменён, full tick и ускорение не заявлены. Это исходная база, не результат нового profiling опыта. Первый следующий запуск читает persistent STATE и pins принятый E0015 commit/source/tree, final C/runner/helper/dependency/binary/resource manifests.

## Реализация ограничена уже существующим replay

Сохранить original ATR 2078, пять exact-resource clips, target1691, branch1614, same-tick 1/32 owners и modes ordinary/specialized/dense. Ordinary/clock/resource/frame/controller authority остаётся fixture; mounted/detached/advance/source-owned VM/Session и note delivery не добавляются. Core, весь XAnim и actual records/clone-storage не подменяются. Существующие CLI и baseline receipts сохраняются; profile имеет отдельный явно выбранный driver/режим и receipt.

Три build configurations на одном исходнике/toolchain:

- **Counted:** прежние operation counters, без новых таймеров.
- **Quiet:** прежние counters и новые profile hooks полностью отключены.
- **Profiled:** operation counters выключены, редкие profile hooks включены. В nonsampled call нет QPC, наблюдательных allocations, записи histogram либо stack profile frames; остаётся только проверка, выбран ли текущий call.

Не измерять каждый malloc/memcpy новым таймером. Ввести следующие достаточные области:

| Категория | Exact boundary |
|---|---|
| `goal_buffers` | Actual ActorGoalBuffers; exclusive время помимо вложенного private predicate. |
| `private_ranges` | Actual ActorGenericPrivate, включая вызовы controlled storage leaf. Нулевой размер в leaf по-прежнему немедленно возвращает0. |
| `capture_request` | Actual Core:421: owner/stage initialization и request malloc/copy, с точным сохранением исполненных statements. |
| `capture_actor_entity` | Actual Core:425–426: две malloc и полные actor/entity memcpy. |
| `journal_stage` | Actual ActorXAnimStageCommand; отдельно от остатка mutator. |
| `commit` | Actual PublishCommand либо FinishSpecialized, включая validation/projection/apply; эти разные работы не объявляются одинаковыми. |
| `current` | Два настоящих callback sites Core:427 и520. |
| `other` | Остаток полного sampled Invoke. Dense mutator, clone, lease, preparation и cleanup остаются здесь, пока данные не обоснуют дальнейшее деление. |

Участки capture задаются insertion anchors в generated fixture, а остальные — прозрачными wrappers. После удаления profile hooks/observer renaming generated production body обязан точно совпасть с исходным body. Все calls, порядок, return/goto, scope guards и FP environment сохраняются. Ранний goto/unwind не оставляет открытый profile frame; functional проверяет как successful sample, так и sampled callback refusal/reset. Не добавлять новый foreign callback после commit.

## Выборка и exclusive accounting

Начальный период **127**: он взаимно прост с32. При round-robin owners период64 постоянно выбирал бы одного actor в процессе. Выбирать `i % 127 == offset`, менять offset между повторами, например `(17 * round) % 127`. Выборка начинается после прежнего per-owner prefill/import. N для каждой ячейки округлить до кратного `127 * actors`, тогда samples=N/127 и каждый owner получает N/(127*actors) samples на процесс. Сохранить per-owner counts, первый/последний selected ordinal и выбранный offset/period.

Подтверждённый baseline использовал N=200000 для обоих native modes и20000 для dense при обоих owner counts. Первые округлённые N для нового protocol: native/1=200025, native/32=203200, dense/1=20066, dense/32=20320. Это сохраняет примерно прежнюю нагрузку, полное owner coverage и 2-секундный порядок process CPU; quiet pilot проверяет actual duration после появления hooks, не выводит её только из арифметики.

Один stack/counter owner на том же потоке. Для каждого sampled Invoke публиковать total и непересекающиеся category ticks; сумма exclusive ticks должна в точности равняться total выбранного accounting interval. Timer/stack bookkeeping относится к отдельному указанному приборному overhead либо `other`, не теряется и не вычитается дважды. Stack depth после каждого sample равен0; timestamps monotonic. QPC frequency и raw integer ticks сохраняются, перевод в мкс выполняет анализатор. Это **instrumented wall duration**, не CPU.

Новый единственный `SETANIM_PROFILE` receipt содержит enabled/configuration, period/offset, sample/owner counts, categories/raw ticks/total, invariant status и profiling build identity. Quiet выдаёт disabled/zero receipt либо явно не имеет profiling receipt; driver обязан различать эти случаи и не принимать profiled binary за quiet только из-за нулевых SACounters. Existing SETANIM_BENCHMARK/COUNTERS/REALLOC остаются точными typed gates и независимым checksum oracle.

## Протокол проверки и приборный CPU gate

1. Counted/quiet/profiled functional 193 cases и ASan проходят; добавить только необходимые finite profiler-balance/disabled-observation cases, не расширять gameplay scope. Сверить exact extracted bodies, все dependency/header hashes, source HEAD + tracked diff + новые untracked fixture hashes, generated fragments, compile flags/toolchain и binaries. Root strict manifests обязательны; одного HEAD недостаточно.
2. Counted pilot подтверждает прежние branch/goal/lease/import/journal/pool/dense counts. В quiet/profiled SACounters и REALLOC нулевые. Sampled success paths имеют прежние 3 GoalBuffers, 2 GoalLease, 2 current и 10 GenericPrivate entries на выбранный query в данном controlled-storage seam. Последние не означают весь ENGINE storage chain.
3. До основной серии выбрать одинаковое N для пары каждой ячейки, кратное period×actors; quiet pilot должен дать не менее **1 с process CPU** и не менее одного sample каждого owner в одном profiled процессе. Затем N/period/offset policy зафиксировать. Декодирование исходных files, prefill и final cleanup входят в child CPU; PK3 hashing/extraction остаются снаружи.
4. В каждой из шести ячеек выполнить **8 paired quiet/profiled processes**, чередуя A/B и B/A. Это измерение приборной нагрузки, не control/candidate оптимизация. Сохранить process CPU, wall, peak memory, commands, raw outputs и checksum equality; периоды/offsets и source configuration отражаются в receipts. Запускать serial после всех сборок, без параллельной нагрузки от автоматизации.
5. Заранее установленный overhead gate: median paired `(CPU_profiled / CPU_quiet - 1)` не более **+5% в каждой ячейке**. Gate не вычитает оценку QPC из времени и не превращает wall spans в CPU. Если gate не пройден либо attribution нестабилен, не выбирать production candidate по этим долям: один ограниченный retry с более редким coprime sampling (например251) и новым N допустим; повторный отказ завершает опыт сохранённым INCONCLUSIVE/overhead blocker.

Результат — воспроизводимая таблица instrumented exclusive wall долей/длительностей с sample coverage и paired whole-child CPU overhead. Нельзя складывать вложенные категории, приписывать CPU по allocation count либо сравнивать обычный и dense workload как ускорение одного поведения. Различие occupancy 1/32 и отказавшие gates остаются видимыми.

## Условие следующего production experiment

Выбирать только устойчиво крупнейшую измеренную категорию при прошедшем instrumentation gate, с её actual source/lifetime proof. Возможное объединение **трёх capture allocations в одну** остаётся гипотезой: borrowed request, полный actor и полный entity snapshot, оба callback fence, lease/revision/map/input checks и unwind должны сохраниться. Уменьшение malloc count само по себе не доказывает полезный CPU эффект.

Не повторять отклонённый E0003 zero/snapshot подход, не сокращать snapshots и не убирать проверки ради допуска. Existing sparse SET/journal/projection не реконструируются заново. Приоритет может перейти к private-range boundary либо journal/commit только по фактическим результатам нового опыта. Никакого production patch до этого доказательства; полный GAME tick/кампания этим profiling не принимаются.
