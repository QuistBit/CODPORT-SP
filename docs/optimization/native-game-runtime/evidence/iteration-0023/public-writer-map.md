# E0025 — карта разрешённых writers и private-pointer граница

Независимый read-only review для NGR-0202. Parent `c5c82906eb58de6b4c63b457a62259c288f074c3`, production src-tree `eae7fc69f713d46159eed88441b5c9c26d36d975`. Reviewer не менял production, не запускал сборки или CPU jobs. Этот документ дополняет [принятый E0024 baseline](../iteration-0022/validation-summary.json) и [его границы](../iteration-0022/look-limits-boundaries.md), но не принимает будущий кандидат.

## Условие допустимости private64 proof

Private64 proposal допустим как отдельная гипотеза только для существующего native-on, same-tick, unmounted record, `m.frame == 0`, `method == YAW_LIMITS`. Полный dense validation и active-assets/MG/Face guards сохраняются. Успех публикует Look64 и один revision increment, сохраняя owned triple и notify identity. Это осознанное отличие от dense storage replacement, а не побитовая эквивалентность полного header с allocation addresses.

Проверяемый контракт Current допускает обращения к настоящим GAME APIs и их штатные отказы, reset/retirement, изменения публичного Actor/Entity/input и других разрешённых состояний. Он не предоставляет право напрямую писать в private generic arrays/header через вычисленный C-адрес. В просмотренных ниже путях не найден разрешённый API, который во время `cod1GenericOperation.busy` меняет live nodes/notify/names/header без busy gate, revision или cancellation. Это ограниченный результат source audit, не утверждение о невозможности произвольной записи памяти или полном покрытии всех будущих GAME consumers.

## Карта writers

| Путь | Защита перед записью и commit |
|---|---|
| Generic/Scripted/Look transactions | [ActorGenericTransaction/Core](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc), строки 409–546 и 548–557. Core отказывает при busy в 418 до работы с live owner. Настоящий dense commit в 544 заменяет owned triple и увеличивает revision. SourceEnter выполняется до Core, поэтому отсутствие любых внешних side effects до busy здесь не заявляется. |
| Generic frame | [G_Cod1ActorGenericFrame](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc), 978–985, идёт через тот же Transaction/Core с `ActorGenericNoChange`. Для существующего owner повторный frame не обходит Core busy gate. |
| Turret numeric commit и dismount | [ActorGenericTurretCommit](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc), 727–746, проверяет busy в 734 перед Clone/commit. ActorDismountTransfer, 296–312, проверяет busy в 303 до записи mapped nodes и увеличивает revision в 311. ActorDismountRestore, 315–323, записывает turret projection, не generic owner. |
| Face/Scripted frame и metadata | [ActorFaceFrameRead](../../../../../src/game/gsc_host/g_cod1_actor_face_frame.inc), 362–386, отказывает при busy в 366 до выдачи frame call. ProviderEnter предшествует этому gate, поэтому его отдельные controller effects не исключаются. CommitMetadata/Commit, 411–423, требуют этот call и увеличивают generic revision через Publish в 407–409. |
| Named notify delivery | [G_Cod1ActorGenericNotifyDrain](../../../../../src/game/gsc_host/g_cod1_actor_named_notify.inc), 60–80, проверяет busy в 62. Успешное consume pending/pendingTick в 76 одновременно увеличивает revision. CancelSubtree/NameSet mutators используются внутри staged/Core или frame transactions, не являются отдельной public записью live owner. |
| Scripted prefix replacement | [FreshOwnerCurrent](../../../../../src/game/gsc_host/g_cod1_actor_scripted_prefix.inc), 92–114, включает отказ при busy в 96. Fresh submission проверяет его до и после внешнего Current в 202, до staging/QueuePush и replacement в 222, который увеличивает revision. |
| Normal scripted start/update | [ActorNormalStart](../../../../../src/game/gsc_host/g_cod1_actor_scripted_record.inc), 133–159, получает ActorFaceFrameEnter в 148 и коммитит через FaceFrameCommit в 150. Update в 242–243 использует те же frame commit/metadata owners. Их tree writes не являются обходом FaceFrameRead busy gate. |
| Animation motion reentry | [ActorAnimationMotionBegin](../../../../../src/game/gsc_host/g_cod1_actor_animation_motion.inc), 68–79, при generic busy ставит outer cancelled и отказывает до нового motion call. Этот отказ отличается от API, которые только возвращают 0 без cancellation. |
| Retirement и reset | [ActorGenericRetire/Reset](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc), 139–157, ставят cancelled до освобождения live owned storage. Reset очищает registry/pool и epoch. [RuntimeActorDeleteIdle](../../../../../src/game/gsc_host/g_cod1_entity_delete_runtime_actor.inc), 8–13, штатно не допускает runtime deletion при generic/Look busy. Прямой engine retirement всё равно требует безопасного cancellation unwind. |

Эта карта различает mutators и observers. Например, [ActorControllerExpectedMatches](../../../../../src/game/gsc_host/g_cod1_actor_scripted_controller.inc), 453–466, сам не является writer. Его busy guard запрещает сравнение ожидания во время generic transaction, но не заменяет доказательство всех реальных writers выше.

## Наблюдаемость адресов и private storage

