# FACE resource acquisition: lifetime и reentry

Статический аудит относится к HEAD `0398466138b0784ed67fa76796e18c5729fd821a`. Production не изменяется. Цель нового replay — actual `ActorFaceTagRead/Resource`, действительные Current/Fence и private staging/unwind с принятыми original model/parts. Полный sampler/clock/Session, GAME tick и campaign этим scope не подтверждаются. [Предыдущий конкретный план](../iteration-0010/next-face-resource-replay.md)

## Порядок production входов

[`G_Cod1ActorFaceTagMatrix:212–239`](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L212) сначала проверяет внешние buffers, busy/operation/exhausted и time, выделяет собственный call, получает lease, копирует actor/entity/generic header и composition, затем публикует active operation. Sample/clock остаётся отдельной границей. Перед resource acquisition вызывается Fence; после возврата Resource — ещё один Fence **до** обращения к `r->full` и tag lookup.

[`Current/Fence:102–119`](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L102) сохраняет serial/resource/clock/map/lease/time/buffer guards, полные actor/entity snapshots и generic header **до** notify identity. Fence — Current, внешний current, повторный Current. [E0008 proof](../iteration-0006/face-owner-boundaries.md) не превращает controlled readiness/storage/Session leaves нового replay в реальные authority providers.

[`ActorFaceTagResource:132–158`](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L132) сначала ищет опубликованный resource по epoch и полному composition. Cache hit не выделяет память, не читает FS и **не содержит собственного Fence**. Это private helper с outer pre/post fences; stale-owner direct cache call не обязан самостоятельно отказывать. Если внешний callback после cache hit сбрасывает resource, outer Fence отказывает до последующего dereference.

Cache miss требует descriptorCount 1–8 и отсутствующего stageResource. Для каждого descriptor проверяются bounded model/tag strings, читается `xmodel/...`, реальный `C1MR_DecodeModel` даёт LOD parts name, затем читается `xmodelparts/...`. После всех reads выполняется production `C1AD14_Create`, Fence и проверка пустого slot->full. Commit `slot.epoch/composition/full` и вставка в global list идут без внешнего вызова между ними. Затем c->stageFull и c->stageResource обнуляются: ownership передан map cache.

## Read и private размеры

[`ActorFaceTagRead:121–130`](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L121) всегда вызывает FS open первым. После open — Fence, затем length 1…16 MiB и ненулевой handle. Буфер calloc публикуется как c->readBuffer/readBytes до FS read. После read — Fence; лишь при успехе `*size = n`. Затем ненулевой handle закрывается и выполняется последний Fence, даже если предыдущая стадия отказала.

`*size` — private staging field (`modelBytes[i]`/`partBytes[i]`). Close либо его последующий Fence могут отказать уже после записи размера, поэтому NULL result **не обязан** сохранять исходный private size. Критерий — отсутствие stale внешнего результата/resource publication и корректный unwind, не неизменность этого private поля.

После failed read Fence буфер может быть освобождён до FS close, а c->readBuffer ещё хранит его адрес до конца функции. [`ActorFaceTagPrivate:58–77`](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L58) проверяет этот диапазон арифметикой overlap и не читает freed payload. Такой retained private range сам по себе не доказывает UAF. Повторный free local p безопасен благодаря присвоению NULL. Нельзя заставлять fixture читать freed bytes ради искусственного counterexample.

Неподходящий length/handle либо allocation failure может дать только open/close fences без read. При ненулевом handle close всё равно нужен. Source sites задают порядок событий; полномочия фактической ENGINE FS/Session не объявляются проверенными только из-за mock trap callbacks.

## Кто освобождает память

| Объект | Создание, передача и освобождение |
|---|---|
| C1FActorTagCall | Outer calloc:219, outer free:259. Active call/private state живёт до unwind. |
| Raw model/parts buffers | Read calloc:124. Failed Read освобождает local buffer; успешные raw pointers принадлежат c->models/parts и освобождаются outer done:258. |
| Resource slot | calloc:143, c->stageResource до commit. При ошибке outer free:258; после commit global list до ActorFaceTagReset. |
| Decoded full resource | `C1AD14_Create` публикует только complete object в c->stageFull. Failed constructor освобождает частичные allocations. После успешного Fence ownership переходит slot->full; до этого outer C1AD14_Free:258. |

