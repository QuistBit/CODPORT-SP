# E0027 — consumers после metadata-only Look

Read-only карта для NGR-0204. Parent `2bd1c3f3ede2678336942ecbb159e3c69820be59`, production src-tree `f0c1edaf5900c40a11e7094f2b9f03e78fa92554`. Production/shared/client код не менялся, native CPU jobs не запускались. Карта устанавливает source reachability и guards, не частоту вызовов в полном SV тике. [Принятый E0026](../iteration-0024/validation-summary.json) · [Сохранённые границы](../iteration-0024/production-look-boundaries.md)

## Что именно устаревает

Narrow Look path в [Generic Core](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc), 437–459/535–547, не выбирает ordinary/specialized/face command. Kind YAW_LIMITS не создаёт node command, `command.owner` остаётся NULL, ActorXAnimCommitCommand возвращает успех без native import. Commit меняет Look64 и увеличивает generic record revision. Owned nodes/notify/names, identity и lease сохранены. ActorXAnimAcceptMetadata здесь не вызывается, importedRevision остаётся старым.

В [xanim owner](../../../../../src/game/gsc_host/g_cod1_actor_xanim.inc) разные revision имеют разные роли:

| Поле | Роль |
|---|---|
| `record.revision` / `owner.importedRevision` | Версия dense source и подтверждение, что owner согласован именно с ней |
| `owner.tree.revision` | Версия sparse transaction/publication, используется для invalidation незавершённых edits и borrowed read views |
| `owner.tree.serverPoseRevision` | Версия наблюдаемого model-space pose, используется, например, в bone cache key |
| `identity`, `lease` | Notify owner и actor/entity allocation, адрес storage их не заменяет |
| `importChecked`, `closureBaseValid`, `commandBaseValid` | Факт импорта и отдельные cached predicates для clock/pending и name/token/generation контрактов |

Acquire:92–164 сначала требует действительный published record. Shallow captured header допускается лишь при полном совпадении с published header. При identity/lease mismatch owner retire/reinit выполняется **до** revision fast path. Quick return требует importChecked и importedRevision==record.revision. Иначе выполняется проход всех 2078 ordinals, проверка clocks/pending/name/token/generation, возможная Ensure/materialization и commit. Это reconciliation, не обязательно 2078 выделений или 2078 изменённых sparse rows.

При неизменившихся nodes/flags/generation `tx.count` может остаться нулём. [C1XAnimApply](../../../../../src/qcommon/cod1_xanim_instance.h), 394–460, не увеличивает tree.revision без touched rows и не меняет serverPoseRevision без changed pose. Тем не менее остаются traversal и admission checks. Поэтому нельзя отождествлять generic revision bump с native pose change или полным rebuild.

## Прямые Acquire consumers

| Consumer и источник | Когда доходит до Acquire после Look |
|---|---|
| [G_Cod1ActorRootCurrent](../../../../../src/game/gsc_host/g_cod1_actor_current_root.inc), 139–184 | После owner/resource/MG/tick admission, Current и повторного fence, только native-on и не mounted, Acquire:170. На этом HEAD поиск production src нашёл definition и header, но не in-tree caller этой функции. Это существующий C provider, а не установленный tick consumer. |
| [G_Cod1ActorGeneralRootInterval](../../../../../src/game/gsc_host/g_cod1_actor_general_root_interval.inc), 8–44 | General-clock/locomotion closure, unmounted/non-detached и Current fence предшествуют Acquire:31. Есть реальные conditional callers в [navigation probe](../../../../../src/game/g_cod1_navigation_probe.inc):104 и [course boundary](../../../../../src/game/gsc_host/g_cod1_training_turret_host.inc):770. Native-off использует другой dense projection. |
| [MotionWireExitDistance](../../../../../src/game/gsc_host/g_cod1_actor_locomotion_resources.inc), 510–524 | Для used/same-tick/lease-current locomotion actor, native-on Acquire:516. [Motion frame](../../../../../src/game/gsc_host/g_cod1_actor_motion.inc):1221 вызывает его условно для courseStep18 или approaching ladder. Это branch reachability, не каждый frame каждого actor. |
| [ActorSourcePoseCollect](../../../../../src/game/gsc_host/g_cod1_actor_source_pose.inc), 2–13 | Native-on требует epoch/receipt и проверенный pose catalog, затем Acquire:12 и sparse CollectPose. Native-off имеет отдельный dense decoder. Sample:15–43 получает FaceFrame read owner, scripted/tick/closure gates и final read-current. |
| Source-pose selection/tag/wire | Selection:46–53 может вернуть 1 через GeneralClockActive **без** Collect. Иначе Collect вызывается для поиска достижимой body leaf. [Face tags](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc):227 и [unmounted publisher](../../../../../src/game/gsc_host/g_cod1_actor_unmounted_publisher.inc):159–163 используют selection/sample; [SourceTagChannels](../../../../../src/game/gsc_host/g_cod1_actor_source_tags.inc):5–10 вызывает Collect под FaceTagFence. Несколько static calls в одной query не означают несколько imports. |
| [ActorFaceQueryBones](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc), 178–198 | Acquire:182 получает captured genericBefore. Полный published-header comparison защищает этот shallow input. Нужен nonzero serverPoseRevision, затем он входит в bone key вместе с owner/topology/resources. Ресурсные/Current fences остаются внешним контрактом, а не функцией одного Acquire. |
| [ActorXAnimFrameStart](../../../../../src/game/gsc_host/g_cod1_actor_face_frame.inc), 446–451 | Native frame Begin/Step открывает tx через Acquire и C1XAnimStart. RunFrame:499–507 использует это для отдельного partial step, сохраняя возможность notetrack изменить live tree перед следующим шагом. Это не разрешает объединить импорты через reentrant boundaries. |
| Следующий Generic/Scripted/Face command | [Core](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc):437–451 делает Acquire при actual ordinary/specialized/face eligibility, native-on same-tick без gun/detached. Затем [ActorXAnimStageCommand](../../../../../src/game/gsc_host/g_cod1_actor_xanim.inc):218–235 снова получает owner перед sparse staging. Если source не менялся, второй Acquire уже quick return. Look YAW_LIMITS в этот command путь не входит. |
| [G_Cod1ActorPublishAnimClocks](../../../../../src/game/gsc_host/g_cod1_actor_xanim.inc), 176–190 | При native-on перебирает все used records, Acquire:183 и C1XAnimPublish. Сам цикл не имеет DObj gate. Но его ENGINE invocation условен, описан ниже. |
| [ActorSharedPublishOne](../../../../../src/game/gsc_host/g_cod1_shared_dobj.inc), 63–138 | Acquire:95 достигается только после lease, DObj present/not-busy/topology, wire/version/owner/generation и profile-specific tick/revision gates. Unmounted binding.sharedGenericRevision может отказать раньше Acquire. Эта карта shared-DObj source только читает и не предлагает менять client/shared interface. |

