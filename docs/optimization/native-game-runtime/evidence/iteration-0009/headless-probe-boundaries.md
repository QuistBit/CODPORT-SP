# Границы dedicated graph и pose probes

Статический аудит относится к HEAD `0d9776522aef0bc9b3c65344792e0e3ed02aef1c`. Он описывает существующий код до запуска. Production, оригинальные GSC и защищённые ENGINE/shared/client области не изменяются; фактический результат запуска должен храниться отдельно с binary/config/log provenance.

## Различающиеся владельцы

Обычный campaign owner находится в [`g_cod1_campaign_owner47.h:32–43`](../../../../../src/game/gsc_host/g_cod1_campaign_owner47.h#L32), а не в отдельном campaign_owner.c. `OwnerAdmit` отзывает pending candidate и отказывает при любом ненулевом dedicated, save/restart, legacy selection, несовпадении карты или blocked Session. [`CampaignObserve:154–206`](../../../../../src/game/gsc_host/g_cod1_gsc_test.c#L154) передаёт действительный dedicated и сохраняет диагностический отказ. Наличие stock ресурсов не отменяет этот барьер.

При отсутствии активного native campaign owner [`Feature47:108–121`](../../../../../src/game/gsc_host/g_cod1_gsc_test.c#L108) читает существующий legacy diagnostic lane. Поэтому bounded graph probe с explicit flags не является successful native campaign admission. Не следует устанавливать native owner вручную, менять dedicated guard или создавать фиктивного player для продолжения.

Сами hooks доступны только в native GAME с `COD1_GSC_TEST_WIP=1`; при выключенной опции [`g_cod1_gsc_test.h:5/46–50`](../../../../../src/game/g_cod1_gsc_test.h#L5) заменяет подготовку no-op, а graph command — 0. Существующий native DLL требует соответствующий ENGINE protocol [`GAME_INIT:324–330`](../../../../../src/game/g_main.c#L324). Нужны SHA/hash конкретных WolfSP.exe/qagamex86.dll и compile manifest, не только текущий source HEAD.

## Graph gate и фактическое исполнение

Ключи конфигурации определены в [`campaign_features47.h`](../../../../../src/game/gsc_host/g_cod1_campaign_features47.h#L8). Для dedicated graph route нужны fresh SP/BSP59 map, `savegame_loading=0`, `g_cod1GscTest=1`, `g_cod1GscEntityTest=43`, `g_cod1GscActorPrefix=1`, `g_cod1GscBspConstruct=1`, `g_cod1GscGraphStartup=2`, `g_cod1GscClientStartup=0` и исходный выбранный root. Это **не** полный самодостаточный launch preset: выбранный root/capability profile и ранние DATA declarations также должны пройти текущие gates. Все captured keys должны быть установлены до fresh map, а не изменяться для обхода отказа после загрузки. [`EarlySelected/Capture:33–64`](../../../../../src/game/gsc_host/g_cod1_early_program_handoff.inc#L33)

[`InitPhase:1879–1911`](../../../../../src/game/gsc_host/g_cod1_gsc_test.c#L1879) требует mode43, node program selection и consumed early handoff; выполняет actual actor construction, выбирает graph probe, создаёт loading/localized marker и оставляет Session prepared. [`GraphCurrent:1155–1176`](../../../../../src/game/gsc_host/g_cod1_gsc_test.c#L1155) повторно проверяет Session/id/epoch/configuration, prepared/running state, отсутствие busy/error, early owner и опубликованный graph receipt.

[`cod1_graph_prepare:2094–2098`](../../../../../src/game/gsc_host/g_cod1_gsc_test.c#L2094) разрешён только при dedicated1/GraphStartup2 и вызывает тот же [`GraphBeforePlayer:2063–2092`](../../../../../src/game/gsc_host/g_cod1_gsc_test.c#L2063), который обычный `GAME_CLIENT_CONNECT` вызывает до реального ClientConnect [`g_main:335–340`](../../../../../src/game/g_main.c#L335). Probe не выполняет ClientConnect и не получает его сертификаты.

`GraphBeforePlayer` требует prepared Session без active threads, делает `G_Cod1NodeGraphStageMap`, `Publish`, повторные owner fences и nonzero published nodes. [`StageMap:161–177`](../../../../../src/game/g_cod1_node_graph_stage.inc#L161) вызывает действительный GAME syscall [`g_syscalls:163`](../../../../../src/game/g_syscalls.c#L163), ENGINE dispatch [`sv_game:416`](../../../../../src/server/sv_game.c#L416) и [`CM_Cod1NavigationResource:42–62`](../../../../../src/qcommon/cm_cod1_navigation_resource.inc#L42). Ресурс навигации захватывается из реального BSP59 lump31 [`Capture:24–34`](../../../../../src/qcommon/cm_cod1_navigation_resource.inc#L24). Это подтверждаемая ENGINE→GAME resource/constructor boundary при успешном запуске.

[`Publish:233–257`](../../../../../src/game/g_cod1_node_graph_stage.inc#L233) потребляет synchronous acquisition world и сохраняет graph DATA ownership. Она прямо не даёт VM traversal/dynamic-path grant. [`cod1_graph_continue/check:2099–2105`](../../../../../src/game/gsc_host/g_cod1_gsc_test.c#L2099) запускает existing prepared Session один раз и читает published graph/target `auto504`; строка check содержит `no traversal grant`. `target_status=2` означает найденный target, не способность AI пройти путь.

## Критерии ограниченной приёмки

| Наблюдение | Что можно подтвердить |
|---|---|
| Фактический ENGINE startup, проверенный DLL load, VFS/map/BSP59 и GAME init logs | Производственный запуск нужных бинарников с оригинальными ресурсами. Один process exit code этого не доказывает. |
| `native constructors complete; graph awaits pre-player export2 boundary` | Пройден early program/constructor/prepared boundary данного профиля; script main ещё не выполнен. |
| `pre-player graph published receipt=... nodes=... links=... BeginRefs=...` с ненулевыми receipt/nodes | Stage/copy/build/publish и owner fences действительно выполнены; acquisition world consumed. Нужны полные предшествующие logs без скрытого map restart/config mutation. |
| После continue есть `started at game time ...` и дальнейшие runtime либо точный error/completion log | Выполнен `gsc_session_start` выбранного root до указанной границы. Сам accepted console command не доказывает успешный start. |
| Последующий check сохраняет принятые nodes/links/BeginRefs при nodes > 0 и ожидаемый для выбранной карты target status | Published graph остался current через фактически выполненное продолжение. При потере owner, нулевом nodes либо отсутствии check outcome успех не засчитывается. Положительное число links не выдумывается для карты без отдельного эталона. |

Handler возвращает handled=1 даже при неправильном gate и при отсутствующем Session/graph. Поэтому отсутствие crash, exit0, отправка трёх console команд или пустой stdout не являются PASS. После failure должен сохраняться последний достигнутый этап; graph preparation и продолжение принимаются раздельно. Точные counts сравниваются с этой же картой/ресурсами/конфигурацией, без выдуманного campaign-wide эталона.

## Pose probe и безопасные отказы

[`PoseProbePath:855–863`](../../../../../src/game/gsc_host/g_cod1_gsc_test.c#L855) признаёт ровно `scripts/gsc_tests/r236_turret_pose_probe.gsc`, `g_cod1GscPoseTrace=1` и dedicated1. Это лишь дополнительный path selector. Остаются Training map/profile и all carbine/AI/delete/grenade/opening/finale/voice/turret gates [`1311–1339`](../../../../../src/game/gsc_host/g_cod1_gsc_test.c#L1311), реальные weapon/animation resources и [`TurretSelect:145–216`](../../../../../src/game/gsc_host/g_cod1_training_turret_host.inc#L145). В проверенном HEAD diagnostic script отсутствует среди tracked файлов и не найден именем среди ignored файлов репо; наличие script в конкретном runtime/VFS требуется подтвердить отдельно. Нельзя объявить pose probe доступным только по C path literal.

[`G_Cod1TurretPoseTrace:388–397`](../../../../../src/game/gsc_host/g_cod1_turret_host.inc#L388) читает committed live frame: реальный turret, valid actor lease, fit producer sample текущего GAME tick. Он сам не двигает часы, не выбирает позу и не генерирует события. Приёмка pose route требует реального script load/start и парных `[R236 pose]`/`[R236 anim]` строк для продвинувшегося времени. Эти строки подтверждают только их поля/серверный маршрут; визуальная поза, полный DObj oracle, вся кампания и 2 мс/tick отдельно не установлены.

Нормальные безопасные исходы — campaign owner refusal при dedicated1; script/path/resource read отказ; missing early/node handoff; configuration/epoch retirement; graph stage/current refusal с cleanup; start refusal на неготовой native/client capability. Их следует сохранить как конкретные ограничения достигнутого этапа. Renderer/platform startup failure до GAME, protocol mismatch либо неподдерживаемая DLL сборка — отдельные environment/build failures, не успешные GAME проверки.

## Непересекаемая клиентская граница

Полный startup требует [`ClientStartupPlayerCurrentPure`](../../../../../src/game/gsc_host/g_cod1_client_startup.inc#L41), реального completed ClientBegin/ClientSpawn, connected entity0/client0, generation/completion identity, normal живого игрока и текущего Session. [`GraphClientSpawned:2107–2119`](../../../../../src/game/gsc_host/g_cod1_gsc_test.c#L2107) и [`StartupPlayerPath:1137–1153`](../../../../../src/game/gsc_host/g_cod1_gsc_test.c#L1137) прямо исключают graph probe. Dedicated ProbeRetime отдельно сохраняет запрет manufacturing SERVER BEGIN/runtime publication [`1206–1215`](../../../../../src/game/gsc_host/g_cod1_gsc_test.c#L1206).

Изолированный launch profile допустим для воспроизведения существующих gates. Не ослаблять проверку, не устанавливать fake player/ready/revision, не менять клиентские часы/prediction/camera/renderer/shared ABI, Pathfinder или оригинальные GSC. При обнаружении server-only дефекта сперва сохранить logs и согласовать точный scope с root. В этом аудите production candidate отсутствует; компиляции и runtime jobs не запускались.

## Первый реальный запуск: наблюдение отдельно от гипотезы

Root сообщил о естественном завершении первого isolated dedicated запуска до 90-секундного watchdog, exit0. Это сообщение фиксирует достигнутые границы; бинарники, точные команды и исходный журнал сохраняет root в evidence запуска.

- Пройдены early compile, original 2078 resource load, constructors и item preparation. Сообщение `spawnpoint156 placement unavailable` само по себе не остановило последующую graph publication.
- Получен `pre-player graph published receipt=1 nodes=199 links=2234 BeginRefs=20`, затем первый check с `target_status=2`. Это положительный результат ограниченных подготовки, ENGINE resource bridge, публикации и read-only target lookup данного запуска.
- `cod1_graph_continue` завершился точным отказом: `[GSC R77] start failed: line 51: state field/script receiver requires an entity or level [maps/_load::main/8550] [maps/training::main/3426]`.
- Успешного `started at game time` и действительного post-continuation check после Session drop нет. Продолжение не принято. Error stack подтверждает частичное исполнение оригинальных main в попытке `gsc_session_start`; это не успешное завершение startup и не сертификат player/AI/runtime.

Один текст receiver error не устанавливает, какой исходный operand или capability вызвал отказ; для исправления нужны сохранённый источник/контекст и отдельная проверяемая причина. Ослабление receiver/owner checks этим результатом не разрешается.

Предварительное предположение о зависании после GAME init не подтвердилось. [`SV_SpawnServer:811–816`](../../../../../src/server/sv_init.c#L811) выполняет ровно три settling пары GAME_RUN_FRAME/SV_BotFrame и ещё одну пару [`869–871`](../../../../../src/server/sv_init.c#L869) перед завершением map command. [`SV_BotFrame:502–510`](../../../../../src/server/sv_bot.c#L502) не вызывает GAME bot frame при выключенном bot_enable либо неготовом BotLib. Эти циклы не являются найденным unbounded loop; внутренняя стоимость вызова требует отдельного наблюдения. Кроме того, separator в [`G_InitGame:1506`](../../../../../src/game/g_main.c#L1506) печатается до final shared-media/bot/map-ready работы и сам по себе не доказывает возврат GAME_INIT.

Рост process CPU и задержка console commands в первоначальном наблюдении не выделяют BotLib/AAS как причину. После естественного завершения такой вывод не делается. Первый запуск подтверждает graph preparation и конкретный continuation refusal; дальнейший marker/classifier запуск нужен для воспроизводимого machine-readable результата этих разных стадий.
