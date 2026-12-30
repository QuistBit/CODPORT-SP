# Допуск анимационных команд по фазам игрового тика

## E0333 /0331 — явный класс команды VM для UPDATE_PRONE

В обоих профилях Training исходная команда UPDATE_PRONE записала узлы 282 и 284 через общий допуск VM к предыдущей строке. Часы дерева остались у штатного владельца. GAME продолжила выполнение за прежней точкой отказа. Ветка ActorProneFrame сохранила допуск текущего ряда. При отзыве фазового владельца компонент сохранил ранний снимок, notify и очередь. [E0333](evidence/iteration-0331/README.md)

## E0332 /0330 — UPDATE_PRONE и отдельный допуск открытого GetEye

В обычном и sparse XAnim/DObj профилях штатный Elder→Foley прочитал SourcePose предыдущего тика через допуск E0328. Повторы GetEye вернули побитово тот же XYZ из кэша. Открытое чтение ASB подтверждено отдельно на исходном первом Look Foley. Позднее UPDATE_PRONE/282 из CrouchRunToProne прошёл до Generic Core, где строка 499 отказала предыдущему тику. Ветви ActorProneRun и ActorProneFrame делят тот же mutator. Проверка допуска должна учитывать источник вызова, состояние земли и парную публикацию prone state. [E0332](evidence/iteration-0330/README.md)

## E0329 /0327 — исходный FLAGGED_ALL164 и runanim на тике 7000

В обоих профилях Training исходный animscripts/run::main выполнил FLAGGED_ALL164/runanim на логическом тике 7000 в ранней фазе. Полный FaceFrameClosure и публикация регистрации прошли на предыдущей строке, затем штатные Step и Drain доставили runanim в VM. [E0329](evidence/iteration-0327/README.md)

Пассивная GAME фиксирует реальный previous-row command, полное замыкание провайдера и переход от регистрации к доставке пакета. Контроль без подготовленного потомка отказывает внутри Locomotion до публикации. Семантика прочих фаз и полная кампания остаются в текущей очереди.

## E0309 — physical query provenance готова как неприменённый мост

[Separate patch](evidence/iteration-0307/README.md):Session exact-forwarded lease/issuedVMreceipt/runtime/Task/time иactual Game clock adapter exactphysicalrequest/current/context.32plain/32ASan наorigins750/16200;foreign/copied/expired/privateoutput/time/epoch fences,transport success иlatecertificate retirement. Actual layouts/clockbodies compiled;profile/range/bootstrap dependencies controlled.

ActorEye/PoseRead/FrameRead ещёнеполучаютgrant. Следомtyped read receipt через настоящиеpose/resource/frame fences,отдельноотclockArm/Step/Drain;общийreadergateмутацийне снимать. Pureprovenance неActor/resource/clockauthority. Same-GAME-timeeyeXYZcache unchanged. Fullphase/campaignpendingE0299input;remainingcostreview originalENGINE/GAME/2мснеacceptance.

## E0308 — VM/Session dispatch provenance отделена от будущего GAME borrow

[Unapplied issuer patch](evidence/iteration-0306/README.md):exactactiveVMrequest/runtime/Task/dispatch/current-context receipt,guardedcurrent foreigncallbacks,Sessionadoption/finalcheck.16plain/16ASan/322deps. Copied/wrong/foreign/expired/privateoutput refusals qualified onE0307issuedAPI path;GAMEbackend намеренноотказывает. VMreceipt неActor/resource/phase/clockpermission. FrameRead/ArmFrame/Step/Drainне менялись.

NextSessionactivelease/actuallogical→physicalwrapper→GAME providerreadonlyborrow;nativebusyproducerнеподделывать. Separatepatch,неактивация;originaleyeXYZcache unchanged. Extra stack/copies/task_member scans ещёcostreviewpending. Fullphase/campaignpendingE0299input,originalENGINE/GAME/2мснеacceptance.

## E0307 — synchronous VM query подтверждён; readonly borrow требует provenance