Публичный GenericFrame сам не является безусловным importer: [G_Cod1ActorGenericFrame](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc), 979–986, вызывает Transaction с ActorGenericNoChange. Его фактическая ветвь и последующие consumers требуют отдельного наблюдения.

## Publication не равна каждому серверному тику

[GAME dispatch](../../../../../src/game/g_main.c), 359–365, вызывает PublishAnimClocks только для `GAME_COD1_XANIM_PUBLISH` arg0==1. Arg0==1/2 с верным ABI также вызывает shared-DObj publication, но arg0==2 не выполняет clock-transfer loop.

В [SV_PublishFrame](../../../../../src/server/sv_main.c), 877–902, VM call находится под localSnapshot. `advanced` может выставить svXAnimNeedsPublish, transfer выбирает значение arg0=1 против arg0=2, rate-limited send допускает более позднюю публикацию. Shared shadow availability также меняет маршрут. Из этой source схемы не следует ни один import каждого тика, ни ноль imports в общем серверном сценарии. Bounded dedicated graph run не является profile обычного listen-server/campaign.

## Readers, которые не импортируют

ClosureView:37–48 и ReadRevision:71–74 в [xanim owner](../../../../../src/game/gsc_host/g_cod1_actor_xanim.inc) не вызывают Acquire. ClosureView требует published record, matching identity/lease/importedRevision, closureBaseValid и актуальный optional tx. Stale revision возвращает отсутствие view, ReadRevision возвращает 0.

Это затрагивает последующую стоимость без самого import. [Generic sample/unmounted/root interval](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc):847/890/942 и [Face sample](../../../../../src/game/gsc_host/g_cod1_actor_face_host.inc):78 выбирают dense traversal при отсутствии view. [GeneralClockActive/LocomotionClosure](../../../../../src/game/gsc_host/g_cod1_actor_locomotion_resources.inc):169/296 имеют dense fallback. [NamedActive/NamedPending](../../../../../src/game/gsc_host/g_cod1_actor_named_notify.inc):4–33 меняют scan path, а NotifyDrain:67 теряет certified no-pending shortcut. [ControllerExpectedBase](../../../../../src/game/gsc_host/g_cod1_actor_scripted_controller.inc):421–450 при ReadRevision==0 может вместо borrowed revision view создать owned clone. Полный header/lease/revision validation при этом сохраняется.

Следовательно, измерение одного end-of-loop Acquire не покрывает всю возможную цену staleness, а восстановление view не разрешает убирать dense validation текущего Look transaction. Private stage не является published record и само по себе не получает ClosureView.

## Существующие AcceptMetadata и предел доказательства

В production source найдены два прямых caller sites [ActorXAnimAcceptMetadata](../../../../../src/game/gsc_host/g_cod1_actor_xanim.inc):168–172:

