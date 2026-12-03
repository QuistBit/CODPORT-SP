# E0025 — private64 Look proposal: source safety boundaries

Source-only аудит NGR-0202 на parent `c5c82906eb58de6b4c63b457a62259c288f074c3`, production src-tree `eae7fc69f713d46159eed88441b5c9c26d36d975`. Reviewer не меняет production, не запускает сборки, native children или CPU jobs. [E0024 baseline](../iteration-0022/look-limits-boundaries.md) является контролем; его измерения не повторяются и не превращаются в performance claim нового proposal.

## Конечный предмет доказательства

Предлагается private shallow `C1GARecord` header с собственной Look64, который заимствует прежние nodes/notify/names для чтения. Actual `ActorLookApply` вызывается на proposal, а live Look64 меняется только после существующего final fence и post-fence guards. Это **не** расширение direct whitelist: `command.direct` остаётся0, command owner/journal не фабрикуются. Proof-only generator patch не является принятой production реализацией.

Допустимая узкая ветвь выбирается только для actual `mutate == ActorLookApply`, доверенного `C1ALMutation` с `frame == 0`, методом `YAW_LIMITS`, существующего native-on record с `tick == now`, без привязанной MG и `detachedMG`. Classifier должен проверять function identity **до** cast/dereference `user`; NULL/неподходящий тип, иной размер/метод/frame или неподходящий owner идут в прежний путь. Для source-faithful public вызова private request, borrowed request, ref/runtime/catalog/now согласованы outer handler. Proof не должен создавать дополнительное разрешение для несовпадающих synthetic private requests: можно ограничить classifier точным Look ABI/identity/time и сохранить fallback.

До classifier сохраняются настоящие Core entry/buffer/build, lease, Actor/Entity snapshots, callback1, request/owner equality, post-callback epoch/cancel checks, capture `old`/revision, совпадение record lease/runtime/catalog, MG map и полный поиск MG owner. Шallow ветвь дополнительно сохраняет все refusal preconditions Clone: non-NULL nodes/notify/names и `notify->nameCount <= C1GA_COUNT`. Один `C1AGT14_Valid` их не заменяет: он не доказывает наличие name/notify storage. Сортировку неиспользуемого name tail придумывать не требуется.

Revision capture остаётся **после callback1**, как в Core:432. Callback1 revision bump может быть принят. `UINT64_MAX` отказывает до mutator; `UINT64_MAX-1` может успешно перейти в MAX, следующий запрос откажет. Проверка переполнения по stale pre-callback revision неверна.

## Карта reads, writes и callback boundaries

Основной источник — [Core](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc):409–546 и [LookApply](../../../../../src/game/gsc_host/g_cod1_actor_look_host.inc):63–84.

| Участок | Читает/пишет | Граница владения |
|---|---|---|
| Transaction:548–557 | Controller/source admission, выбор Current/context, Finish | Не обходить broker/foreign mutation policy; proof сохраняет E0024 controlled admission boundary |
| Core entry:417–426 | Buffer privacy/build, borrowed/ref copy, lease, полные Actor/Entity snapshots; выставляет busy/cancelled | Build выполняется до фиксированного epoch/busy. Не переносить classifier перед этими действиями |
| Current1:427–431 | Может выполнить внешний/reentrant код; после него сравниваются ref/borrowed/Actor/Entity и epoch/cancel | После него впервые брать record/revision. Не держать заранее заимствованный triple через этот callback |
| Record/MG:432–437 | Lease/runtime/catalog/revision, MG map cache, все turret owners | MG map/cache side effects и duplicate-owner refusal остаются прежними |
| Stage preparation:456–510 | Dense Clone либо private header; tick/revision, Face frame, MG/dismount, dt, clock/resource guards | При same tick/no MG циклы advance ничего не меняют. Сохранять common control flow и guards |
| Apply:64–84 | Читает Look64, scalar/vector request; в YAW_LIMITS пишет только proposal Look64 | Нет внешнего Current, GoalQuery/GoalSet или tree command для kind2 |
| Validation:514–517 | Полный `C1AGT14_Valid`, затем `ActorGenericActiveAssets(..., NULL)` | Не заменять на sparse view: dense traversal и resource/loop admission остаются контрольными |
| Final fence:518–523 | Pre-cancel/epoch/ready/spawn/restart, Current2, borrowed/ref, новый lease, Actor/Entity, cancelled и revision | После Current2 повторно доказать owner; до этого не разыменовывать stale borrowed pointers |
| Post fence:535–543 | MG row comparison, Face frame commit guard, command commit | Сохраняются в первом proof. `ActorXAnimCommitCommand` с ownerNULL ничего не импортирует/не публикует |
| Commit/cleanup:544–546 | Dense меняет owned triple/header; proposal публикует Look64 + revision | Для borrowed proposal запрещён `ActorGenericFreeOwned` до отсоединения всех трёх указателей |

