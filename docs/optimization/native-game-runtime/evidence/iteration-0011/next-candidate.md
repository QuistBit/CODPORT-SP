# Следующий кандидат: одна private FACE composition

Read-only proof для source HEAD `0398466138b0784ed67fa76796e18c5729fd821a`. Production patch и новые процессы сборки/измерения в этом аудите не выполнялись. Это новый ограниченный P1 кандидат, а не повтор E0007 либо typed FaceFrame. Доказана избыточность копии; ускорение и приёмка кандидата пока не доказаны.

## Единственный источник и все потребители

В [`C1FActorTagCall:25–46`](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L25) одновременно хранятся `actorBefore.modelComposition` и отдельная `composition`. Actual entry единственный раз присваивает полный `actorBefore` при capture [:223](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L223), затем присваивает `c->composition=c->actorBefore.modelComposition` [:231](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L231). Других production записей в эти два значения после capture нет.

Поиск `C1FActorTagCall` по всему `src` ограничивает потребителей FACE tags и source tags. Все чтения отдельной composition находятся в одном файле:

| Потребитель | Чтение и необходимый инвариант |
|---|---|
| [Current:114–116](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L114) | Сравнивает modelCount с descriptorCount; затем сохраняет полное actor/entity equality и generic owner check. |
| [Resource:135–139](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L135) | Полный byte key для cache hit; bounds descriptorCount 1–8 и private stage guard. |
| [Resource:146–157](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L146) | Count, model/tag strings, constructor count и независимая копия key в опубликованный slot. |

`ActorFaceQueryBones` читает `actorBefore.dobj` и передаёт `&actorBefore` в const `ActorPronePosePacket` [:189–199](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L189). [Source channels:5–31](../../../../../src/game/gsc_host/g_cod1_actor_source_tags.inc#L5) читает snapshot для prone packet, меняет только resource mapping cache/output и вызывает прежние Fence; composition не меняет. [Actual prone helper:4–10](../../../../../src/game/gsc_host/g_cod1_actor_prone_pose.inc#L4) имеет const actor input и пишет только local state/output. Отдельных source-pose writers/consumers удаляемого поля нет. Test-only dense shadow добавляет свои observation поля, но не composition writers.

## Lifetime и точный объём замены

Допустимая замена — удалить **только** member `C1FActorTagCall.composition` и лишнее присваивание, читать `c->actorBefore.modelComposition` (либо local const pointer на этот member). Это заимствование собственного immutable snapshot, не live `cod1Actors[index].modelComposition` и не новый сохранённый pointer. Shared/public интерфейс не меняется. `C1FActorTagResource.composition` остаётся отдельной owned cache key: resource переживает call и не может заимствовать его snapshot.

Во время FS/current callbacks call и snapshot остаются allocated. [Private guard:75–77](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L75) защищает весь actual call; [Reset:80–87](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L80) освобождает published list, но сохраняет active call/staging до [outer unwind:257–259](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L257). Все Fence, serial/lease/revision guards и полное сравнение snapshot с live actor сохраняются. После callback, изменившего live composition/owner, должна остаться прежняя семантика отказа. Произвольная запись private snapshot через угаданный C pointer не является admitted public API; прямые fixture calls с искусственно расходящимися двумя копиями не задают contract actual entry.

Тип composition — [`uint32_t` count и восемь descriptors](../../../../../src/game/g_cod1_actor.h#L197); каждый [descriptor содержит только два char[128]](../../../../../src/game/cod1_dobj.h#L23). При используемом MSVC x86 это 2052 байта без внутреннего padding. Значит одинаковы не только активные descriptors, но и все unused descriptors/string tails, участвующие в прежнем full `memcmp`. Кандидат обязан оставить полный key/sizeof сравнения, count bounds и cache publication. Уменьшение `sizeof(C1FActorTagCall)` проверяется компилятором отдельно: структура имеет alignment, поэтому оно не обязано равняться 2052. Текущий принятый replay печатает call size 19736.

## Конечный проверяемый следующий шаг

Подготовить изолированный candidate только в FACE private layout/reads. Mechanical fixture updates нужны в [`FaceWorld:165–167`](../../../../../tools/tests/actor_face_owner_test.c#L165) и [`FRWorld:106–110`](../../../../../tools/tests/actor_face_resource_test.c#L106), где сейчас заполняется удаляемый member. Actual layout extraction должно следовать production; нельзя оставлять тестовую запасную composition либо переключать проверяемую реализацию.

До принятия обязательны:

1. Control и candidate проходят полный FACE resource replay 468 cases, quiet и MSVC x86 ASan; warm post-Resource Reset/refusal, все O/R/C faults, post-Create failure, allocation failures/unwind и retries сохраняются. Existing FACE owner и central suites остаются PASS.
2. Полная GAME compilation с actual source-pose includes подтверждает всех consumers; доступные остальные модули собираются по принятой процедуре. Strict source-dependency/binary/resource manifests связывают каждый вариант с точными исходниками. Зафиксировать actual call size и allocation bytes; количество allocations/Fence и cache semantics должно сохраниться.
3. Сопоставимые paired A/B и B/A, восемь пар на warm/cold × 1/32 owners, один toolchain/CLI/iterations и exact receipt gates. Сохранить CPU, wall, peak memory и raw logs; одинаковые accepted/checksum/resource receipts. Отдельно учесть final Reset и warm prefill, которые входят в whole-child measurement.
4. Не объявлять весь public Matrix entry либо GAME tick измеренным: replay содержит synthetic template copy и controlled FS/authority leaves. Переход на меньший call меняет стоимость этой копии; вывод ограничен production component seam. Нет основания утверждать ускорение оригинальной GAME либо достижение 2 мс.

Наличие подтверждённой private дубликации позволяет перейти от baseline к небольшому production experiment. Если paired данные не подтверждают полезный эффект либо появляется существенная регрессия, сохранить решение и восстановить control; не расширять fixture ради продолжения того же подхода.
