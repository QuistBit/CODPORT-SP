# E0019: actual GAME stance query boundaries

Read-only semantic audit для NGR-0109, parent `09582351ab08d266b63a3adb99fbc704adb8229f`, production src-tree `962e362c161c4392f6a2e8e661cfd87c64a3b680`. Выполняется [согласованный конечный план](../iteration-0016/next-stance-replay.md). Production candidate, source edit, сборки и timing в review не входят. Приоритет обоснован историческим [normal-input profile](../../../evidence/native-actor-runtime/stage-6/cost/normal-input/README.md):598 calls,0.360 ms inclusive/0.256 ms native-body на выбранный тик; это не текущий VPS baseline.

## Production seam и lifetime

Целиком [g_cod1_r243_stance.inc](../../../../../src/game/gsc_host/g_cod1_r243_stance.inc) содержит actual Private/Lease/Validate/Scope/Fence/PathMask/Query/Host. Parent SHA-256 `2ddfbd0554cd75f8727f67150f99121a8e6e0b09731b908f90df5bae7568fed9`. [stance-data.h](../../../../../src/game/cod1_gsc/stance-data.h) — `b18c970e7746915b9089310968fb451a246842eb53d3771674d23338146a637c`; [path kernel](../../../../../src/qcommon/cod1_actor_path_stance14.h) — `1b0de52de23420938927b407b715e1555ab92643f24a73b3faed37d5ac845a3d`. Комментарии с GAME200682B0/200684AB/63080/72230 сохраняют прежнее original-architecture основание, а не новый original CPU/equivalence claim.

Lease:22–27 использует actual entity allocation, mapping/capacity, ActorLeaseValid, alive/nativeDataInitialized и busy flags. `initialized` намеренно отсутствует. [ActorLeaseRecordsValid/Valid](../../../../../src/game/gsc_host/g_cod1_actor_registry.inc):442–464 также не вводит `!initialized`; Goal-mutator admission нельзя переносить сюда. Full GAME layouts/lease helpers берутся из [float scaffold](../../../../../tools/tests/actor_float_query_test.c), не сокращённых typedefs.

Query:65–70 сначала проверяет named buffer/current/time authority и копирует request. На71 выделяет/обнуляет frame, на72 захватывает полные actor/sentient/entity, на73 публикует active frame и повышает nonce. При malloc failure active/nonce ещё не изменены, free не требуется. После публикации любой done снимает active и освобождает frame:111–112. Snapshot struct assignments не равны наблюдаемым explicit memcpy calls: macro counter нельзя объявлять полным объёмом snapshot traffic.

Scope:34–42 проверяет active pointer/nonce, request seal/source, epoch/map/time/readiness, lease и полные byte snapshots. Actor/entity используют уже существующий actual R242; sentient остаётся CRT. Fence:44–45 проверяет Scope до и после ExactCallCurrent. Ни snapshots, ни guards, ни public/shared interfaces этим baseline не меняются.

## Конечный read/setter oracle

Для valid mask0…7 и queried bit1/2/4 path-independent условие — `!(mask & bit) || mask == bit`. Тогда accepted1, allowed=`!!(mask&bit)` без требования пустого physical path. Иначе при отсутствии assigned goal нужны **оба**: `(int16_t)(uint16_t)countWord==0` и `sentient.rawGoal.node0040==0`. Upper WORD count не является нижним physical count. Missing path storage нельзя трактовать как нулевой count.

| Матрица | Cases | Accepted1/allowed1 | Accepted1/allowed0 | Refused |
|---|---:|---:|---:|---:|
| 8 masks×3 bits, count0/node0, initialized0/1 |48|24|24|0|
| То же, count1/node0 |48|6|24|18|
| То же, count0/node1 |48|6|24|18|
| То же, upper-WORD-only count/node0 |48|24|24|0|
| Итого |192|60|96|36|

Refusal возвращает accepted0 с unchanged external output sentinel. Allowed0 — успешный typed ответ, не отказ. High invalid actorMask не имеет универсального rejection oracle: Independent helper отклоняет high bits, но NoPathData отдельно такого admission не делает; тест должен соответствовать достижимой ветке source.