[Issued API witness](evidence/iteration-0305/README.md):8plain/8ASan,настоящиеcontrollerAPI/notify/run_current/VMwaittill/SessionGetEye,backend намеренноотказывает. Actual GAMEAnimationStep/entered/source иsuccessfulbusyborrow остаютсянепроверенными. [Все11FrameRead consumers](evidence/iteration-0305/SOURCE_REVIEW.json):readonly samplers/output publication отделеныотclock/frame/record/actor mutations;общийgate сниматьнельзя. Прямойsourcehead/tag query иSourcePoseSamplepacket имеютразныемаршруты.

VM entity_method_busy/current extent включаетforeigncertificatecallbacks;она неunique dispatch certificate. Следующийминимальныйpatch должен связатьreadonlyborrow сexactVM/Session/GAMErequest иfinalowner/resource/header/physicaltimefences,сохранивone-shotclockArms. No blanketbusy/vm_running/enumwhitelist/lazytime. Сохранёнoriginalsame-GAME-tickeyeXYZcache. Fullphase/campaignpendingE0299input;costreview originalENGINE/GAME/2мснеacceptance послеобщейсемантики.

## E0306 — ASB idle query иразделение readonly/clock authority

[Actual ASB query](evidence/iteration-0304/README.md):selector0/FrameRead/closure/workspace/ASBnumeric/headmatrix,18control/29candidate plain+ASan,82compiledbodies/source/deps. Idleprovider branch иunarmedbusy refusals observed;нетissuednativebusycontroller/query proof. Fullphase IN_PROGRESS.

Actual readonly sampler callscommonFrameRead→C1CP_FRAME_ENTER→AnimationFrameEnter. Actual1EEB0 Step/Drain потребляютone-shotArmFrame,затемrun_current приvm_running. Это подтверждаетsharedgate,анеoriginalзапретgetterвэтойdynamicextent. SourcePose readssealedgraphdirectly;егоPASS неснимаетASBgate. Не разрешать всёпоbusy/vm_running ине сниматьgate изобщегоreadercall,используемогоclockmutators. NextREADONLY_FRAME_VS_CLOCK_AUTHORITY сgenuineissuedcall/originalproof,затемgeneralboundary ifjustified;MG/closedsource/fullgamepending. Costreviewaftersemantics,originalref/2мснеacceptance.

## E0305 — SourcePose query slice

[Actual SourcePose composition](evidence/iteration-0303/README.md):18control/28candidate perplain+ASan,9late reads,3reachable-body selection и3callback refusals;58compiled bodies/source/deps. Full60ScriptedAddReady prerequisite реальный,run166 Body/Root иSourceCollect/Channels/Prone/headmatrix исполняются. Resource initialization/row clocks/Session — controlled inputs;nativebootstrap/sourceclaim excluded.

Ordinary/E0304 иSourcePose/E0305 covered тольковbounded scope. ASBfallback требуетactualselector0 +FrameRead/Closure/ReadCurrent/NumericSampler,его не заменяет loadedbank/PASSsourcePose. MG/Jumper/closedphase owners/fullVM/campaign pending. No newGAMEcompile/game/performance:A-B;originalref/costreviewaftergeneral semantics/2мсnotacceptance.

## E0304 — ordinary query provider qualification

[Actual resource-backed query](evidence/iteration-0302/README.md) закрывает ordinary GetEye branch за producer/row receipt E0303:22control/34candidate plain+ASan,real head matrix,9late previous reads,3atomic callback refusals. Prepared/current rows — controlled inputs,неpublicclock/livegame replay.39compiled bodies/directpose dependencies verified;production unchanged.

Per-GAME-tick eye cache по original timestamp сохраняет world XYZ после изменения placement/tree втомжеtick. Это отдельный контракт от DObj revision cache;он сохранён,аcoldrefresh видит изменение. FullSessionVM/actualScriptedSourcePose/ASB/MG иwholephase не приняты. Scripted source path требует real reachable source/resource maps,ASB requires actual FrameRead/Closure;closed phase6 requires genuine certificate and!frame_open/source.claim/purefinish. Ambient busy grant не добавлен. NextUSER_SOURCE_POSE_QUERY_CONTEXT;costreviewpending общейсемантики,originalref/2мснеacceptance.

## E0303 — квалификация mixed native contexts