[`C1AD14_Create/Free`](../../../../../src/qcommon/cod1_actor_dobj_pose14.h#L8) владеет assembly и raw bind skeletons. [`C1AT14_CreateInner`](../../../../../src/qcommon/cod1_actor_tags14.h#L14) копирует model/parts metadata и строит topology; [`C1AW14_Decode`](../../../../../src/qcommon/cod1_actor_world14.h#L11) владеет decoded skeleton. Resource не заимствует raw read buffers после завершения Create, поэтому outer освобождение исходных bytes не инвалидирует cache.

Для успешного четырёх-descriptor resource miss есть восемь open/read/close, 24 Read Fence и один post-Create Fence. Только этот Resource scope содержит 15 owned allocation sites: slot1, raw buffers8, C1AD1, C1AT1 и C1AW4. Actual outer call добавляет ещё один allocation; full Matrix имеет ещё три внешних Fence sites и отдельный sample/provider work. Warm private Resource hit не имеет этих FS/allocations/Fence. Counters только видимых Read/Resource calloc sites не означают весь library allocation total.

## Reset, public reentry и fault injection

[`ActorFaceTagReset:80–87`](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L80) сначала retires per-actor bone resources, меняет serial либо ставит exhausted при UINT64_MAX, освобождает только опубликованный resource list и оставляет active busy/operation/private staging до unwind. Reset не освобождает call и его незавершённые models/parts/stageFull/stageResource. Последующий Current видит serial/exhausted mismatch; outer done освобождает собственное staging и очищает busy/operation только если operation всё ещё принадлежит этому call. [Actual outer cleanup:257–259](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L257)

Повторный **public** FaceTagMatrix при active busy/operation отказывает на:215 без выделения нового call и без отмены outer operation. Прямой вызов private Fence либо Resource из callback имеет другой, не опубликованный API contract и не должен подменять проверку public reentry.

Raw запись callback по c, свободный free(c), подмена operation/private pointer или принудительное изменение slot metadata — adversarial fixture injection, а не автоматически достижимая операция через public GAME. В частности, [`RuntimeActorDeleteIdle:8–13`](../../../../../src/game/gsc_host/g_cod1_entity_delete_runtime_actor.inc#L8) требует отсутствия FaceTagBusy/Operation; обычный selected runtime actor delete во время query отказывает. Direct deletion/slot-reuse injection полезна для проверки defensive fences, но не подтверждает, что полный public delete transaction разрешил такое interleaving.

Реальный map/reset lifecycle и реентерабельные provider/current границы должны сохраняться. Snapshot input mutation, resource revision/time/owner change можно моделировать в callback, но в отчёте надо различать исполненный public entry, controlled authority transition и прямой fault injection. Не требовать нового поведения для invalid private call, inaccessible input pointers или модификации закрытых allocations в обход guards.

## Приёмка нового конечного replay

Использовать принятый Foley composition из четырёх models/восьми exact-hash model/parts, 104 bones и TAG_EYE77. Cold path должен выполнить actual decode/create/cache publication, повторный query — прежний resource/topology/tag без FS acquisition. Failure injection на каждом open/read/close и external current boundary должна оставлять правильные handle closes, private unwind и отсутствие stale publication; корректный новый call после unwind повторяется успешно. Map reset во время active stage сохраняет его до owner unwind, опубликованный cache сбрасывается, generation/serial exhaustion не обходятся.

Неизменность внешнего result и отсутствие stale publication важнее ошибочного требования сохранить private size. Не считать overlap-only dangling range memory read. Public nested query и public delete refusal проверяются отдельно от fault injections. Сохранить accepted E0008 source guards; C/runner extraction должна показывать actual production bodies и actual layouts. Readiness/clock/Session/full storage leaves, если controlled, явно перечисляются.

Counted и quiet серии отделяют cold acquisition от cache hit, FS operations/Fence/allocation scope от полного тика. В quiet hot loop отсутствуют observation writes и poison; source/header/binary/resource manifests и strict dependency gate E0012 сохраняются. Production кандидат допускается только после продемонстрированного дефекта либо измеренного обоснованного изменения и решения root. В этом статическом аудите такого кандидата нет; builds/timing jobs не запускались.

## Read-only review нового fixture

[`actor_face_resource_test.c:118–129`](../../../../../tools/tests/actor_face_resource_test.c#L118) повторяет только outer pre/post-Resource Fence и tag lookup; cleanup извлекается из actual outer `done`. Call выделяется отдельно и заполняется полной копией fixture template, а не actual capture/clock selection. Поэтому whole-child measurement включает synthetic template copy и fixture setup, но не полный public Matrix entry. Actual types, Read/Resource/Reset и cleanup исполняются без упрощённой реализации этих компонентов.

В [`runner:36–40`](../../../../../tools/tests/run_actor_face_resource_test.py#L36) allocator observers восстанавливаются после вложенного Float fixture, который сам определяет и затем снимает malloc/free macros. Восстановление находится **до** первого Eye/DObj header parse: иначе library calloc учитывался бы без соответствующего free. Успешный cold-path invariant требует 16 allocations; negative loop отказывает по sites 2–16, не объявляя проверенным отказ первоначального outer call allocation.

[`Functional:145–168`](../../../../../tools/tests/actor_face_resource_test.c#L145) покрывает восемь defensive mutations на каждой из 24 O/R/C границ, post-Create callback и warm post-Resource callback №2, затем valid retry. Последний случай существенен: Reset освобождает уже возвращённый cached slot, а actual post-Fence должен отказать до `Find(r->full...)`. Это проверка lifetime seam; public delete transaction и весь public nested Matrix entry по-прежнему за её пределами.

[`Benchmark:172–185`](../../../../../tools/tests/actor_face_resource_test.c#L172) отключает observation/tracking до setup; quiet macros исключают counters. Warm после prefill выполняет один call allocation/free и два Fence (четыре Current). Cold выполняет 16 allocations, 27 Fence (54 Current) и восемь O/R/C. Перед каждым cold query вызывается Reset; финальный Reset входит в whole-child CPU, но исключён из опубликованных operation counters. 32 actor owners используют один composition/resource, что не подтверждает масштабирование списка из 32 различных compositions. Эти статические counts не являются измерением ускорения; canonical/ASan/strict-manifest и timing results публикует root отдельно.