Setter:75–85 допускает12 сочетаний writeMask1…7×содержащийся queried bit. Он **заменяет**, а не OR-ит actor cell0234 на writeMask; accepted1/out.allowed1. Сравнение полного actor с before, в котором изменено ровно это поле, плюс unchanged sentient/entity проверяет отсутствие иных mutation. GAME `writeMask==0` означает read branch, не invalid setter; настоящий VM setter с хотя бы одним valid stance argument не формирует zero mask. Ошибочные strings/bit/mask/identities/lease/current/private buffers отдельно сохраняют sentinel и отсутствие partial setter publication.

## Path-provider — явно controlled boundary

PathMask:49–61 требует assigned active non-model matching assignment, phase1/2, length1…6, valid cursor и TrainingJumperAllocation. Actual selector проверяет finite raw binary32, принимает signed-zero equality, выбирает правильный последний узел; flags дают `7 & ~(flags>>2)`, intersection0 означает fallback к actorMask. Два provider reads разделены fence, flags/receipt обязаны совпасть, затем нужен Scope. Missing provider, изменённые flags/receipt, invalid route/NaN/Inf и неподтверждённый jumper должны HOLD.

Реальный [G_Cod1TrainingJumperPathFlags](../../../../../src/game/g_cod1_training_goal_placement.inc):309–327 использует опубликованный graph199, authored→physical mappings, шесть exact placed points, graph receipt и exit-node owner. Реальный [TrainingJumperAllocation](../../../../../src/game/gsc_host/g_cod1_actor_jumper_resources.inc):8–16 требует factory-completed owner и resource readiness. Component заменяет **эти authority leaves**, не доказывает настоящий graph/factory/Pathfinder lifecycle. Actual stance/path kernel остаётся production. No fake player/path, изменения Pathfinder или обход Training admission не нужны; path-independent read/setter не блокируются этой внешней границей.

## Current, Session и последний buffer callback

GAME authority functions не являются constant predicates. В [stance-vm.inc](../../../../../src/game/cod1_gsc/stance-vm.inc):49–63 actual Current проходит entity-task certificate, animation owner, entity liveness, provider validation и повторные VM scopes; `checking` отказывает reentry. NativeBuffers:71–75 вызывает ExactCurrent, а при Session tuple — и SessionBuffers. [stance-session.inc](../../../../../src/game/cod1_gsc/stance-session.inc):21–28/35–48 добавляет named tuples, Session scope/resources и post-provider caller validation. [gsc_vm_state.inc](../../../../../src/game/cod1_gsc/gsc_vm_state.inc):58–92 и [gsc_vm_anim_owner.inc](../../../../../src/game/cod1_gsc/gsc_vm_anim_owner.inc):72–92 содержат отдельные host/certificate callbacks. Fixture trace/counters описывают её controlled Current, не частоту и стоимость всех реальных VM/Session calls.

Setter:78 имеет Game Scope **после** своего финального NativeBuffers call. Getter:107 после финального Fence вызывает NativeBuffers, затем только output/error Private predicates и публикацию на110: полного Game Scope после последнего buffer callback нет. Поэтому fixture, которая намеренно меняет actor при последнем NativeBuffers Current, оставляя все authority predicates true, не даёт основания требовать getter refusal. Такой эксперимент обязан либо фиксировать source-faithful GAME result отдельно, либо оставаться unsupported adversarial boundary; из него нельзя объявлять production bug без доказательства, что именно реальный admitted callback выполняет mutation. Напротив, false Current/native-buffer result и Session/VM context retirement обязаны отклоняться соответствующим слоем. Outer Session/VM gates не следует объявлять повторной проверкой полного GAME snapshot: их contract — caller/time/resource identity.

GAME active guard ещё не установлен во время initial NativeBuffers/time/ExactCurrent callbacks. Nested refusal до capture обеспечивается actual VM checking/identity guards, а не одним Game Active. Component проверяет active-frame nesting либо явно моделирует этот VM guard; утверждение «Game сам отказывает любой pre-capture reentry» неверно. При callback faults нужны trace-derived конкретные границы: ранняя mutation до capture может стать новым snapshot, mutation после capture выявляется ближайшим Scope, post-final-buffer getter случай ограничен выше.

## Статус review