Outer [LookBegin/Scope/Fence/InvokeCore](../../../../../src/game/gsc_host/g_cod1_actor_look_host.inc):18–139 остаются вне bounded replay. В настоящем handler Current внутри Core — `ActorLookFence`, который проверяет Scope до и после caller Current. После успешного transaction outer handler также может вызвать final Look fence. Поэтому proof не даёт нового обещания «любой outer отказ никогда не происходил после transaction commit»: сохраняется прежняя outer semantics, без добавления или удаления callbacks.

`ActorGoalLease` использует [SameAllocation](../../../../../src/game/gsc_host/g_cod1_entity_host.c):348–357 и [ActorLeaseValid](../../../../../src/game/gsc_host/g_cod1_actor_registry.inc):462–465: entity epoch/generation/slot/inuse, map availability и actor lease records. После callback новый lease проверяется и сравнивается целиком. Одного адреса static actor slot или равного revision недостаточно для reuse/foreign owner.

## Arithmetic не владеет деревом

Whole [Look kernel](../../../../../src/game/bg_cod1_actor_look14.h):234–327/1354–1399 для kind2 читает исходные limits/stamp/slopes и now, пишет только cells8/9/13/14/15. Иные11 cells сохраняются. Operation обнуляет result.count; LimitsRaw не вызывает GoalSet и не получает tree pointer. Поэтому current Apply не входит в node-command loop и записывает64 bytes только в переданный record.

Ограничение распространяется на ready0 и ready1, а не только на нулевой state. При ready1 `C1AL14_StateValid` требует три различных node IDs в1…65535; сам Limits не читает `r->nodes[id]` и не добавляет границу2078. Нельзя объявить новые IDs2078…65535 безусловным arithmetic refusal, если контроль их допускает; дополнительный classifier может лишь отправить такой state в fallback. `frame != 0` недопустим: Step читает weights и способен выдавать команды.

Finite inputs сами по себе не гарантируют успех: очень малый положительный blend может породить non-finite slopes, которые отвергает output StateValid. Сохраняются negative-zero/NaN/Inf checks, exact x86 arithmetic, now bound и отказ при недопустимом результате. Не заменять helper C-формулами и не исправлять outcome отдельным численным допуском. Здесь не повторяется E0024 direct-kernel FP proof и не заявляется новый outer FP scope.

## Privacy должна пережить reset внутри callback

Фактическая цепь public buffer admission: [ActorGoalBuffers/Private](../../../../../src/game/gsc_host/g_cod1_actor_goal.inc):4–15 → [G_Cod1EntityStorageProtected](../../../../../src/game/gsc_host/g_cod1_entity_host.c):927–945 → [TurretStoragePrivate](../../../../../src/game/gsc_host/g_cod1_turret_host.inc):30–35 → `ActorGenericPrivate` и `ActorLookPrivate`. [GenericPrivate](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc):113–136 защищает operation object, captured stage/notify/name ranges, live records/triples и pool. Защита должна работать через этот production путь, а не через test-only rejection.