- [ActorFaceFrameCommitMetadata](../../../../../src/game/gsc_host/g_cod1_actor_face_frame.inc):411–416 выполняет ReadCurrent/Closure, Publish с generic revision increment, затем helper. Его callers включают FaceClockSelect:425–428 и FaceFrameDrain:599–616. Это не новый import, helper ничего не делает, если прежняя importedRevision уже не совпадает с captured previous.
- ActorXAnimFrameCommit:469–496 сначала проверяет current tx, зеркалит/применяет native edits и cleanup registrations, затем Publish и helper. Здесь native transaction уже согласован, это более сильная boundary, чем произвольная смена record revision.

Сам helper проверяет только native-enabled, owner identity и importedRevision==previous, затем присваивает новую importedRevision. Он не валидирует used/index/pointers, lease, importChecked, closure/name/pending/generation invariants или произвольную числовую смену tree. Он не создаёт flags/rows и не является самостоятельным certificate factory. Действительность record и неизменность всех certified данных обязан обеспечить вызывающий owner в callback-free commit окне.

**Обязательный exhaustion edge:** stale Acquire даже с `tx.count==0` вызывает C1XAnimCommit→C1XAnimApply, который отказывает при native `tree.revision==UINT64_MAX`:394–399. Simple metadata retag может включить quick return и дать read consumer owner вместо прежнего NULL. Отказ происходит в Apply, не в Start:97–106. Будущий proof обязан проверить этот case и сохранить прежнюю boundary либо оставить fallback, а не объявить retag всегда эквивалентным. Generic record revision, native tree revision, row serial/generation и serverPoseRevision нельзя смешивать в одном overflow условии.

Предмет NGR-0204 — actual current-before-Look против already-stale-before-Look, identity/lease/importChecked/base predicates, names/token/generation/pending, retirement/reset/reuse, native revision exhaustion и outputs реальных consumers. Изменения cache во время Current возможны без изменения generic numeric state, поэтому certificate нельзя считать замороженным через callback. Новая production правка не принята этой картой.

## Статический census оригинальных GSC

VM canonical name `setlookatyawlimits` занимает YAW_LIMITS descriptor в [gsc_fixture](../../../../../src/game/cod1_gsc/gsc_fixture.c):1013–1015, typed request строится в [actor look VM](../../../../../src/game/cod1_gsc/gsc_vm_r232_actor_look.inc):57–78. Другого alias в этом dispatch не найдено.

Проверены 16 PK3 из Steam Main без извлечения ресурсов на диск. Engine precedence воспроизведён по [FS_AddGameDirectory](../../../../../src/qcommon/files.c):2685–2738, включая sp_ sort transform и mp_ exclusion. В данных все 16 архивов вошли в scan. 901 raw `.gsc` entry дали 809 effective archive paths после 92 overrides. Комментарии и string literals удалены с сохранением line positions, затем искались case-insensitive identifier calls. Loose files, иные fs_game/profile overlays и runtime dispatch этим archive-only census не подтверждаются.

Найден один native-token callsite, в `pak5.pk3 / animscripts/look.gsc:521`, функция SetLookAnims. File 17820 B, CRC32 `7b270d1c`, SHA256 `46bc655a0a035d47fd57ade91f27e8ac0f7e910c896ad8c17ea99a89e9e6bead`. SetLookAnims определён на строке312 и сам не содержит while/for/wait. Его единственный статический caller — lookAtTarget:210, синтаксически внутри while:169–283, с wait на строке282. Поэтому источник нельзя классифицировать как init-only. В то же время static callsite/enclosing loop не устанавливают firing branches, actual wait interval, actor population или calls/SV tick. Оригинальный GSC payload не публикуется, только metadata/counts/names.

## Измерения и следующий gate

E0026 benchmark явно делал один follow-up Acquire на owner после множества metadata commands. Его 1/32×2078 rows не измеряют production frequency. Нужны отдельно именованные finite workloads с cold/current/already-stale certificates, metadata→Acquire, repeated clean Acquire и actual reader outputs, плюс counts imports/rows/changed sparse rows/failures. Whole-child CPU/wall/memory и instrumentation overhead именуются отдельно, unrelated timings не вычитаются для получения «чистой цены».

Для приоритета production изменения требуется actual campaign/caller profile или другое воспроизводимое свидетельство существенной общей стоимости. Один синтетический metadata→Acquire цикл и единственный static GSC callsite не дают full-tick saving. NGR-0204 может принять карту и bounded cost/ownership proof без production candidate; automatic AcceptMetadata, shared/client правки, clock/cadence изменения и speed claim из этой карты не следуют.

## Проверка E0026 archive

Read-only проверка outputs receipt/ZIP завершена. SourceSHA `2bd1c3f3ede2678336942ecbb159e3c69820be59`, src-tree f0c1edaf, SHA256 `410691d55f81f7b83d1603f946c546b805aef1dde59bb5ba1a82407b3676105b`, размер 3575914 B. Проверены 10 unique entries, ZIP CRC, SOURCE_SHA, manifest decision/source, hashes/размеры четырёх модулей и build-manifest receipt hash. Commercial resources/OpenAL отсутствуют, ни один binary не запускался. [Исходный build manifest](../iteration-0024/build-manifest.json)