[Actual producer→command/query row evidence](evidence/iteration-0301/README.md):24control/26candidate perplain+ASan,GAME/ABI PASS. Старая TRIGGERS-only граница исправлена для open native frame, stage включён в receipt. Это не глобальный VM busy grant: BEGIN/POST/AI/closed frame не получают receipt;row/header/resource/notify иtypedprovider права сохраняются. Fullphase IN_PROGRESS.

| Граница | Итог E0303 | Непокрытая часть |
|---|---|---|
| Descriptor→Session→provider | Source map:map actor animation lease/FLAGGED_ALL take→selected animation host;Scripted/Face могут передать Generic | Реальный Session/VM не исполнен новым компонентом;прежние method proofs bounded |
| Partial VM callback,другая previous row | FIXED:actual context/Generic command иpose receipt допустимы только для closed coherent previous owner | Actual query matrix sampling/whole scheduler |
| Current/Exclusive VM,mixed rows | FIXED:prior/ready rows проверяются отдельно,prepared neighbour byte-identical | Полный наборprovider/notify interactions требуетcomposition |
| Partial/current target row | Существующий actual Generic Core сохраняет own frame/queue/resource fences;E0300 clock/Drain reused | Не выдавать receipt предыдущей строки открытому frame |
| Look/eye query | ActorLookPrepareQuery использует ActorPoseReadBegin для previous selected row;actual receipt qualified | ActualTagMatrixRead/ScriptedSampleFullRead/FaceUnmountedSampleRead,nexttask |
| POST/AI/публикация | Receipt отказан;source.claim/controller иpurefinish — отдельный lifetime | Не объявлен original prohibition;нужно отдельное source ownership proof |
| Mounted/detached MG | Commandprevious owner по-прежнему исключаетmount/detach;MGprovider отдельный | СемантикаMG/query не квалифицированаэтимpatch |

Новых original execution/performance измерений нет.20Гц/50мс/order/partial/resume сохранены;costreviewpending общейсемантики,originalreference/2мснеacceptance.

Область расширена по явному указанию пользователя10декабря2026. Общая задача — восстановить оригинальную архитектуру допуска, исполнения и публикации команд в разных фазах. `runanim`/FLAGGED_ALL164 — конкретный регрессионный пример. Исправление одного ordinal, notify имени, метода либо миссии не является критерием завершения.

Статус: **IN_PROGRESS**. Ниже — проверенная начальная карта действующего source и существующих original proofs, а не утверждение о полной поведенческой эквивалентности. Production source7faeac251c455ab6a355a09a85a455e76145f20a на момент карты; published parent0b188be6343b6124027c5d7ebfc0e4a184d32638. Изменение регламента не увеличивает technical/cadence counters и не требует повторной сборки/игры.

## Вычислительная стоимость и оригинальный эталон

По уточнению пользователя10декабря2026 основной эталон — оригинальные ENGINE/GAME Call of Duty2003 при эквивалентной работе. **2мс полного активного серверного тика — необязательный ориентир, не критерий приёмки.** Сохраняются20Гц/50мс, оригинальный порядок исполнения, partial обработка и точка/семантика resume. Допускается ускорение относительно оригинала при сохранении его поведения; необходимая работа актёров, владение и уведомления не упрощаются.

После восстановления общей семантики соответствующего этапа измерить итоговый command admission/transaction/clock consumer, а не только отдельный арифметический kernel:

| Характеристика | Что фиксировать |
|---|---|
| Полные/частичные копирования AnimTree | Число копий и реально скопированные байты на команду, затронутые узлы, отдельно staging/commit/import/export |
| Память | malloc/calloc/realloc/free, число/объём временных выделений, peak working set/commit и время жизни буферов |
| Проверки | Число owner/phase/resource проверок и границы, на которых данные действительно могли измениться; не считать повтор избыточным только по одинаковому имени функции |
| Обходы | Число полных и частичных проходов, проверенные/посещённые узлы, dependency closure и повторное вычисление неизменных данных |
| Командная нагрузка в тике | Суммарная стоимость реальных команд с их порядком, named/notify/partial состояниями; отдельно приём/мутация/публикация/последующий clock consumer |
| Масштабирование | Один и несколько актёров, одинаковые состояния и число команд на актора, общий throughput/память/пики; объяснять shared cache/resource эффекты |