**Выявленный и исправляемый design gap:** использовать `cod1GenericOperation.stage = &proposal` вместо node range недостаточно. Пока owner live, borrowed nodes защищены live registry. Но Current2 может вызвать [Retire/Reset](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc):138–158, очистить live record/pool и освободить backing storage. Внутри того же callback старый node address перестанет входить в live/pool guard. Notify/name captured ranges сохранятся, а nodes — нет. После recycle тот же адрес нельзя разрешать как public input/output только потому, что owner уже отменён.

Принятое направление proof: сохранить прежние `stage/bytes = borrowed nodes/full node extent`, `notifyStage/notifyBytes`, `nameStage/nameBytes` до выхода из callback и cleanup; добавить отдельные **server-private** `proposalStage/proposalBytes` для всего proposal header/workspace. Добавить эту range в GenericPrivate, а саму пару защищает существующий guard `&cod1GenericOperation`. Это не public/shared ABI. Full workspace включает изменяемые ownership pointers/lease/header, не только64-byte Look payload. Нельзя подменять `commandGuard` объектом другого типа: его private predicate читает настоящий command/tx layout.

Proof должен выполнить реальные `ActorGoalBuffers` probes private proposal/header и всех captured ranges на callback2, затем повторить их **после** Reset/Retire внутри того же callback и при recycle. Partial/straddling ranges также отказывают. Завершение reset не является разрешением читать освобождённый range. Все новые guard pointers очищаются на success, arithmetic refusal, fence refusal, reset, owner reuse и любой ошибке **владеющего** вызова; pointers на caller stack не переживают его возврат Core. Вложенный entry, отказавший на busy до захвата operation, не должен очищать guards внешнего вызова.

## Borrowed cleanup и короткое commit окно

`stage = *old` сохраняет старые ownership pointers без владения. [FreeOwned](../../../../../src/game/gsc_host/g_cod1_actor_clone_storage45.h):35–45 помещает triple в pool либо освобождает его. Обычный `done: ActorGenericFreeOwned(&stage)` для shallow proposal может увести ещё live storage в pool, повторно освободить reset storage либо освободить уже recycled allocation. Для ветви private64 нужно без разыменования storage обнулить **все три** borrowed stage pointers перед существующим cleanup на каждом исходе. Нельзя ограничивать отсоединение успешным commit.

После финального Current2 сначала проверяются captured identity/lease/request/Actor/Entity/cancel/revision в прежнем short-circuit order. Static `old` address допускает чтение после lease validation, но его прежние nodes/notify pointers не допускают dereference до этого. Reset выставляет sticky cancelled; retire также отменяет глобальную operation. Ошибочная очистка cancelled callback самим proof недопустима.

После post-fence MG/Face/command guards до записи не добавляются Current, resource callbacks или allocation. Для YAW_LIMITS `faceRequested == 0`; `ActorFaceFrameCanMutate(...,0,1)` не создаёт новую selection, но всё равно сохраняет актуальный selected-frame refusal. Commit пишет proposal Look64 и увеличивает текущий revision ровно один раз. Остальной live header/triple остаётся на месте. No-op limits также проходит revision increment, как контроль. Не вызывать `ActorXAnimAcceptMetadata`: контроль оставляет prewarmed importedRevision прежним; отдельный follow-up Acquire должен сохранять прежний reconciliation outcome.

## Где shallow alias не равен snapshot

Сохранение owned pointer identity — намеренное архитектурное отличие от dense commit; cross-process ASLR normalization не доказывает его безопасность. Public GAME interfaces должны возвращать копии/результаты, не разрешать writable borrowed nodes/notify/names, а внутренние consumers должны проверять record revision/lease. Сохранившийся адрес не продлевает lifetime старого logical state. В [read-owner guard](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc):754–759 полный header включает revision; stale reader после принятого command должен отказать и при неизменных ownership pointers.

