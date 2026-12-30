# E0033 / NGR-0117A: actual admission dependency census

Source-only аудит parent `4b649ac19d6c2be2db0ee2076ba4fb2479d5b8da`, production src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a`. Выбран новый полный **cold privacy-root** component. Production patch, native jobs или измерения стоимости этим аудитом не выполнялись; E0032 REJECTED не пересматривается.

## Что уже actual и что остаётся fixture

[Machine-readable census](source-census.json) сохраняет exact raw source hashes, LF/UTF-8 body hashes, file/line references, тела и прямые lexical call edges. Повторно прочитаны actual compiler Includes уже завершённого E0032 control CPU-quiet build: десять исходных admission/registry bodies действительно находятся в двух включённых fragments и точно совпадают с текущим production. Это readback старой compilation, не новая compilation или повтор её runtime.

| Участок принятого FACE стенда | Реальная граница |
|---|---|
| GoalLease | Уже actual: GoalLease, LeaseValid, LeaseRecordsValid, MapAvailable, RefEqual, EntitySameAllocation. Локальный memset — CRT/intrinsic. MapEntities остаётся scalar fixture |
| GoalBuffers | Уже actual GoalPrivate, GoalBuffers, Arguments и Overlap; BF wrappers лишь наблюдают вызовы/удаляются в quiet |
| EntityStorageProtected | SET fixture: size0→0, иначе только ActorGenericPrivate; полный actual root отсутствует |
| GoalHost | Fixture table реального типа/размера, но method initializer нулевой; actual getter содержит ActorGoalInvoke |
| GenericPrivate dependencies | Само тело actual, но LocomotionPrivate защищает только header, GenericClipRanges возвращает0, FACE privacy заменена явным EF subset |
| EF FACE subset | Actual FaceTagPrivate/LookPrivate и frame array/face resource header; полноценные Scripted/Jumper/Frame-workspace/dynamic FACE resource guards этим не устанавливаются |

Четыре SET fixture тела дополнительно точно найдены в фактически включённом final generated fragment. Остальные cuts имеют exact fixture source/body references. Исходные [float](../../../../../tools/tests/run_actor_float_query_test.py#L43) и [Eye](../../../../../tools/tests/run_actor_eye_query_test.py#L72) builders объясняют actual extraction. Называть GoalLease новой реконструкцией или его BF wrapper упрощённой реализацией было бы неверно.

## Полное новое source замыкание

Для шести census roots найдено98 source functions в67 files и отдельная CRT memset boundary. [StorageProtected](../../../../../src/game/gsc_host/g_cod1_entity_host.c#L927) имеет87 transitive source functions, GoalBuffers —91, GoalLease —7 плюс CRT memset. Это статический overapproximation всех lexical branches, **не число runtime calls, не machine-code count после LTCG и не измерение стоимости**. Q3_VM реализация memset в bg_lib.c явно не принята за native MSVC implementation. Unresolved lexical call names не осталось.

Storage root объединяет placed/BSP seal, factory/player lifetime/disconnect, classname/entity links/model/attachment, deletion, controller/normal/script state/hints/fresh, turret/animation, item/ammo/yaw/start-origin и authority/entity facade ranges. Внутри turret ветви находятся Generic/Look/Immediate/Unmounted, native storage, собственные и staged bank allocations; внутри Generic — FACE/Scripted/Jumper/Frame-workspace и Locomotion. Замена нескольких верхних функций при фиктивных нижних predicates вновь оставила бы ту же исследуемую границу.

Все рассматриваемые predicates читают адреса/размеры/состояние владельца; host getters возвращают static const tables и не вызывают записанные в них methods. В GStorage subtree не обнаружены FS/trap/Current/allocator вызовы. [TurretClipRange](../../../../../src/game/gsc_host/g_cod1_turret_animation_bank.inc#L18) умеет строить extent при build!=NULL, но приватные пути через BodyPrivate/GenericClipRanges/BankPrivate передают NULL; этот setter режим не является эффектом privacy query. Getter table method pointers — data references, не call edges и не исполнение host API.

Tarjan SCC нашёл98 одноэлементных компонентов и **ноль recursive SCC/self edges**. В частности, GenericPrivate→FacePrivate не возвращается в Generic/Storage/GoalBuffers. Source graph не содержит косвенного callback. Это не гарантия для raw corrupted pointer chains: два unbounded data walks — [actorFaceActive45](../../../../../src/game/gsc_host/g_cod1_face_frame_workspace45.h) и [cod1FaceTagResources](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L62). В static cold состоянии их heads NULL. Loco count равен0, stage NULL; clip/body pointers NULL, поэтому loops по decoded bones пропускаются. Остальные loops ограничены capacities, 42+2 clips, 2×21 slots или8 model parts. Cold termination не зависит от epoch guard, разрывающего рекурсивный call cycle: такого цикла в source нет.

## Наименьшая полезная новая полная граница

Предпочтён standalone console main, связанный со всеми60 freshly compiled production GAME objects. Entry — публичный G_Cod1EntityStorageProtected. Он получает настоящие definitions, private globals, nested layouts и ненулевые static initializers/facades из actual translation units без ручной копии87 функций или заменённых leaf methods. Cold означает «до GAME startup/world initialization», а не «все bytes нули».

Нужны actual GAME build recipe/macros/x86 ABI, compiler/linker/library identities, per-TU Source/Includes, hashes60 objects+main+EXE и raw flags. Plain сохраняет штатные /GL+/LTCG; ASan удаляет их только как объявленное sanitizer отличие. Header/type layouts не восстанавливаются по предполагаемым offsets: применяются actual headers/objects. Полнота source/object/link и отсутствие source changes должны проверяться до/после запуска. Этот выбор даёт P0 component stage; NGR-0117 warm provider/cost остаётся отдельной частью.

Main не запускает dllEntry, GAME init, VM/Session, Current или методы facade; syscall installation/import не требуется этому source subtree. Возможный неожиданный import/crash нельзя лечить fixture leaf, возвращающим успех. Runtime source/receipts/exit/ASan должны подтвердить конечные probes; данный документ сам этого ещё не подтверждает.

## Точная семантика probes

GStorage — **membership predicate**, а не public memory-admission API. NULL+nonzero, overflow policy, Actor/Sentient/entity/client/level protection находятся также в [GoalPrivate](../../../../../src/game/gsc_host/g_cod1_actor_goal.inc#L4). Нельзя автоматически перенести эти ожидания в standalone GStorage. У него size0 возвращает0; внешний valid local/heap span не становится разрешением dereference только потому, что membership false.

EntityHost/Access/Control, Link, AttachmentQuery, WeaponClassname, YawMotion, Turret и authority facade spans прямо покрыты соответствующими actual predicates. GoalHost table защищена **upstream GoalPrivate**, а не GStorage subtree: произвольный public facade не обязан давать positive GStorage result. Expected classifications, exact sizes и end/interior overlap следует закрепить по этим source boundaries до runtime.

Cold component не заполняет actor registry, original bank/cache, dynamic stage или retained operations. Поэтому successful full actual link/probes не устанавливают warm resource privacy coverage, её CPU cost, полный GoalBuffers допуск, VM/Session authority, original numerical animation equivalence, dynamic frequency, player/campaign lifecycle или full server tick. Дальнейший check elision этим этапом автоматически не разрешается.