Сначала переиспользовать сохранённые замеры соответствующих механизмов. Повторять только при изменённой зависимости/новом вопросе, с указанием причины. Для сравнения контроль/кандидат использовать повторные чередующиеся A/B и B/A, фиксировать SHA/бинарные хеши, compiler/configuration, inputs, actor count, состояния, порядок команд, объём выполненной работы и функциональную эквивалентность. По возможности включать оригинальные ENGINE/GAME на **том же** оборудовании и сопоставимой границе. Несовпадающий объём работы или отсутствие оригинального counterpart явно ограничивает вывод; текущий портовый baseline не объявляется единственным эталоном.

На VPS предпочтительны изолированные production components, чистое user/kernel CPU-время, счётчики операций и память. Wall time записывать отдельно: он включает ожидания/вытеснение/задержки VM scheduler и не является процессорной нагрузкой. При многопоточном измерении обозначать, суммируется ли CPU всех worker/child threads/processes; CPU одного supervisor не считать стоимостью всей сборки или GAME.

Software OpenGL конкурирует с GAME за CPU; его FPS, frametime, аппаратный renderer и плавность камеры здесь объективно не оцениваются. **Полноценные сравнительные игровые испытания производительности отложены до физического устройства с аппаратным GPU.** Это не запрещает необходимые функциональные/визуальные software прогоны и не блокирует архитектурную реконструкцию либо изолированные CPU-опыты.

Статус этого cost review — **PENDING_SEMANTIC_STAGE_ACCEPTANCE**. Здесь не объявляется ни новое измерение, ни ускорение. После квалификации устранять только доказанные лишние копии/аллокации/обходы/проверки, сохраняя reentry/deletion/reuse, ресурсы, время и exactly-once notify. Компонентный выигрыш не переносить на полный серверный тик или общую игровую производительность.

## Раздельные основания допуска

1. **Глобальная фаза и право вызвать host.** Session identity, текущая/продвигаемая корзина VM, открытый GAME frame, поколение продолжения и монотонное время. Обычный вызов host из busy VM и рекурсивный вход в уже занятую animation transaction — разные случаи. Проверку одного нельзя использовать как разрешение другого.
2. **Состояние конкретного владельца дерева.** Allocation/map epoch, runtime/catalog/resources, revision, старое/текущее время строки, подготовка кадра, partial cursor, открытый/завершённый frame, queued/delivered notifications, выбранный ordinary/scripted/face/Look/MG provider. Глобальная стадия сама по себе не доказывает одинаковую готовность всех актёров.
3. **Семантика операции и область записи.** Параметры, веса/переходы, намеренный restart фаз, stop/root/ancestor изменения, named registration/cursor/cancellation, чтение текущей позы. Запрет скрытого elapsed-time advance не запрещает изменения фазы, прямо предписанные оригинальной restart-командой. Равенство всей старой строки не является универсальной семантикой всех команд.

## Начальная матрица фаз