Есть точные контрпримеры при **прямом неавторизованном** изменении private state без revision/cancellation во время Current2:

| Внесённая raw mutation | Dense control | Shallow proposal |
|---|---|---|
| Изменение mapped MG numeric node | Stage/old comparison после fence обнаруживает разницу и отказывает | Borrowed node pointer сравнивается с собой, разница может скрыться |
| Изменение non-MG node, notify/name bytes или non-Look header | Сохранённый clone/header перезапишет raw mutation при commit | Look64-only commit сохранит raw mutation |
| Подмена live nodes/notify/names pointer без revision | Header replacement/copy имеет собственный snapshot | Captured borrowed pointers и live pointers расходятся; возможен stale read/dereference |

Поэтому доказательство обязано именовать boundary: single GAME owner thread и legal public mutation APIs с busy/revision/cancellation. Нельзя заявить равенство на произвольных raw writes или игнорировать обнаруженную разницу oracle. Public callback writer, меняющий owned bytes без busy/revision/cancel, будет настоящим блокером; тогда нужно либо расширить certificate/snapshot, либо сузить ветвь с fallback, а не ослаблять проверку.

Независимый sibling source audit не нашёл такого legal writer в проверенных маршрутах. Это bounded consumer map, не обещание отсутствия любого будущего writer:

| Проверенный маршрут | Действующая граница |
|---|---|
| Generic Invoke/Frame → Core | Core busy guard:418; Frame вызывает Transaction:978–986 |
| Generic TurretCommit / DismountTransfer | Busy:734 /303; successful replacement:745 либо revision increment:311 |
| [FaceFrame read/commit](../../../../../src/game/gsc_host/g_cod1_actor_face_frame.inc) | Busy:366 до selection/publication; commit/metadata increment revision |
| [Named notify drain](../../../../../src/game/gsc_host/g_cod1_actor_named_notify.inc) | Busy:62; revision guard/increment вокруг notify changes |
| [Scripted prefix](../../../../../src/game/gsc_host/g_cod1_actor_scripted_prefix.inc) | FreshOwnerCurrent:92–100 включает generic busy; проверяется до replacement |
| Retire/Reset | Sticky cancellation:143/151 перед уничтожением owned state |

Readonly consumers, захватывающие header, обязаны продолжать revision/lease validation; сохранённый pointer не заменяет certificate. Любой новый маршрут или прямое изменение private bytes остаётся отдельной проверкой. В proof raw mutation должна сохранять ярлык fault injection/contract violation и показывать различие с контролем, если оно реально возникло.

## Необходимые proof cases и решение source audit

Нужны paired exact dense/proposal states для ready0/1 и не-нулевых untouched fields, method/frame/native/tick/MG fallback, finite boundary/refusal cases и unchanged limits. Callback1/2 проверяют borrowed/ref/Actor/Entity, source/map lease, revision bump/overflow, explicit refusal, delete/retire/reset/recreate/reuse и foreign actor. Проверять все owners после всей серии, nodes2078, весь notify, все logical names и owned prefix. Разрешённая разница pointer identity показывается отдельно, а не скрывает содержимое.

Критические дополнительные gates: до callback2 live Look64/revision ещё прежние; proposal/full captured triple ranges private; после callback reset/recycle эти ranges всё ещё закрыты; cleanup не free/pool borrowed triples и не оставляет guard pointers; новый owner не получает старый proposal; commit не обновляет sparse certificate. Negative raw-write cases документируют указанную область неэквивалентности, пока не доказано отсутствие legal writers.

Source verdict: narrow proof реализуем без изменения shared kernel/client ABI, если сохранены common guards, явное borrowed cleanup и отдельная proposal range. Обнаруженный range gap не допускает первоначальный вариант `stage=&header` в одиночку. Это разрешение подготовить проверяемый proposal proof, **не** приёмка production patch, performance improvement, полного GAME или campaign.
