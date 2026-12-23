# E0721 · что связывает сценарии кампании

Срез [a3a2d8ec](https://github.com/QuistBit/CODPORT-SP/commit/a3a2d8ec4019934cc13abb11953a52137d9c9f78) ветки `optimization/native-game-runtime`. Приложены [графы 33 карт, таблица исследований и ссылки на исходники](GSC_RUNTIME_LINKS.json). Сохранён [первый срез](GSC_DEPENDENCIES.md) с 14 успешными привязками и меньшим набором обязательных модулей.

В расширенном составе компилятор и загрузчик связали **31 из 33 графов**. В 11 графах, включая Pathfinder, компилятор нашёл обработчик для каждого вызова метода в промежуточном коде. В остальных 20 остаётся 105 разных мест вызова без обработчика. Даже при нулевом остатке проверка типа получателя, дерева анимации, движения, доступности физического объекта или состояния потока может отказать во время игры.

## Что входит в проверку

1. Для исходных архивов проверялись скрипты, деревья ATR и миры BSP59. [Инструмент проверки](../../../../../tools/tests/run_campaign_script_inventory.py) использует [код компилятора и загрузчика](../../../../../tools/tests/campaign_script_inventory.c). Профиль обычной карты и значение developer_script 0 используются и для сверки Training. Специализированный запуск Training проверяется отдельно.
2. К точке входа и 21 общему модулю добавлены зависимости размещённых объектов. В 33 мирах исследованы 2 117 записей бойцов, 343 указания переходов и 91 установка. Получены 90 разных модулей типов бойцов и 13 модулей переходов. Шесть имён оружия разрешаются через определения установки. Повторный обход зависимостей добавляет 356 уникальных модулей к группам карт. В 31 привязанном графе подтверждены все 785 обязательных адресуемых входов этих объектов.
3. Из 809 разных модулей компилируются 807. Первая ошибка в Carride находится в `give_health` на 1605:12. В Red Square это `enemy_officer_animate` на 1547:21. Десятичные литералы 9999999999 и 100000000000 выходят за int32. Способ преобразования таких литералов в исходной VM пока не подтверждён. В Red Square второе такое значение есть у `squad_assault`.
4. В Stalingrad отсутствуют ATR `spotter` и `stalingrad_floaters`. Одна функция `maps/stalingrad_anim::floatguys` требует недоступную декларацию и остаётся закрытой. Привязка остальных функций не выдаёт ей разрешения на исполнение.
5. В сумме 21 364 привязки листьев учитывают повтор модулей на разных картах. Отдельная проверка чтения реальных ресурсов охватила 1 911 уникальных привязок к 1 760 клипам, 1 911 длин и 5 733 запроса начальной позы и смещения без отказов. Для 87 размещений сошки на 21 карте сверены 870 значений. Два размещения в Hurtgen и два в Pavlov используют другие модели и в выборку не входят. В репозитории сохранены итоги без копий игровых ресурсов.
6. В 31 графе учтено 94 174 вызова методов. На [9c0916ef](https://github.com/QuistBit/CODPORT-SP/commit/9c0916efe9a96c7e487d3bd8048af320561ec7b8) отсутствовал обработчик у 343 вызовов в 131 уникальном месте. После четырёх методов пулемёта осталось 276 вызовов, из них 253 команды и 23 выражения. 179 входят в консервативный обход имён от main. При сравнении разных карт совпадения по модулю, функции, строке, столбцу, виду, числу аргументов и методу объединены в 105 мест, 28 имён.
7. Подсчёт учитывает оба варианта вызова команды и вызовы внутри выражений. Именованный обход включает ссылки на функции, но не разрешает вычисляемые адреса и не моделирует выбор ветви. В 31 графе с повторениями есть 19 895 вычисляемых обращений, 8 603 waittill, 737 waittillmatch, 6 933 endon и 6 212 notify. Правильность каждой пары ожидания и доставки требует отдельной проверки.

## Реестр

[325 записей E0671](../iteration-0669/WORKER_RESULTS.md) сверены с архивными вершинами трёх семейств. Для 322 подтверждена достижимость исходного коммита, три ранее прерванные задачи сохраняют статус без коммита. Категории исходной экспертизы не менялись.

Для [42 архитектурных выводов](../iteration-0669/ARCHITECTURE_REVIEW.md) повторно выбраны фактические версии файлов с приоритетом слоя кампании. Из 42 файлов у 34 изменилось содержимое с E0671. Как минимум один такой файл затрагивает 41 вывод. Это признак для повторной сверки. Он сам по себе ничего не говорит об исправлении проблемы. С учётом первого среза у 37 задач и 32 выводов есть конкретные связи с проверявшимися группами. Связь обозначает общую область ответственности кода. Она не меняет решение о принятии архивного патча.

В девяти новых группах собраны результаты 37 парных компонентных проверок с оптимизацией и с AddressSanitizer по ходу работы. Контрольная сборка x86 прошла проверки GAME 86, CGAME 61 и наблюдателя. Сама сверка не запускала игру.

## Результаты по картам

Столбец «Входы» относится к обязательным функциям из размещений BSP. «Без метода» показывает число мест в графе данной карты, включая общие модули. Прочерк в числовом столбце означает, что предыдущая стадия не завершилась.

| Карта | Модули | Входы | Листья | Вызовы методов | Без метода | Что остаётся |
|---|---:|---:|---:|---:|---:|---|
| airfield | 97/97 | 10 | 760 | 3729 | 24 | fireturret ×4, joltbody ×4, playerlinkto ×5, rotatepitch ×3, setautopickup, setflaggedanim, setflaggedanimrestart ×4, setswitchnode ×2 |
| allied_start | 46/46 | 0 | 605 | 2037 | 0 | — |
| berlin | 117/117 | 35 | 645 | 2963 | 6 | fireturret ×2, joltbody, rotatepitch ×3 |
| brecourt | 143/143 | 43 | 696 | 3342 | 10 | getvehicleowner ×3, movex, playerlinkto ×2, setsoundblend ×3, viewkick |
| burnville | 163/163 | 42 | 670 | 3285 | 4 | setsoundblend ×3, viewkick |
| carride | 150/151 | — | — | — | — | Целое вне int32, 1605:12 |
| chateau | 116/116 | 21 | 665 | 3089 | 0 | — |
| credits | 157/157 | 28 | 714 | 3658 | 14 | addvehicletocompass, fireturret ×3, isturretready, moveovertime, playerlinkto, setflaggedanim ×2, setflaggedanimrestart, setswitchnode ×2, useby, viewkick |
| dam | 121/121 | 31 | 766 | 3944 | 28 | fireturret ×4, joltbody ×4, movez, playerlinkto ×8, rotatepitch ×3, setautopickup, setflaggedanim, setflaggedanimrestart ×4, setswitchnode ×2 |
| dawnville | 141/141 | 33 | 699 | 3469 | 18 | allowleanleft, allowleanright, enablelinkto ×3, fireturret ×8, makevehicleunusable, rotatepitch ×2, setflaggedanim, viewkick |
| factory | 113/113 | 51 | 627 | 2960 | 1 | viewkick |
| hurtgen | 142/142 | 25 | 670 | 3111 | 15 | fireturret ×3, getvehicleowner ×3, joltbody, rotatepitch ×3, setsoundblend ×3, setswitchnode, viewkick |
| pathfinder | 140/140 | 26 | 715 | 3600 | 0 | — |
| pavlov | 106/106 | 45 | 712 | 3435 | 7 | fireturret ×3, setflaggedanim, setflaggedanimrestart, settimer, viewkick |
| pegasusday | 121/121 | 47 | 686 | 3083 | 16 | fireturret ×3, getvehicleowner ×4, makevehicleunusable, makevehicleusable ×2, setsoundblend ×3, settimer, viewkick ×2 |
| pegasusnight | 114/114 | 47 | 750 | 3110 | 15 | allowleanleft ×2, allowleanright ×2, fireturret ×2, getvehicleowner ×3, makevehicleunusable, makevehicleusable, setsoundblend ×3, viewkick |
| powcamp | 163/163 | 47 | 642 | 3072 | 1 | settimer |
| railyard | 130/130 | 47 | 691 | 3457 | 11 | addvehicletocompass, fireturret ×3, isturretready, setflaggedanim, setflaggedanimrestart, setswitchnode ×2, useby, viewkick |
| redsquare | 101/102 | — | — | — | — | Целое вне int32, 1547:21 |
| rocket | 77/77 | 28 | 636 | 2754 | 0 | — |
| ru_stalingrad | 46/46 | 0 | 605 | 2034 | 0 | — |
| sewer | 85/85 | 42 | 608 | 2588 | 1 | setreverb |
| ship | 74/74 | 20 | 658 | 2649 | 1 | movey |
| stalingrad | 111/111 | 17 | 1139 | 3921 | 20 | allowleanleft ×2, allowleanright ×2, locklightvis, makefakeai, movex ×2, movez ×3, setflaggedanimrestart ×4, setsoundblend ×3, setvelocity, viewkick · закрыта floatguys |
| tankdrivecountry | 77/77 | 6 | 726 | 3326 | 20 | addvehicletocompass, fireturret ×3, getvehicleowner ×3, isturretready, joltbody, rotatepitch ×3, setflaggedanim, setflaggedanimrestart, setsoundblend ×3, setswitchnode ×2, useby |
| tankdrivetown | 101/101 | 21 | 807 | 4111 | 40 | addvehicletocompass, fireturret ×4, getvehicleowner ×3, isturretready, joltbody ×5, playerlinkto ×5, rotatepitch ×6, setautopickup, setflaggedanim, setflaggedanimrestart ×4, setsoundblend ×3, setswitchnode ×4, useby, viewkick |
| training | 106/106 | 13 | 683 | 2970 | 0 | — |
| trainstation | 109/109 | 48 | 611 | 2605 | 0 | — |
| truckride | 98/98 | 12 | 758 | 3712 | 24 | fireturret ×4, joltbody ×4, playerlinkto ×5, rotatepitch ×3, setautopickup, setflaggedanim, setflaggedanimrestart ×4, setswitchnode ×2 |
| uk_6ab | 46/46 | 0 | 605 | 2033 | 0 | — |
| uk_sas | 46/46 | 0 | 605 | 2037 | 0 | — |
| us_intro | 46/46 | 0 | 605 | 2063 | 0 | — |
| us_mid | 46/46 | 0 | 605 | 2027 | 0 | — |

## Связи с кодом и границы результата

### Входы карты

При подготовке карты Session сверяет модули бойцов, переходов через препятствия и пулемётов. После компиляции проверяет тот же набор и номера точек входа.

Подтверждена полнота списка обязательных входов на привязанных картах. Вызов каждого main в игре проверяется отдельно.

[e2efa45c](https://github.com/QuistBit/CODPORT-SP/commit/e2efa45c1744ea56c775e1996411aba2e8e4500e) · [`Cod1EarlyWeaponScript`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/src/game/g_cod1_bsp_scripts.h#L27) · [`GscMapBspTurretScripts`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_gsc_test.c#L1709) · [`gsc_session_select_map_turret_scripts`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/tools/source-revisions/campaign/src/game/cod1_gsc/gsc_session_actor_bootstrap.inc#L148)

Связанные исследования X14, X25, M97. Архитектурные выводы 1.2, 1.4, 5.1, 5.5.

### Деревья и движение

Отдельные дорожки перемещения принимаются для длины и смещения корня. getCycleOriginOffset применяет поворот при запросе. Учитывается весь граф деклараций карты.

Для запуска тела всё ещё нужен скелет. При отсутствии ATR блокируется только доказанно изолированное тело функции. Такой код не объявляется исполнимым.

[9ad26e95](https://github.com/QuistBit/CODPORT-SP/commit/9ad26e953ff004e9d940e836102d1b64000d8c2f) · [`gsc_program_publish_linked_map_declarations`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/tools/source-revisions/campaign/src/game/cod1_gsc/gsc_vm_animation_namespace.inc#L175) · [`C1AR14_DecodeTracks`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/src/qcommon/cod1_actor_root14.h#L47) · [`namespace_start_origin_call`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/tools/source-revisions/campaign/src/game/cod1_gsc/gsc_vm_namespace_start_origin.inc#L85)

Связанные исследования X75, X91, A81. Архитектурные выводы 5.1, 5.2, 5.3, 5.5.

### Выстрел WORLD

magicbullet проходит от команды VM через оружие и сегменты луча к реакциям WORLD, триггерам и попаданию в бойца либо игрока.

Источник WORLD не создаёт наблюдателя Sentient. Сам факт доставки события не гарантирует, что ожидающая задача была выбрана.

[d1244f90](https://github.com/QuistBit/CODPORT-SP/commit/d1244f90a34a469f5000954e9d043512e0baa013) · [`magicbullet_invoke`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/src/game/cod1_gsc/gsc_vm_damage_command.inc#L192) · [`G_Cod1WorldShotFire`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/src/game/gsc_host/g_cod1_world_shot.inc#L131) · [`GscTestShotDispatch`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/src/game/gsc_host/g_cod1_damage_command.inc#L105)

Связанные исследования M34, M40, M85, M90, X24. Архитектурные выводы 2.3, 2.6, 3.7, 4.4, 6.2.

### Взрыв

Скриптовый взрыв учитывает флаг игнорирования игрока, видимость и повторные проверки получателей. Реакции бойца и смерть возвращаются текущей команде VM.

Набор проверок ограничен радиусным уроном и передачей событий. Он не подтверждает каждый бросок гранаты или ответ союзника.

[b04e557d](https://github.com/QuistBit/CODPORT-SP/commit/b04e557db5545e05ee34e25aa84ef4b387dedc31) · [`gsc_session_blast_world_event`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/src/game/cod1_gsc/gsc_session_blast_world.inc#L20) · [`G_Cod1ScriptRadiusDamage`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/tools/source-revisions/campaign/src/game/g_cod1_script_blast.inc#L160) · [`G_Cod1ActorScriptBlastDamage`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/src/game/gsc_host/g_cod1_actor_bullet.inc#L237)

Связанные исследования M98, M34, M40, M85, X24. Архитектурные выводы 1.5, 2.3, 2.6, 4.4, 6.2.

### Запреты на пути

Цилиндр и сектор меняют счётчики направленных рёбер по командам. При добавлении блокировки снимаются затронутые пути. Есть замена по имени, удаление и истечение срока.

Проверены изменения графа и пути. Выбор новой цели конкретным бойцом зависит от его состояния.

[02f563eb](https://github.com/QuistBit/CODPORT-SP/commit/02f563eb03d60de55d34bef55fb5f81363af427c) · [`G_Cod1NodeBadplace`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/src/game/g_cod1_badplace_graph.inc#L45) · [`G_Cod1NodeBadplaceFrame`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/src/game/g_cod1_badplace_graph.inc#L67) · [`G_Cod1ActorsBadplace`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/src/game/gsc_host/g_cod1_actor_badplace.inc#L7)

Связанные исследования M06, M09, M11, M13, M15. Архитектурные выводы 1.1, 1.5, 3.5.

### Техника и узлы

precacheVehicle регистрирует определение, звуки и оружие до первого ожидания. getAllVehicleNodes выдаёт узлы в исходном порядке. randomIntRange использует общий источник значений GAME.

Каталог узлов не решает пересадку в технику, переключение пути и выстрел из бортовой установки.

[33615d29](https://github.com/QuistBit/CODPORT-SP/commit/33615d29a98b9c65886bc2aabc866843cc05e9bf) · [`GscVehiclePrecacheInvoke`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_turret_precache.inc#L92) · [`is_vehicle_node_query`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/tools/source-revisions/campaign/src/game/cod1_gsc/gsc_vm_node_queries.inc#L80) · [`randomint_project`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/tools/source-revisions/campaign/src/game/cod1_gsc/gsc_vm_randomint.inc#L51)

Связанные исследования M97. Архитектурные выводы 5.5.

### Сцена и клиент

rotateVelocity передаёт завершение после последней фазы. bulletTracer сохраняет начало и конец трассы. setCullDist доходит до отсечения мира. drawCompassFriendlies управляет отображением союзников.

Видимость метки, кадр клиента и возможность взаимодействовать с объектом требуют разных проверок.

[7e5bb539](https://github.com/QuistBit/CODPORT-SP/commit/7e5bb539c58c22bc0e7a7dbb1c57182be7603774) · [`ScriptVelocityPlan`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/src/game/gsc_host/g_cod1_roll_motion.inc#L58) · [`G_Cod1ScriptTracer`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/src/game/gsc_host/g_cod1_script_tracer.inc#L4) · [`CG_Cod1ScriptTracer`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/tools/source-revisions/campaign/src/cgame/cg_event.c#L1495) · [`RE_Cod1SetCullDist`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/src/renderer/tr_main.c#L364) · [`G_Cod1DrawCompassFriendlies`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/src/game/gsc_host/g_cod1_turret_actor_publisher.inc#L33)

Связанные исследования A94. Архитектурные выводы 4.4, 6.5.

### Следующая миссия

Поддержаны cinematic, завершение миссии и одноразовый переход через перезагрузку GAME. При явном переносе массив game и состояние оружия проверяются и применяются до входа в сценарий следующей карты.

Для полного сохранения на диск нужны ещё исполняемые потоки, события, физические объекты и привязки VM. Сквозной проход кампании не измерялся.

[520c3908](https://github.com/QuistBit/CODPORT-SP/commit/520c390871e39a3600b5c64e0da7712b071cc2a5) · [`GscChangeMovie`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_changelevel_host.inc#L48) · [`gsc_runtime_game_pack`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/src/game/cod1_gsc/gsc_vm_game_transfer.inc#L104) · [`SV_Cod1CampaignTake`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/src/server/sv_cod1_campaign_transfer.inc#L23) · [`GscCarryApply`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/src/game/gsc_host/g_cod1_campaign_transfer_host.inc#L84)

Связанные исследования M83, A86. Архитектурные выводы 2.1, 2.7, 5.5, 6.10.

### Стационарные установки

Размещение читает параметры каждой установки. Общий пул рассчитан на 32 записи. getTurretOwner и getTurretTarget отличают занятую установку и активную цель. setTurretAccuracy и setTurretAnim меняют конкретную запись установки и выбор бойца.

Для общего профиля отдельно остаются включение работы расчёта по кадрам и согласованное воспроизведение двух деревьев. Сценарий лёжа нельзя считать проверенным по стойке. Бортовые установки техники имеют собственные команды.

[a3a2d8ec](https://github.com/QuistBit/CODPORT-SP/commit/a3a2d8ec4019934cc13abb11953a52137d9c9f78) · [`C1TR_Placement`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/src/game/bg_cod1_turret_bipod.h#L30) · [`G_Cod1TurretSpawn`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_turret_host.inc#L192) · [`G_Cod1TurretScriptWord`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_turret_host.inc#L353) · [`ActorMapSelectTurret`](https://github.com/QuistBit/CODPORT-SP/blob/a3a2d8ec4019934cc13abb11953a52137d9c9f78/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_immediate_host.inc#L179)

Связанные исследования X14, X25, M97. Архитектурные выводы 1.2, 2.1, 5.2, 5.3.

## Очередь по непривязанным методам

Столбец «По именам» показывает число мест в именованном обходе с повторением общих модулей между картами. Модули, функции, строки и столбцы для каждого места указаны в данных соответствующей карты в [приложении](GSC_RUNTIME_LINKS.json).

| Метод | Разных мест | По картам | По именам | Карты |
|---|---:|---:|---:|---|
| fireturret | 14 | 46 | 33 | airfield, berlin, credits, dam, dawnville, hurtgen, pavlov, pegasusday, pegasusnight, railyard, tankdrivecountry, tankdrivetown, truckride |
| playerlinkto | 11 | 26 | 13 | airfield, brecourt, credits, dam, tankdrivetown, truckride |
| rotatepitch | 8 | 26 | 17 | airfield, berlin, dam, dawnville, hurtgen, tankdrivecountry, tankdrivetown, truckride |
| setflaggedanimrestart | 8 | 24 | 12 | airfield, credits, dam, pavlov, railyard, stalingrad, tankdrivecountry, tankdrivetown, truckride |
| setsoundblend | 6 | 24 | 18 | brecourt, burnville, hurtgen, pegasusday, pegasusnight, stalingrad, tankdrivecountry, tankdrivetown |
| allowleanleft | 5 | 5 | 5 | dawnville, pegasusnight, stalingrad |
| allowleanright | 5 | 5 | 5 | dawnville, pegasusnight, stalingrad |
| joltbody | 5 | 20 | 8 | airfield, berlin, dam, hurtgen, tankdrivecountry, tankdrivetown, truckride |
| setswitchnode | 5 | 17 | 9 | airfield, credits, dam, hurtgen, railyard, tankdrivecountry, tankdrivetown, truckride |
| getvehicleowner | 4 | 19 | 10 | brecourt, hurtgen, pegasusday, pegasusnight, tankdrivecountry, tankdrivetown |
| movez | 4 | 4 | 2 | dam, stalingrad |
| enablelinkto | 3 | 3 | 3 | dawnville |
| makevehicleunusable | 3 | 3 | 3 | dawnville, pegasusday, pegasusnight |
| makevehicleusable | 3 | 3 | 3 | pegasusday, pegasusnight |
| movex | 3 | 3 | 3 | brecourt, stalingrad |
| setflaggedanim | 3 | 10 | 7 | airfield, credits, dam, dawnville, pavlov, railyard, tankdrivecountry, tankdrivetown, truckride |
| settimer | 3 | 3 | 3 | pavlov, pegasusday, powcamp |
| viewkick | 2 | 13 | 13 | brecourt, burnville, credits, dawnville, factory, hurtgen, pavlov, pegasusday, pegasusnight, railyard, stalingrad, tankdrivetown |
| addvehicletocompass | 1 | 4 | 2 | credits, railyard, tankdrivecountry, tankdrivetown |
| isturretready | 1 | 4 | 2 | credits, railyard, tankdrivecountry, tankdrivetown |
| locklightvis | 1 | 1 | 1 | stalingrad |
| makefakeai | 1 | 1 | 0 | stalingrad |
| moveovertime | 1 | 1 | 1 | credits |
| movey | 1 | 1 | 1 | ship |
| setautopickup | 1 | 4 | 1 | airfield, dam, tankdrivetown, truckride |
| setreverb | 1 | 1 | 1 | sewer |
| setvelocity | 1 | 1 | 1 | stalingrad |
| useby | 1 | 4 | 2 | credits, railyard, tankdrivecountry, tankdrivetown |

## Следующие зависимости

* Выбор анимации бойца, часы дерева на оружии и доставка уведомления по окончании клипа должны оставаться согласованными при повторном запуске и смене владельца.
* Для движения по оси важны фактическая траектория, прерывание текущего движения и однократное пробуждение ожидающего потока. Для техники дополнительно нужны связи с игроком, владельцем и узлом пути.
* Открыты преобразование двух больших целых, перенос всех активных потоков при сохранении, а также разбор специальной поправки времени в jumpers из вывода 6.7. Наличие обработчика не отменяет эти ограничения.