| Фаза/граница | Сохранённое оригинальное основание | Действующий путь порта | Что необходимо квалифицировать |
|---|---|---|---|
| До нового кадра, повтор того же physical time | GAME frame открывается один раз, previous/current время различаются | C1NativeThreadFrameDecision и generation/Session проверка в native frame | Начальная команда/повторный вызов не должны создавать второй шаг или заимствовать полномочие нового кадра |
| Стадия1: trigger waves и current VM до анимаций | GAME1F24F/268/2BE, original source audit | NATIVE_TRIGGERS; G_Cod1GscActorReadPhase выдаёт live native VM context; E0303 также квалифицирует partial/current/exclusive callbacks; ActorPhaseCommandBegin проверяет закрытую предыдущую строку | Полный command contract на предыдущем committed owner, включая named/untagged, actual provider selectors и ресурсные владения |
| Стадия2: подготовка отдельных деревьев | GAME1F31E.., syscall123 | G_Cod1ActorFaceFrameBegin и профильные BEGIN producers; current transaction требует coherent row/face owner | Подготовка строк по очереди: уже подготовленный и ещё не подготовленный актёр в одном глобальном frame; семантика команд и чтений к каждому |
| Стадия3: partial clock step/notetrack | GAME1F3xx..F459, syscall122; VM между шагами, повтор того же слота | FaceFrameStep/Drain, partial cursors, runtime frame owners | Команда после уже потреблённой ноты и до следующего шага; отмена/замена pending по оригинальному контракту; отсутствие повторной доставки |
| Возобновление после budget yield | Стадия/индекс сохраняют тот же либо следующий слот по месту выхода | nativeStage,coursePaused,face frame/notes/frame generation | Receipt предыдущего вызова не переживает смену владельца; committed command не повторяется после resume |
| Стадии4–5: дальнейшая VM и общая работа | GAME1F47B, current/exclusive scheduling | NATIVE_CURRENT/NATIVE_EXCLUSIVE и POST | Допуск на уже продвинутом дереве; mixed row readiness, commands issued by awakened scripts; отсутствие повторного tree advance |
| Стадия6: AI/think/parent-first entity work | GAME1F753..F7C9 и entity frame guard | actor controller/Look publication и общий entity loop | Реальные синхронные script/native callbacks; привязка command state к конкретному владельцу/фазе, а не исключению для Training |
| Завершение/публикация и следующий тик | GAMEstage7, отдельная публикация после догоняющих тиков | frame completion/actor pose publication/SV publication | Какие изменения уже видимы потребителям, какой контекст ещё жив; без изменения клиентского кадрового цикла/общего ABI |
| Удаление/reuse/map restart/reentry | Original handlers могут менять дерево и удалять владельца между шагами | lease/revision/current/resource/final publication fences | Атомарный отказ старой операции, корректная retirement/cancellation, отсутствие эффектов в новом allocation |

Original stage map переиспользован из [ACTOR_ARCHITECTURE_AUDIT](../ACTOR_ARCHITECTURE_AUDIT.md). Для неизвестного допуска конкретной операции нужны её реальные wrapper/kernel/notify proofs; таблица стадий одна этого не доказывает.

## Начальная карта production gates

| Граница | Наблюдаемый source contract | Ограничение вывода |
|---|---|---|
| G_Cod1GscActorReadPhase, native frame | E0303: native context после BEGIN до EXCLUSIVE, открытый current R237 frame, busy RUNNING Session, Session/logical/physical/generation совпадают;nativeStage запечатан | Receipt чтения переиспользуется командным lease; это не универсальное разрешение всех фаз или вложенных операций |
| ActorPhaseCommandCurrent | Предыдущий committed tick, закрытый/unpoisoned face owner без queued notes, generation/resource/header identity; scripted cadence отдельно | Допуск command-only stage к закрытой previous row в live native VM; открытый partial frame требует своего same-tick owner |
| ActorGenericCore: direct/same-tick | Direct sparse transaction только при tick==now и действительном provider/closure; fallback deep clone сохраняет полные owner/final fences | Совпадение времени не заменяет ресурсное/notify полномочие |
| ActorGenericCore: previous-tick | Look state-only; explicit command stage с ActorPhaseCommand lease; затем selected-clock guard494 | Исходное состояние доE0299: named classifier ограничивал RESTART/KNOB. E0299 заменяет этот список типизированной operation boundary и prospective provider closure; компонентный срез квалифицирован, actual GAME приёмка продолжается |
| ActorFaceFrameCanMutateProposal | Проверяет ресурсы, mount exclusion, poisoned/count/tick/runtime/catalog/identity/lease и scripted closure | Не требует closed frame во всех same-tick случаях; нельзя заменить его универсальным запретом open либо универсальным допуском при count0 |
| FaceFrameDrain | Принятая note receipt потребляется сразу; packet/current/owner fence; invalid callback может poison только старого владельца | Глобальное сохранение/очистка всех notify не заменяет точную семантику command cancellation |
| Generic currentFence | Проверка phase до и после внешнего current callback, immutable request/owner snapshots, actor/entity/revision; staged publish | Guard494 относится к выбору пути до этого fence; его удаление не восстанавливает недостающие права команд |
| Scripted/Generic/locomotion/face selectors | Разные mutator function pointers/resource domains, специализация может перехватить один и тот же ordinal | Тест одного pure helper либо искусственный Generic fallback не доказывает фактическую production dispatch цепочку |

