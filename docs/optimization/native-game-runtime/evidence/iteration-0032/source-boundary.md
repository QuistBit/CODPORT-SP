# E0034: публичный lifecycle и граница warm initialization

Source-only map parent `4a474499019ac548309ae6dfe01a0556d9a74abe`, src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a`. [Machine census](source-census.json) сохраняет58 selected source bodies из32 files с raw/body hashes, точными references и direct lexical calls. Это phase map, не exhaustive whole-GAME graph, runtime/import trace или измерение стоимости. Production/test sources и native jobs аудит не менял.

## Минимальный самостоятельный этап

Допустим новый pre-ready ordinary-entity identity component на полных60 actual GAME objects: настоящие MapBegin/MapReady/MapEnd, G_Spawn/G_InitGentity/G_FreeEntity, Capture/SameAllocation и повторное использование слота. Это отдельная P0/P6 граница после cold E0033. Warm Actor/Generic/GetEye этим не подменяются.

С root отдельно согласован **GAME-prefix fixture** из трёх public fields по [G_InitGame](../../../../../src/game/g_main.c#L1434): `level.gentities=g_entities`, `level.clients=g_clients`, `level.num_entities=MAX_CLIENTS`. Это GAME-owned bootstrap fields, **не ENGINE-owned inputs и не исполнение полного G_InitGame**. Применяется один раз в холодном процессе, где entity/client arrays действительно static-zero; time/start остаются0. Прочие `level`/entity/private Actor/Generic/map-profile поля вручную не заполняются. Все birth/free/reuse/generation writes выполняет производственный GAME.

MapBegin/End не очищают `g_entities`, `g_clients` и не возвращают `level.num_entities` к MAX_CLIENTS. Поэтому нельзя повторно обнулить count поверх живой старой таблицы и назвать это новой картой: настоящий G_InitGame дополнительно очищает arrays. Последующие проверки должны использовать actual Free/Spawn и явно сохранять допустимый count/состояние; no manual entity memset.

## Последовательность и authority

| Фаза | Actual owner/условия | Доступность данного этапа |
|---|---|---|
| [EntityMapBegin](../../../../../src/game/gsc_host/g_cod1_entity_host.c#L215) | Campaign retirement, owner-aware cleanup, pool/resource resets; epoch увеличивается без wrap, ready сброшен | Можно исследовать actual no-owner path; возможные error/import branches не заменяются успешными stubs |
| [MapReady](../../../../../src/game/gsc_host/g_cod1_entity_host.c#L249) | Active finite epoch **и actual CoD map flag и SP gametype** | Вызывается, но ready должен остаться false; API не создаёт профиль карты |
| [G_Spawn / G_InitGentity](../../../../../src/game/g_utils.c#L435) | Canonical arrays/count; реальный inuse/slot и Born generation | После объявленного prefix; actual RNG owner cold LEGACY0, без ручной policy установки |
| [Born/Capture/SameAllocation](../../../../../src/game/gsc_host/g_cod1_entity_host.c#L281) | Canonical entity pointer/slot, active epoch, generation, not-retired, count/inuse | Identity-only helpers предназначены также для фазы **до** MapReady; Capture не выдаёт VM/Actor capability |
| [G_FreeEntity](../../../../../src/game/g_utils.c#L575) | Capture old key, Unlink callback, повторная проверка полного key, checked cleanup, затем clear | Настоящее free/reuse и stale-reference regression; raw generation writes не нужны |
| [ActorReserve](../../../../../src/game/gsc_host/g_cod1_actor_registry.inc#L380) | Current unowned SP allocation, map/profile, nonnegative time, pool/backmapping/serial и отсутствие RTCW actor state | Positive admission BLOCKED; нельзя вручную установить private map flag или lease |
| Native actor data | Public InitializeLocalDefaults/InitializeNativeData работают после current provisional actor lease; finite pose/native flags, pure commit | Не заменяют недостающий Reserve/world admission и не создают original INIT/Session authority |
| Generic/pose/GetEye | Ready map, resources/receipt, actor native data+DObj/clock/Generic and reentrant fences | BLOCKED вне pre-ready component |

[MapEnd](../../../../../src/game/gsc_host/g_cod1_entity_host.c#L254) выполняет checked cleanup и деактивирует owner; публичный MapEpoch затем возвращает0. Следующий Begin использует монотонный внутренний epoch, а не переиспользует предыдущую map identity. Exhaustion/MAX ветви должны сохраняться в source; finite standalone run не доказывает их runtime достижимость.

## Два объявленных ENGINE imports

После настоящего `dllEntry` standalone dispatcher может обслуживать только:

- `G_LOCATE_GAME_DATA`: actual [trap wrapper](../../../../../src/game/g_syscalls.c#L136) передаёт `gentity_t*, int count, int entityStride, playerState_t*, int clientStride`; [SV_LocateGameData](../../../../../src/server/sv_game.c#L283) только сохраняет эти пять bindings. Canonical arrays, strides/count и context проверяются. При cold LEGACY0 новом слоте Locate вызывается **после увеличения count, но до G_InitGentity/Born**: identity нельзя требовать внутри этого callback.
- `G_UNLINKENTITY`: actual [wrapper](../../../../../src/game/g_syscalls.c#L367) передаёт `gentity_t*`. [SV_UnlinkEntity](../../../../../src/server/sv_world.c#L185) сбрасывает linked и **также** вызывает [SpatialDropSlot](../../../../../src/server/sv_cod1_spatial.inc#L29), прежде чем проверить world sector. Ограниченный no-op faithful только для уже-unlinked ordinary entity без server spatial record и sector; это не general ENGINE unlink implementation. Actor/DObj/link state сюда не включается.

Varargs читаются в точных promoted types по wrapper ABI, не generic intptr_t только по совпадению x86 размеров. Каждый другой command, linked/spatial owner или неожиданный cleanup/error trap — fatal unsupported boundary, не успешный no-op. Source no-owner resets избегают SceneReset imports, пока actual DObj/spatial/ammo/vehicle/loop owners отсутствуют; runtime должен подтвердить именно объявленный import set, не предполагать его.

Header ABI проверен отдельно: actual g_syscalls object использует609A context с g_public revision541A, main — default header. В обоих исходных enum source-derived значения совпадают: Locate17, Unlink33. Census сохраняет hashes обоих headers и exact callback/varargs signature; это не выбор opcode по наблюдённому runtime. Cold RNG policy0=LEGACY, не FRESH_SP1; исходники MapBegin/End не выдают fresh RNG capability.

Для reentry разрешён one-shot callback сценарий: внутри outer Unlink выполнить actual nested **G_FreeEntity→G_Spawn**, затем проверить, что outer Free не очистил replacement generation. `G_Cod1EntityFree` один не подходит: он очищает sidecar ownership, но не делает entity.inuse=false и не повышает generation. Generation меняет Born. Проверка не называется raw slot-generation fault, в отличие от прежних fixtures.

## Почему warm путь пока не поддержан

Actual [G_Cod1MapSpawnBegin](../../../../../src/game/g_cod1_mapspawn.h#L31) получает mapname через ENGINE cvar, открывает оригинальный BSP, проверяет `IBSP` version59 и только затем меняет private `g_cod1MapEntities`. Это вызывается из настоящего SpawnEntitiesFromString. Три prefix fields не заменяют BSP/entity-token/configstring/FS/cvar bootstrap и не дают SP готовую карту. Прямого public setter для этого флага нет.

Далее нужны genuine allocation/Actor lease, actual model registration/server DObj/spatial imports и resource epochs. [GenericBuild](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc#L184) требует настоящие sealed turret/ATR receipts. [PlacedCurrentResourcesLoad](../../../../../src/game/gsc_host/g_cod1_actor_placed_init.inc#L4) требует уже загруженный Generic unmounted bank в реальном spawning; текущий explicit owner ActorGenericLookLoad находится в authored misc_mg42 spawn path. Нельзя создавать Training-only bank fallback или fabricated resource epoch ради стенда.

Placed/factory bootstrap затем требует реальный Runtime/Session/program/task/storage/current/certificate lifecycle; canned success certificates не допускаются. [LookScope](../../../../../src/game/gsc_host/g_cod1_actor_look_host.inc#L19) проверяет ready map, SP map availability, animation receipt, source/lease и tick; FaceCurrent дополнительно требует DObj/model/Generic snapshots. Source caller/Session fences не исчезают от того, что все GAME objects уже связаны.

Для будущей warm части потребуются оригинальные BSP/entity stream, ATR/clip banks, model/modelparts/topology и GSC/aitype resources, а также реальные ENGINE model/spatial/FS/cvar и Session contracts. Само отсутствие GPU не блокирует эту серверную работу; текущий блокер — поддержанный bootstrap/import/authority boundary. В данном этапе original assets не требуются, original GSC не меняются, warm cost/GetEye/full initialization/campaign/server tick не объявляются проверенными.
