# Границы серверного bone provider

Статический аудит E0006 относится к исходному коммиту `32f213b0045bd21b65224c41e13ba5073b856975`. Производственный кандидат на момент аудита отсутствует. Проверки ключей и владения сохраняются. Новые измерения CPU, wall и памяти относятся к отдельному результату replay.

## Внутренний участок без callback

`ActorGroupTagBank` и `ActorGroupQueryBones` выполняют синхронные операции над принадлежащими GAME ресурсами, ключами, входами и костями. Внутри этого участка отсутствуют вызовы `current`, GSC, FS и trap. Зависимости `C1AUT14/C1ALT14_Bank/Nodes`, `C1AST14_SampleBones`, `ActorServerBonesFor`, DObj Plan/Build/World также не вызывают GAME. Создание пустого binding использует CRT `malloc`. [Bank](../../../../../src/game/gsc_host/g_cod1_actor_group_bones.inc#L28) · [Query](../../../../../src/game/gsc_host/g_cod1_actor_group_bones.inc#L48) · [Семплирование](../../../../../src/qcommon/cod1_actor_sample_bones14.h#L108)

Успешное создание отсутствующего binding даёт одно выделение. Повторный запрос с действительным binding обходится без выделения. При смене look revision, turret receipt или epoch существующий binding получает заново построенный банк. Для него дополнительное выделение не требуется. [Перестроение binding](../../../../../src/game/gsc_host/g_cod1_actor_group_bones.inc#L33)

## Ключ и инвалидирование

Ключ костей содержит epoch карты, поколение сущности, владельца дерева, топологию, поколение позы, provider, look/face/scripted/source/jumper revisions и шесть controller floats. Изменение адреса ресурса проверяется независимо от ключа. Сброс очищает четыре слова readiness и заголовок, повышает ревизию и отменяет прежние планы. Неготовые строки pose остаются непрочитанными. [Ключ и выбор владельца](../../../../../src/game/gsc_host/g_cod1_actor_dobj_bones.h#L8) · [Сброс](../../../../../src/qcommon/cod1_dobj_bone_query.h#L24)

Для group providers отдельная ревизия входов учитывает полный lease, gun identity, gun tree, turret receipt/epoch, 98 weights и обе группы фаз. При неизменных метаданных повторный запрос сравнивает 392 байта weights и 168 байт phases. Изменение MG fire phase в том же логическом тике может не менять ревизию generic-дерева. Универсальная замена этих сравнений одним generic revision требует дополнительного доказательства. [Проверка входов](../../../../../src/game/gsc_host/g_cod1_actor_group_bones.inc#L70)

Размещение актёра не входит в model-space cache key. Оно применяется заново при каждом `C1DObjWorldTag`, включая попадание в cache. При готовой целевой кости `plan.count` равен нулю, семплирование и построение костей пропускаются. Получение мировой матрицы сохраняет четыре `C1NSO_Transform`. [План](../../../../../src/qcommon/cod1_dobj_bone_query.h#L55) · [Холодная ветвь](../../../../../src/game/gsc_host/g_cod1_actor_group_bones.inc#L86) · [Мировая матрица](../../../../../src/qcommon/cod1_dobj_bone_query.h#L165)

## Внешние границы владения

Чистый bone helper вызывается между действующими provider fences. Их обязанность сохраняет актуальность actor/entity, поколений, часов, ресурсов и заимствованных входов после разрешённого внешнего вызова.

- FACE проверяет owner до resource lookup, после него и после вычисления матрицы. `ActorFaceTagCurrent` повторно проверяет borrowed reference/name, весь actor/entity snapshot и заголовок дерева. [Current](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L102) · [Fence](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L118) · [Входы вокруг bone query](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L237)
- UNMOUNTED выполняет проверку после подготовки sample, после resource lookup и перед публикацией. [Подготовка](../../../../../src/game/gsc_host/g_cod1_actor_unmounted_tags.inc#L43) · [Ресурс](../../../../../src/game/gsc_host/g_cod1_actor_unmounted_tags.inc#L45) · [Публикация](../../../../../src/game/gsc_host/g_cod1_actor_unmounted_tags.inc#L52)
- TURRET отдельно проверяет подготовку, текущие actor trees и ресурс, затем повторяет fence перед публикацией. [Подготовка](../../../../../src/game/gsc_host/g_cod1_turret_actor_tags.inc#L47) · [Trees и ресурс](../../../../../src/game/gsc_host/g_cod1_turret_actor_tags.inc#L51) · [Публикация](../../../../../src/game/gsc_host/g_cod1_turret_actor_tags.inc#L63)

FS acquisition во внешних provider функциях содержит собственные fences. У FACE `ActorXAnimAcquire` также может согласовать плотное состояние с разреженным экземпляром, прежде чем `ActorFaceQueryBones` получит pose revision. Приёмка чистого group/cache replay не покрывает этот полный участок. [FS FACE](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L121) · [Получение XAnim](../../../../../src/game/gsc_host/g_cod1_actor_xanim.inc#L92) · [FACE bones](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L180)

## Существующее покрытие и следующий опыт

`dobj_bone_query_test.c` уже проверяет 127 физических костей, cold/warm запросы, зависимости дубликатов, отказ построения, старые планы, reset и отдельные cache owners. Его owner checks меняют controller[5], pose и некоторые составные ключи. Поля resource/topology и epoch/entity generation/tree owner в части сценариев меняются одновременно. [Существующие owner checks](../../../../../tools/tests/dobj_bone_query_test.c#L77)

Архивный group test проверяет три provider, обе MG clock groups, смену gun generation, entity generation и look revision. Он использует сокращённые fixture-типы lease/record и требует оригинальные ресурсы. Для нового replay следует явно сохранить границу этих fixtures и независимо проверять значимые cache invalidations, включая смену provider при прежних числовых входах, turret receipt/epoch, gun tree и полной идентичности lease. [Group test](../../../../../tools/tests/dobj_group_provider_test.c#L1)

Конкретная гипотеза для последующего измерения касается готовой целевой кости. Сейчас `C1DObjPlanBone` всё равно создаёт и копирует локальный план с нулевым числом строк. После проверки ключа можно исследовать прямой переход от `C1DObjBoneReady` к существующему `C1DObjWorldTag`. В тёплой ветви план не проверяет дополнительные зависимости, а его выход является локальной памятью. Все input/key checks и численные World guards должны сохраняться. Гипотеза требует отдельного сравнительного замера и тестов cold/warm, stale plans, failure и invalidation. Кандидат в данном аудите не реализован. [Текущий переход](../../../../../src/game/gsc_host/g_cod1_actor_group_bones.inc#L84)

Полный FACE/TURRET/UNMOUNTED resource startup, FS callbacks, внешний owner chain, исполнение GSC и полный серверный тик в этом статическом аудите не выполнялись. Ускорение обработчика или полного GAME по приведённой карте не установлено. Более крупное изменение проверки владения требует производственного provider replay и собственного измерения.