Источники: [native frame](../../../src/game/gsc_host/g_cod1_native_thread_frame.inc), [phase lease](../../../src/game/gsc_host/g_cod1_actor_phase_command.inc), [classifiers](../../../src/game/gsc_host/g_cod1_actor_phase_command.h), [Generic transaction](../../../src/game/gsc_host/g_cod1_actor_generic_host.inc), [frame/notes](../../../src/game/gsc_host/g_cod1_actor_face_frame.inc), [pose read](../../../src/game/gsc_host/g_cod1_actor_pose_read.inc).

## Охват семейств

Проверять CLEAR/SET/KNOB/KNOB_ALL/restart и все FLAGGED варианты; не только команды с notify runanim. Добавить фактические Scripted/locomotion/general/face/eye/Look consumers, изменение параметров и узлов, повторное назначение/остановку цели, mounted/detached MG и общий current-pose/query контракт. Отдельно установить, какая часть каждого setter действительно меняет веса/phase/скорость/cursor/ancestors и какая часть требует обращения к ресурсам/внешнему коду.

Для каждого семейства фиксировать actual VM descriptor→Session/provider→mutator/kernel, требуемые ресурсы, допустимую фазу/состояние строки, reads/writes, notify/cancellation owner и исходное доказательство. Использовать covered/fixed/BLOCKED/UNVERIFIED; registered descriptor или текущее return0 не означают оригинальный допуск/запрет. Пересекающиеся команды могут иметь полноценную оригинальную семантику: текущий disjoint-only допуск не объявлять окончательным original contract. До квалификации необходимые guards сохраняются.

## Проверки и результат следующей части

Первый рабочий срез: сопоставить общие gates с фактическими семействами и сохранёнными оригинальными command/clock/notify proofs; использовать user logical7000 failure как обязательный исходный контроль. Далее реализовать достаточное общее правило через проверенные phase/row/operation права, если доказательства позволяют. Не ограничиваться добавлением FLAGGED_ALL в перечисление и не переставлять VM после актёров ради допуска.

Компоненты должны исполнять реальные dispatch/transaction/kernel пути с реальными ресурсными witnesses. Покрывать смысловые границы: ранняя команда, same-tick, mixed ready actors, partial/notetrack resume, before/after callback invalidation, notification replacement/cancellation, deletion/reuse/map reset и атомарный отказ. Не создавать формальный полный декартов набор ради количества. Сохранять существующие удачные suites, расширять только по изменённым зависимостям. После production change — GAME compile и релевантные plain/ASan/ABI проверки; после совместимых изменений — одна batch игровая приёмка. Полное Training по действующей политике.

Повторно использовать E0094 ранний state-only Look, E0185 actual Scripted route, E0292–E0296 связанные mutation proofs и E0298 user diagnostic. Их ограниченные domains не превращать в доказательство всех фаз. Не повторять неизменные VPS420s/RDP/menu или успешные suites. Original GSC,50мс/20Гц,Pathfinder,client camera/render и frozen proposals сохраняются.

## E0299 /0297 — первый реализованный component срез

Src23a84d8 заменяет phase method enum списки тремя существующими typed mutator boundaries Generic/Scripted/Face. Previous-row receipt не выдаёт method/resource/notify authority; чистая mutation и prospective actual clock closure остаются необходимыми до final owner publication. Clock/query/noChange и Look own contracts отделены. Same-tick/direct,prepare/partial clock scheduler и selected-clock guard не перенесены.

Actual Generic→Locomotion/Face witnesses61control/91candidate perconfig и retained phase43/Scripted139 PASS plain+ASan;полный FaceFrameClosure/global scheduler в новом компоненте не исполнен. Actual GAME source-correlated,но CA_ACTIVE/UIpause и недоступный desktop/input не позволили пройти logical7000. [E0299/границы](evidence/iteration-0297/README.md). Весь audit **IN_PROGRESS**;remaining partial/notetrack cancellation/resume,later VM/POST/AI/publication,MG/pose и overlapping named domains не приняты. Performance cost review остаётся pending после semantic qualification.

## E0300 /0298 — partial note/command и предел existing yield