Прочитаны frozen [actor_stance_query_test.c](../../../../../tools/tests/actor_stance_query_test.c), [runner](../../../../../tools/tests/run_actor_stance_query_test.py) и root [baseline driver](../../../../../tools/tests/benchmark_actor_stance_query.py). Whole include генерируется только с relocation include paths; обратная замена должна получить exact production body. Actual lease helpers/layouts наследуются от прежнего float scaffold; QueryExact/QueryLease observers делегируют production, critical stance functions не заменяются. Original src diff на final review пуст; три SHA выше сохранены. Root collector должен сохранить и связать собственный stance manifest, base actor-float manifest/generated fragments, compiler dependencies и binary/embedded build IDs: один stance source list не является всем транзитивным input inventory.

Финальная finite suite —336 cases, из них192 read/12 setters, controlled callback faults3/4 с active frame, reinitialized-world recovery,18 malformed/lease/allocation cases,3 direct NULL input/out/current cases, private output, source-faithful high-mask/final-buffer getter и4 path-provider cases. Functional receipt pin:336 queries/227 accepted/1 allocation failure/live0/7 flag calls для counted. Matrix accounts совпали с таблицей выше. Twelve setter comparisons проверяют полный actor с единственным ожидаемым изменением cell0234 и unchanged sentient/entity. NULL guards отдельно проверяют отсутствие allocation/active и unchanged output. Fault recovery делает новый StWorld, это не same-owner continuation после rollback.

Read-only review обнаружил и implementer исправил до freeze: private-output oracle раньше смотрел на `so`, хотя actual target был nonce; теперь проверяется весь8-byte nonce. Добавлены три NULL guard cases и full sentient/entity setter comparison. Standalone runner теперь связывает functional build ID/configuration с actual manifest, как и benchmark validator. Повторное чтение подтвердило исправления; remaining material blocker не найден. Reviewer не выполнял dev/root binaries сам.

Path coverage ограничена actual length1/cursor0/phase1/mask7/prone, стабильными flags и тремя provider refusals (failure/changed flags/changed receipt). Ни настоящий graph/factory owner, ни полный набор selector lengths/cursors/phase2/NaN/Inf/FP environments этим336-case suite не принят. Source требования PathMask выше не следует читать как пройденные runtime cases. Last-buffer getter injection намеренно accepted с raw actor fault при fixture authority=true; это documented boundary observation, а не caller-lifecycle success.

Counted steady baseline formulas на N successful calls:

| Наблюдение | Read | Setter |
|---|---:|---:|
| frame allocations/frees |N/N|N/N|
| allocated/frame-zero bytes |16896N|16896N|
| lease checks / zeroed40-B lease snapshots |5N|4N|
| full GAME scopes |4N|3N|
| R242 calls / actor+entity compared bytes |8N /66016N|6N /49512N|
| Current / buffer checks |5N /2N|4N /2N|
| explicit memcpy / path-provider calls |0/0|0/0|

Initial lease не сравнивает actor/entity bytes и не является дополнительным Scope. Sentient/request/seal CRT сравнения не входят в R242 byte counter. Snapshot assignments не входят в explicit memcpy counter. Quiet build убирает COUNT/STCOUNT и allocator poison; stObserve/traceEnabled выключаются до StWorld, callback ordinal/trace writes отсутствуют в hot path. Benchmark включает input formation, whole GameQuery и fixture authority, startup/priming/cleanup; не включает реальную цену Session/VM caller callbacks.

Validators проверяют exact typed layout/counters/receipt/schema/build ID, независимо рассчитывают masks/allowed/checksum и branch formulas, требуют zero quiet observations. Driver различает counted/pilot/baseline, не control/candidate, чередует порядок четырёх read/setter×1/32 workloads, требует quiet CPU≥1s каждого child, сохраняет CPU/wall/peak-memory/raw logs и failed report; binary/manifest/validator hashes проверяются после серии. Output directory должен быть new/empty вне production/Git roots, существующие files не очищаются; assets не загружаются. Root canonical/quiet/ASan/counted и repeat CPU/wall/memory results оцениваются отдельно; source review не устанавливает runtime PASS, speed, full tick или campaign acceptance.

## NGR-0110: следующая реальная authority граница

