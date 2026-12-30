# E0017: OTHER detail boundaries

Read-only review для parent `1ad5181d8f8511264dd43e6b1f1631aa2fe48616` и [согласованного NGR-0107](../iteration-0014/next-other-attribution.md). Reviewer не меняет production/implementation и не запускает сборки/timing. Проверены producer/header/runner и root paired driver. Первоначальный static review пропустил compile-path defect basic-only macro, впоследствии найденный и исправленный root; точная коррекция и limits указаны ниже. Runtime/provenance/performance verdict публикует root отдельно; source review не означает пройденной компиляции всех configs или measurement gates.

## Сохраняемый scope и partition

Тот же actual typed Invoke/Transaction/Core, original ATR2078/five clips, target1691, same-tick ordinary/specialized×1/32 owners. Authority и source broker leaves остаются fixtures. Не подтверждаются полный VM/Session/controller source owner, mounted/detached/advance, note delivery, campaign либо full server tick. Existing193 cases и E0016 top-level profiler остаются regression control; production optimization в этот шаг не входит.

Прежние восемь top-level категорий сохраняются. Дополнительные detail — entry_dispatch, fence_guards, mg_prepare, mg_row_guard, ordinary_closure, cleanup, bookkeeping, residual — образуют точный integer partition **только** top-level other. Вложенное время goal/private/capture/journal/commit/current не начисляется detail. Core residual scope временно приостанавливает entry_dispatch: незамеченная работа внутри Core не становится entry временем. Все явно отмеченные переходы таймера относятся к bookkeeping detail, независимо от active source phase.

Bookkeeping — часть instrumented wall other, не полная цена профайлера. Из него нельзя вычислять либо вычитать GAME CPU/«чистое GAME время». Непомеченные compiler/clock call edges могут остаться в соседнем интервале. Whole-child Windows CPU/wall/memory измеряются отдельно.

## Ожидаемые normal receipts

Присланная implementer схема предусматривает на successful sample: entry_dispatch1, fence_guards2, mg_prepare1, mg_row_guard1, ordinary_closure1 для ordinary/0 для specialized, cleanup1, residual1. Root entry_dispatch начинает sample без дополнительного physical clock transition. Detail bookkeeping transition count —54 ordinary/52 specialized.

Прежние native top entry counts дают80 QPC/sample. Дополнительные physical scopes — все detail entries **кроме** root entry_dispatch и bookkeeping:7 ordinary/6 specialized. Ожидаемая формула — `qpc_reads = 4 × (sum(top_entries) + sum(physical_detail_entries))`, то есть108/104 на successful ordinary/specialized sample. Это проверяется по actual source, не принимается лишь по self-report. Каждый physical transition имеет отдельный bookkeeping interval; дополнительно `qpc_reads = 2 × detail_bookkeeping_entries`.

Period127 coprime32, N округляется до period×owners, offset меняется между повторами. Driver независимо определяет samples, per-owner counts, first/last ordinals, exact types и workload/checksum. Disabled detail и nonsampled calls не делают QPC/detail histogram/depth writes; counted/quiet конфигурации и basic top profiler отделяются явно.

## Gate и допустимый вывод

Восемь A/B/B/A quiet/detail-profiled пар в четырёх native cells; достаточная длительность quiet CPU и median overhead≤+5% **каждой** cell применяются заново. Largest считается среди всех detail, включая bookkeeping/residual; source phase нельзя объявить крупнейшей после скрытого исключения этих двух полей. Stability threshold —≥6/8 в соответствующей cell. Если source cost proof отсутствует, результат не разрешает malloc/MG/closure candidate и не запускает бесконечное уточнение по умолчанию.

Exact body/anchor/reverse proofs, compile flags/build identity, dependency/binary/source/resource manifests обязательны; публичные/общие interfaces и GAME logic не изменяются. Final accepted либо inconclusive decision зависит от root результатов, а не от структурных loop/allocation counts.

## Проверка actual implementation

Проверены [header accounting](../../../../../tools/tests/actor_setanim_profile.h), [C fixture](../../../../../tools/tests/actor_setanim_transaction_test.c), [generator](../../../../../tools/tests/run_actor_setanim_transaction_test.py) и [paired driver](../../../../../tools/tests/profile_actor_setanim_transaction.py). Изменения остаются в испытательном стенде; actual GAME source не меняется.

`SADetailCharge` начисляет elapsed delta одной top category и лишь при `top==OTHER` — текущему detail stack owner. Поэтому top current/capture/journal/commit/goal/private intervals не дублируются в деталях. Отдельный `SADetailBookkeeping` одновременно обновляет прежние top OTHER/bookkeeping и только detail bookkeeping; active fence/MG scope не получает эти явно отмеченные интервалы. Он вызывается напрямую и после final RootClose/active=0, поэтому последняя пара timestamps не теряется.