14actualfunctions/8cases perplain+ASan исполняют sparseRunFrame/C1XAnimStep→Drain→Generic/Locomotion command→next sparseRunFrame. На realclip166 подтверждены one-note receipt/no redelivery,queued/in-callback command refusal,послеDrain CLEAR/restart/KNOB иsameframe/full0.05dt continuation. Final metadata current refusal не возвращает accepted receipt. Source/dependency equality PASS;productionunchanged. [Scope/receipts](evidence/iteration-0298/README.md).

Это не actual globalVM/publicBeginStep/fullFaceclosure или общий multi-owner/multi-notify proof. Source/controller source.claim/current остаются отдельным authority;vm_running не разрешает произвольные reentry.

**CONFIRMED YIELD_GRANULARITY_MISMATCH:** original GAME2001F41F/F42A проверяетdeadlineпослеpartial+currentVM и2001F2E6 сохраняеттотжеslot. FoleyDispatchFrame do/while(resume) не принимаетdeadline,CourseClockSteps.next++ выполняетсядоdispatch,expired — послецелогоactor. Поэтому строка budget-resume начальнойматрицы не квалифицирована existing course cursor. Следующий USER-20261210_PARTIAL_COMMAND_YIELD_CURSOR должен сохранять preparedlease/frame/current actor доDONE и возвращатьYIELD2 послеpartial/VM/fences,не повторяяBegin. Instructor/speaking preparation иretirement/reuse требуют явного контракта;синхронный controller service не прерывать механически. [5sourcefunctions](evidence/iteration-0298/SOURCE_REVIEW.json).

Cost review остаётся pendingsemanticqualification;никакогоускорения/2мс acceptance по этим компонентамне заявлено.

## E0301 /0299 — selected sliced coordinator continuation

Generic private C1ActorClockContinuation иsame-index return2 послеpartial/currentVM исправляют coarseyield в existing instructor/speaking coordinator. Lease/epoch/time/previousTime/frame/runtime/catalog/notifyidentity/catalogreceipt/resources/current-provider signature сохраняются иперепроверяются;node revision можетзаконноизменяться. Сохранённыеcallbacks черезold pointer не вызываются;incoming provider долженсовпадать. Prepared tree неготовитсяповторно. Refusal/DONE очищаютreceipt;committedretirement сохраняетстарыйbounded домен.

2control/35candidate perplain+ASan,actualfunction/compileinput equality,GAME60TUs/ABI77-59 PASS. Clock/VM/lease/role services иminimalrecordlayout вновомtest authored,неactualwholeGAME;E0300 realsparseclock/Draincomposition reused unchanged. [Scope](evidence/iteration-0299/README.md).

**Remaining:** MOODY_END/JUMPER_END не несутpartialdeadline;проверитьactualprepare/end/resume ипротянуть shared receipt/return2 вреальноslicednativecallers. Не расширятьsynchronouscontroller/source.claim инеизобретатьmissiongates. Fullglobalphase/mixedreadiness/laterVM/POST/AI/publication/MG/pose/game/cost review остаются IN_PROGRESS. No performance/2мс claim.

## E0302 /0300 — remaining native end consumers

Два оставшихся native end-потребителя используют E0301 continuation. Исправлено сворачивание result вboolean вswitch иMoody selector;return2 сохраняет nativeStage. Между completed phases следующий owner fresh;внутриpartial сохранён oldowner. Legacy/controller/source contracts неизменны. Privatecursor field rename не меняетlayout. [Scope](evidence/iteration-0300/SOURCE_REVIEW.json).

Control3/candidate14 perplain+ASan,actualfunction/for-loop/compilerinput equality,GAME60TUs/ABI77-59 PASS. В новомcomponent clock/VM/lease/roles/layout authored;initialNativeBegin Sessiongate не исполнен. E0301 shared9functions/35case proof иE0300 realsparseclock reusedunchanged. Sliced actor-clock continuation TESTING до coupledgame;общаяphase authority не закрыта.

Далее actual mixed rows иreachable current/exclusive/POST/AI/publication/query authority,с разделением globalphase/per-row readiness/operation/source/resource/notify. Unknown rows явно UNVERIFIED/BLOCKED. CanSee/constructed-owner blockers без новых данных не повторять. После семантики — quantitative cost review с original reference;no speed/2мс claim.