Из этого baseline нельзя автоматически выбирать ещё один full-snapshot equality/copy patch. Значимая неизмеренная часть actual caller — пять/четыре Current calls, каждый из которых в настоящем тракте исполняет VM/Session certificates/scopes и host validation. Минимальный следующий authority replay должен создавать реальные Session/program/runtime/Task/Frame/call identities нормальными production API и исполнять `cod1_stance_invoke`→Session query→actual GAME provider, оставляя resource/certificate/graph leaves явно controlled.

Actual VM-only→GAME вариант без Session недостаточен: `R243StanceSessionHostTimeCurrent` (stance-session:59–64) требует active Session frame и logical→host time mapping. Сохранив там constant fixture, нельзя объявить пройденной caller chain. Нужен finite semantic feasibility этап с реальными minted identities и refusal/reentry/lifecycle cases, не ручные fake Task/Frame structs и не полный campaign startup. Если normal Session selection/bootstrap нельзя исполнить без новых protected ENGINE/client dependencies, указать конкретный blocker, сохранить текущий Game baseline и не ослаблять authority ради допуска.

Конкретная существующая public-API опора для следующей итерации:

1. [gsc_session.h](../../../../../src/game/cod1_gsc/gsc_session.h):633 — `gsc_session_create_with_dynamic_randomfloat`, mode40; typed optional capability hosts остаются explicit fixtures. Затем `gsc_session_select_r211_animation_namespace` ([implementation](../../../../../src/game/cod1_gsc/gsc_session_animation_namespace.inc):63–88) в EMPTY Session: actual parsed/owned generic_human/gear/wire ATR catalogs и controlled map certificate, без actor/campaign bootstrap. Три original ATR извлекаются приватно из уже доступных pinned PK3; коммерческие bytes не публикуются.
2. `gsc_session_select_r243_stance` (stance-session:51–56) привязывает actual `R243GameStanceHost`, сохраняя controlled entity/resource certificate leaves. Небольшой отдельный test GSC source исполняет ordinary stance read/setter; оригинальные campaign GSC не меняются.
3. Нормальные `gsc_session_prepare_program`→`gsc_session_prepare_runtime` выдают Session/program/runtime identities и подготавливают настоящий interpreter. `gsc_session_select_stack_vm` разрешён **после PREPARED** ([gsc_session.c](../../../../../src/game/cod1_gsc/gsc_session.c):1854–1861), затем actual `gsc_session_start`/`gsc_session_advance`:2407/2439 создают/исполняют живые Task/Frame/call identities. Подготовка runtime действительно вызывает `r243_stance_runtime_bind`:2238; selector/compiler path включает `r243_stance_program_select`, а не ручную установку selection flags.

Current E0019 C нельзя просто целиком link-нуть с real gsc_fixture.c: включённый float scaffold экспортирует собственные R243Float authority shims с теми же именами, что actual VM. Новый caller fixture переиспользует actual registry layout/core extraction и нужные controlled entity services, отделяя их от этих public mocks. Собственные stance ExactCurrent/NativeBuffers/SessionHostTime replacements для принятого caller path запрещены; выполняются actual production VM/Session bodies. Это test-only composition, не изменение shared interface.

Первый принимаемый результат NGR-0110 — один воспроизводимый bootstrap/link/execute component, не новый profiler и не production optimization. Нужно доказать actual source/body/dependency/binary provenance и достижение всей цепочки Session→VM→Session query→GAME; реальный успешный read allowed1, успешный read allowed0 и setter replacement без иных GAME writes. Затем finite refusal cases через admitted certificate/resource leaves: map/resource retirement, неверный Session ID/host time и guarded reentry; различать compile/selection/API refusal, GAME refusal и post-provider caller rejection. No stale external publication/partial setter commit/leaks, canonical/quiet/ASan и прежние336 GAME regressions обязательны. Сначала эти semantic gates; новые CPU claims или source candidate не следуют из E0019 byte/call counts.

Если mode40/namespace/normal task entry недоступны автономно, результат ограничивается конкретным этапом, exact refused API/error и необходимым owner/resource. Нельзя проходить blocker ручным заполнением opaque Session/Task/Frame, постоянным true в production authority, fake player, изменением Pathfinder/клиента или упрощением GSC. Уже принятый GAME baseline остаётся пригодным независимо от этого blocker.