Root Begin устанавливает ENTRY depth1 без дополнительного QPC. Прозрачный Core wrapper добавляет RESIDUAL depth2 на всё исполнение actual Core; внутренние source scopes дают detail depth3. После Core возвращается ENTRY. Это отделяет Invoke/idle wrapper от Core, включая Core eligibility/uncategorized mutator work. Два fence scopes охватывают оба lease/полные guards, но прежние capture/current top spans остаются исключёнными. MG prepare и весь50-row loop имеют разные scopes; ordinary closure обёрнута до Publish, specialized Finish остаётся в top commit.

Generator сохраняет прежний порядок short-circuit/goto. На lease/actor-entity allocation/current/header отказах первый fence закрывается до `goto done`; actor/entity OOM сначала закрывает прежний top capture. MG prepare отказ также закрывается до jump. Единственный unbraced MG-row `if (...) goto done` преобразован в явный brace block с Leave и тем же jump; без braces семантика могла бы измениться, но actual anchor восстанавливается точно. Cleanup span входит в done и закрывается перед прежним return, затем Core wrapper закрывает RESIDUAL. Request malloc early return не проходит done и по-прежнему закрывает top request через SAP_RETURN; Core residual закрывается при любом возвращённом результате. Изменённый Reset не обнуляет отдельный profiler stack owner.

Макросы detail сначала проверяют profile.active; nonsample не вызывает clock helper и не пишет detail stack/ticks/histogram. При disabled detail они no-op; basic E0016 top profiling остаётся отдельной поддерживаемой конфигурацией. Configure/receipt metadata обнуляются и печатаются вне hot loop. Normal schema даёт108/104 clocks/sample и54/52 bookkeeping entries; CHECK проверяет не только глобальную сумму, но и per-sample other delta. Selected functional tests отдельно проверяют per-owner detail entries, callback1 refusal, callback2 Reset и побайтовую неизменность detail state на nonsampled refusal. Reviewer не выдаёт эти просмотренные assertions за самостоятельно запущенные tests.

Exact reverse transforms применяются в обратном порядке: сначала detail anchors, затем capture/current hooks. Проверяются anchor counts и полное равенство исходному Core через explicit ValueError, сохраняющее действие с Python `-O`. Manifest сохраняет28 body proofs +1 Goal wrapper reverse, source/generated/stripped hashes, все anchors, detail/timing/profile/ASan booleans, фактические compile flags/compiler/hash и build identity. Source/dependency/binary/resource collector всё равно обязателен; receipt build ID связывается с соответствующим generator manifest и бинарным SHA.

`--detail` driver выбирает только четыре native cells; legacy default шести cells не меняется. Он проверяет exact typed detail schema, identity/configuration, owner/ordinal coverage, phase entries, parent frequency/QPC/other/bookkeeping linkage, both integer partitions, extra28/24 clocks и depth3. Quiet detail receipt обязан быть disabled/zero. N округляется вверх до period×actors, odd/coprime32 period и rotating offset сохраняются.

Driver gate median CPU≤+5% применяется к каждой cell, stability largest учитывает все detail, включая bookkeeping/residual. `eligible_source_cells` выдаётся только после обоих общих gates; source evidence требует largest source phase≥6/8 в соответствующей cell. Pilot не принимает attribution. Успешное завершение измерительного протокола может дать NO_CANDIDATE_COST_PROOF либо INCONCLUSIVE: это не ускорение и не разрешение production patch. QPC detail fractions и CPU overhead публикуются раздельно, без correction.

## Коррекция basic-only compile path

Root five-config build обнаружил материальный дефект fallback macros для enabled top profiler без detail: `SAP_CHARGE(category,ticks)` и `SAP_BOOKKEEP(ticks)` содержали member token `.ticks`. C preprocessor заменял также этот token фактическим аргументом, получались обращения вроде `.before`/`.now` вместо массива ticks. Detailed dev path использовал функции SADetailCharge/SADetailBookkeeping и поэтому компилировался; counted/quiet не расширяли эти timing macros. Их PASS не подтверждал basic-only compile path.

Root изменил **только** имена двух formal macro parameters на `delta`. Повторный read-only просмотр подтверждает, что `.ticks` теперь остаётся именем member, а unsigned delta expressions подставляются лишь в арифметические operands. В имеющихся calls это чистые timestamp differences без side effects; повтор operand в двух bookkeeping accumulators не меняет вычисляемые значения. Header reviewer не редактировал.

[SUPERSEDED_FIXTURE_COMPILE](superseded-compile.json) сохраняет failed report и actual compiler diagnostics. Ранние canonical4/quiet1 не используются для приёмки финального header/source identity; две private contexts удалены. Все пять configs/checks пересобираются root в ignored `build/native-game-runtime/iteration-0015/final/`, timings до этой коррекции не принимались. Production не изменён. Эта ошибка подчёркивает предел данного аудита: static accounting/source proof не заменяет выполнение каждого compile configuration.