`C1GARecord` и static `cod1GenericActors` определены внутри [generic_host](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc), 19–25 и 51, а не как public Look ABI. ActorGenericPrivate, 113–136, защищает headers, live nodes/notify/names, idle clone pool и текущие stage ranges от использования как public input/output. Сам integer-адрес не выдаёт право обращаться к owned bytes.

При этом указатели наблюдаемы внутри GAME. ActorGenericReadOwnerCurrent, 756–759, сначала сравнивает полный captured header, включая pointers/revision, и только затем следует notify. Поэтому нельзя нормализовать storage addresses во всех проверках и объявить полный header одинаковым. Удаление Clone намеренно сохраняет pointers, а numeric/notify/name/Look semantics и invalidation проверяются отдельно.

[ActorControllerExpectedTree](../../../../../src/game/gsc_host/g_cod1_actor_scripted_controller.inc), 440–450, уже различает borrowed revision view и owned expected copy. Для borrowed view требуется точный header и read revision, для owned expected copy pointers подставляются из live header перед сравнением содержимого. Комментарий перед ExpectedMatches прямо запрещает выводить identity из новизны malloc address. Это поддерживает возможность pointer-preserving архитектуры, но не доказывает её автоматически для каждого consumer.

Sparse owner certificate нельзя «исправить» попутно. [ActorXAnimAcquire](../../../../../src/game/gsc_host/g_cod1_actor_xanim.inc), 92–164, перепроверяет published owner и importedRevision. После Look revision increment прежняя sparse revision должна остаться старой, как в E0024, с отдельным последующим reconciliation. ActorXAnimAcceptMetadata, 168–174, не включается в этот proof. Внутренний reader, который проверяет полный header/revision, должен заметить новый commit даже при прежних pointers.

## Контрпримеры и границы fault injection

| Ввод во время callback2 | Что нельзя объявлять эквивалентным |
|---|---|
| Прямая запись в mapped MG node без revision | Dense сравнивает captured stage с live mapped nodes после final fence и может отказать. Shallow alias превращает это в сравнение live с самим собой. Это реальный raw-memory контрпример, разрешённый public writer такого рода не найден. |
| Прямая запись в non-MG node, notify/name bytes или non-Look header без revision | Dense commit может перезаписать raw edit captured копией, а Look64-only commit оставит edit. Общая raw-memory эквивалентность отсутствует. |
| Reset/Retire с освобождением или повторным использованием блока | Это обязательная lifecycle граница. После callback нельзя разыменовывать captured tree/notify до прежних cancellation/epoch/lease/revision checks и нельзя освобождать borrowed triple в done. |
| Probe captured ranges после retirement внутри того же callback | Live registry/pool уже могут быть очищены. Operation обязан удержать tombstone ranges nodes/notify/names до возврата callback и unwind, а также защитить отдельный private header/Look64 proposal. Замена nodes stage range одним shallow-header range теряет защиту старых nodes. |

Raw edits можно оставить отдельными adversarial observations, но нельзя превращать их в якобы разрешённые lifecycle события или замалчивать различия. Обратная ошибка — ослабить public guards ради успешного proposal. Проверять нужно реальные API reentry и их собственные cancellation/refusal последствия.

## Минимальные gates отдельного proof

1. Сохранить ActorGenericClone admission из [clone_storage45](../../../../../src/game/gsc_host/g_cod1_actor_clone_storage45.h), 46–55, включая non-null nodes/notify/names и `nameCount <= C1GA_COUNT`. Borrowed projection никогда не проходит ActorGenericFreeOwned. Сохранить full-tree validation, MG binding/comparisons, active resources и Face pre/post guards в прежнем порядке.
2. Proposal защищён через реентерабельный Current, captured ranges сохраняются после retirement, cleanup всех operation pointers и flags выполняется на каждом отказе. Ни одного live Look64 write до final fence. На успехе ровно 64-byte publication и один revision increment без callbacks после commit.
3. Differential против настоящего dense пути включает callbacks 1/2, input/Actor/Entity/lease/map mutations, reset/reuse, nested API refusal/cancellation, чужой owner и revision overflow. Callback1 revision bump остаётся допустимым, поскольку Core снимает revision snapshot после первого Current. Numeric no-op не отменяет второй callback и increment.
4. Проверить ready0 и ready1, pinned limits/blend/time boundaries, signed zero/NaN/Inf refusals, count0 и caller FP environment. [C1AL14_StateValid/Limits](../../../../../src/game/bg_cod1_actor_look14.h), 16 и 1399, имеют собственный контракт. Ready0 unowned node/stamp bits сохраняются без нормализации, а новый произвольный `nodes < 2078` gate для ready1 нельзя выдавать за точный эквивалент kernel domain `1..65535`.
5. Полный oracle сохраняет все 2078 nodes/logical names, весь notify и initialized owned names prefix, Actor/Entity и остальные header bytes в явно объявленных pointer/revision границах. Проверить прежний stale importedRevision и follow-up Acquire. Source/body/reverse/guards, ASan и cleanup подтверждаются runtime evidence отдельно.

Выполнение этих gates может принять конечный feasibility/semantic proof в указанном контракте. Оно само по себе не принимает production implementation, speed claim, полный Look caller, campaign или полный SV тик. Для production candidate потребуются отдельные заранее закреплённые A/B и build/integration критерии.
