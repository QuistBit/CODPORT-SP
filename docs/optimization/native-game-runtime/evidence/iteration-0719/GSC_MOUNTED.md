# E0721 · бойцы, оружие и связанные GSC

После 22 коммитов в `optimization/native-game-runtime` от [99a2d032](https://github.com/QuistBit/CODPORT-SP/commit/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d) до [2bc9ff02](https://github.com/QuistBit/CODPORT-SP/commit/2bc9ff02345299aaf81ba8a0bda8145d4e65e990) для 31 карты из 33 успешно построены и связаны графы модулей с объявлениями BSP. Для двух карт загрузка исходного текста останавливается на целых числах вне диапазона int32. В этом цикле игру не запускали.

[Актуальные связи с файлами и проверками](GSC_MOUNTED.json) · [Предыдущая сверка движения и прогнозирования](GSC_PREDICTION.md) · [Результаты 325 работ](../iteration-0669/WORKER_RESULTS.json) · [42 архитектурных вывода](../iteration-0669/ARCHITECTURE_REVIEW.json)

## Что проверено

Сверены 325 строк изученного списка с историей каждой ветки и 322 сохранённых коммита. Три строки без коммитов сохраняют свой исходный статус. Из 42 файлов, на которых основаны 42 архитектурных вывода, содержимое 34 изменилось. Они относятся к 41 выводу. Поле `related_evidence` связывает результаты с текущими файлами и номерами строк. Для прежних проверок оставлены ссылки на отчёт, составленный в момент проверки. Оценка каждой исходной работы сохранена.

41 набор локальных проверок прошёл в двух вариантах сборки MSVC, с оптимизацией и с AddressSanitizer. Привязка файла теста к текущей редакции помогает его найти. Результаты получены в ходе этой серии, часть проверок предшествует последним изменениям. Сборка GAME на [2bc9ff02](https://github.com/QuistBit/CODPORT-SP/commit/2bc9ff02345299aaf81ba8a0bda8145d4e65e990) прошла проверку интерфейса 86, пары с CGAME 61 и наблюдателя.

При попадании игрока GAME доставляет событие `damage` бойцу. Если повторное попадание освобождает пулемёт, следующим событием будет `turretownerchange` на оружии. Оба потока доходят до `waittill` до выстрела. Ни один обработчик не исполняется внутри вызова урона. В одной временной корзине очередь обрабатывается с головы, поэтому обработчик оружия срабатывает раньше обработчика бойца. Проверены и доставка, и последующее исполнение.

## Карты и корневые модули оружия

Строгий профиль скомпилировал 807 из 809 модулей. Для Pathfinder связаны 140 модулей, включая 1041 функцию и 9801 место вызова. В 18 BSP есть назначение stand, в пяти есть prone. Три BSP содержат вариант без сценария стрелка. Карта может попадать в несколько групп. Счётчики относятся к зависимостям каждой карты и не складываются.

| Карта | Граф GSC | Модулей | Мест вызова | От стойки к сценарию MG42 |
|---|---|---:|---:|---|
| airfield | связан | 97 | 9412 | stand → stand |
| allied_start | связан | 46 | 5039 | — |
| berlin | связан | 117 | 8140 | stand → stand |
| brecourt | связан | 143 | 9167 | stand → stand |
| burnville | связан | 163 | 9505 | duck → stand, prone → prone, stand → stand |
| carride | остановка на числе | — | — | prone → prone |
| chateau | связан | 116 | 8326 | prone → prone, stand → stand |
| credits | связан | 157 | 10859 | stand → stand |
| dam | связан | 121 | 10078 | prone → prone |
| dawnville | связан | 141 | 9751 | prone → prone, stand → stand |
| factory | связан | 113 | 8015 | — |
| hurtgen | связан | 142 | 8661 | stand → stand, tank → без стрелка |
| pathfinder | связан | 140 | 9801 | stand → stand |
| pavlov | связан | 106 | 9354 | Rifle → без стрелка, stand → stand |
| pegasusday | связан | 121 | 8727 | stand → stand |
| pegasusnight | связан | 114 | 8467 | stand → stand |
| powcamp | связан | 163 | 8774 | stand → stand |
| railyard | связан | 130 | 9201 | stand → stand |
| redsquare | остановка на числе | — | — | duck → stand, stand → stand |
| rocket | связан | 77 | 7151 | stand → stand |
| ru_stalingrad | связан | 46 | 5069 | — |
| sewer | связан | 85 | 6830 | — |
| ship | связан | 74 | 6986 | — |
| stalingrad | связан | 111 | 11016 | unmanned → без стрелка |
| tankdrivecountry | связан | 77 | 8535 | — |
| tankdrivetown | связан | 101 | 10425 | — |
| training | связан | 106 | 8067 | stand → stand |
| trainstation | связан | 109 | 7111 | stand → stand |
| truckride | связан | 98 | 9392 | — |
| uk_6ab | связан | 46 | 5040 | — |
| uk_sas | связан | 46 | 5045 | — |
| us_intro | связан | 46 | 5079 | — |
| us_mid | связан | 46 | 5021 | — |

В carride блокирует строка 1605 в give_health. В redsquare выявлены строки 1547 в enemy_officer_animate и 2104 в squad_assault. Второй случай в redsquare виден при отдельном разборе без исполнения. Вспомогательный профиль разрешает проверять связи за этими числами, но не запускает такой код. Требуется подтвердить представление литерала исходным компилятором.

### Повтор имени параметра

В redsquare у mg42_target первый и четвёртый формальные параметры называются одинаково. Вызывающий код передаёт один и тот же объект. Обе позиции используют одну локальную переменную после сравнения эпохи, номера и поколения. Следующие аргументы сохраняют свои позиции. Оба варианта VM проверены на прямом вызове, запуске потока и вызове через указатель. Разные объекты в этих позициях отклоняются. Два числовых литерала в этом же модуле ещё блокируют строгую загрузку.

[48d26df5](https://github.com/QuistBit/CODPORT-SP/commit/48d26df587e614cb491a1ff51e1a6172c96cad0c) · [`check_shared_formals`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/source-revisions/campaign/src/game/cod1_gsc/gsc_fixture.c#L6001), [`gsc_program_select_shared_entity_formals`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/source-revisions/campaign/src/game/cod1_gsc/gsc_fixture.c#L1684)

Проверки — [script_chain](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_script_chain_test.py), [map_declarations](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_map_declarations_test.py).

Связанные работы X09, A68. Архитектурные выводы 1.3, 1.4, 4.4.

### Оружие игрока

setWeaponSlotWeapon сверяет игрока, слот, запись в банке оружия и связанные режимы. Назначение, удаление и перенос используют общий план замены и список зарегистрированных предметов. Проверено 52 операции с подходящими парами и 188 отказов. Проверен переход в другую сессию до старта GSC. Проверка использует загруженные определения оружия, две VM и заданные стендом модель и службу регистрации. Оружие без подготовленной записи во время игры не загружается этим методом.

[9c0cc74d](https://github.com/QuistBit/CODPORT-SP/commit/9c0cc74d82b9931af0e641049fa8de4b39c8065b) · [`PlayerSlotPlan`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_ammo_inventory.inc#L215), [`PlayerSlotCommit`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_ammo_inventory.inc#L264), [`GscMapPlayerSlotPublish`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_item_precache_host.inc#L253)

Проверки — [player_transfer](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_player_transfer_test.py), [player_slot](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_player_slot_test.py), [player_motion](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_player_motion_test.py), [map_transfer](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_map_transfer_test.py).

Связанные работы M78, M83. Архитектурные выводы 2.7, 5.5.

### Вход в сценарий пулемёта

Карты связывают имена стоек с самостоятельными main оружия. Запуск сохраняет владельца задачи контроллера и идентификаторы конкретной карты и программы. Стойки stand и duck ведут к одному модулю. У prone свой вход. Пустое имя у unmanned не создаёт задачу бойца. Решение о выборе функции проверено отдельно от проигрывания позы. Только наличие привязки в BSP не означает, что боец занял пулемёт.

[301141e2](https://github.com/QuistBit/CODPORT-SP/commit/301141e21feb57f2f4f660abc0d52605d2056b0e) · [`gsc_session_map_turret_source`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/source-revisions/campaign/src/game/cod1_gsc/gsc_session_r243_controller.inc#L269), [`GscMapTurretSource`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/src/game/cod1_gsc/gsc_map_ordinary_source.h#L24)

Проверки — [bsp_mounts](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_bsp_mounts_test.py), [thread](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_thread_test.py), [prediction_owner](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_prediction_owner_test.py), [turret_selection](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_turret_selection_test.py), [map_entry](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_map_entry_test.py).

Связанные работы X09, X14, X25, M97. Архитектурные выводы 1.3, 1.4, 1.5, 4.4.

### Два дерева анимации

Оружие открывает дерево mg42 и меняет ветви с помощью setAnimKnobRestart. Боец работает со своим деревом generic_human. Снятие стрелка не уничтожает часы оружия, пока старый поток ожидает killanimscript. В стенде с установленными stand.gsc и common.gsc проверены ожидание, остановка огня, перезапуск после паузы и прерывание очереди. Для этого сценария стенд задаёт служебные функции, состояния стрелка и результаты выстрела. Параметры команд и таймеры проверены при обоих способах исполнения VM. Полный сценарий prone с восстановлением здесь не исполнялся.

[43c31b33](https://github.com/QuistBit/CODPORT-SP/commit/43c31b33423f15ddda384b4b56fecf1f7e7ab850) · [`GscMapGunInvoke`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_map_animation_namespace.inc#L30), [`TurretGunOnly`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_turret_animation_host.inc#L189), [`TurretCopyGun`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_turret_animation_host.inc#L201)

Проверки — [mg42_chain](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_mg42_chain_test.py), [turret_tree](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_turret_tree_test.py), [entity_goals](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_entity_goals_test.py), [bipod_spawn](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_bipod_spawn_test.py).

Связанные работы X01, X09, X38, M97. Архитектурные выводы 4.1, 4.2, 4.3, 4.4, 5.2, 6.6.

### Условия useTurret

При useTurret учитываются действующий владелец, дальность, память о противнике, углы, видимость и линия от оружия к глазам. Ручной режим отдельно проверяет расстояние до противника. Точки глаз и тегов принадлежат конкретным распределениям объектов. На входе проверены оба вида цели, границы расстояния и времени, 32 отказа до изменения состояния. Это решение о допуске бойца к пулемёту. Наведение во время следующего такта требует отдельной проверки.

[0f988852](https://github.com/QuistBit/CODPORT-SP/commit/0f988852df9e1b7c65fa0e63e6ad7bad0bb87d3a) · [`G_Cod1TurretMountRequest`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/src/game/gsc_host/g_cod1_turret_use.inc#L176), [`C1TT_UseProbe`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/src/game/bg_cod1_turret_target.h#L76), [`C1TT_SentientAim`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/src/game/bg_cod1_turret_target.h#L44)

Проверки — [turret_use](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_turret_use_test.py), [path_sight](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_path_sight_test.py), [peer_sight](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_peer_sight_test.py), [sight_owner](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_sight_owner_test.py), [enemy_sight](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_enemy_sight_test.py).

Связанные работы M20, M22, M24, M27, X75. Архитектурные выводы 2.3, 2.4, 3.2, 3.5.

### Поза, голова и ствол

Для трёх рядов по высоте восстанавливаются корни поз, выбор угловых образцов и фаза анимации. 3150 операций с позами используют 108 реальных корней. В каталоге generic_human декодированы 1935 клипов. Ограниченный кэш тегов проверяет и модель, и номер канала. Формат пакета сохраняется. Проверены декодирование и повторная выборка. Два отсутствующих в установленном наборе ресурса для пистолета не подменялись. Совпадение изображения клиентского кадра с оригиналом в этой серии не проверялось.

[b39aa60e](https://github.com/QuistBit/CODPORT-SP/commit/b39aa60e6971f189f281fb676e1614360d5328e7) · [`C1ASC14_Remember`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/src/qcommon/cod1_actor_source_channels14.h#L34), [`C1AMP14_Stage`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/src/qcommon/cod1_actor_mounted_pose14.h#L49), [`ActorMapMountedPose`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/src/game/gsc_host/g_cod1_actor_map_mounted_pose.inc#L32), [`ActorPoseReadMount`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/src/game/gsc_host/g_cod1_actor_pose_read.inc#L15)

Проверки — [source_channels](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_source_channels_test.py), [turret_pose](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_turret_pose_test.py), [map_pose](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_map_pose_test.py), [clock_suppression](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_clock_suppression_test.py), [melee_eye](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_melee_eye_test.py), [muzzle](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_muzzle_test.py), [prediction_reserve](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_prediction_reserve_test.py).

Связанные работы X01, X02, X03, X75, X81, A41. Архитектурные выводы 3.3, 4.1, 5.1, 5.3, 5.4, 6.8.

### Переходы между укрытием, боем, пулемётом и движением

Состояние 3 принимает бойца из укрытия, боя или движения через очередь переходов. Учитываются занятое место, связь с основанием, освобождение узла, ожидания owner и state и история наблюдения. При выходе проверяется противник и выбирается бой или движение. Испытаны 1440 входов и 384 выхода. В этом стенде работа Session, данные мира и часть восприятия задаются на границах вызовов. Отдельная проверка истории охватывает 186 цепочек создания и удаления, 2790 отказов и 62 сброса приказов.

[2bb6d274](https://github.com/QuistBit/CODPORT-SP/commit/2bb6d2742f71536bd86afffe36143acf68453a66) · [`ActorMapTurretStart`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/src/game/gsc_host/g_cod1_actor_map_turret.inc#L51), [`ActorMapTurretVisit`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/src/game/gsc_host/g_cod1_actor_map_turret.inc#L301), [`ActorMapTurretDrop`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/src/game/gsc_host/g_cod1_actor_map_turret.inc#L216), [`ActorMapTurretStack`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_locomotion_select.inc#L14)

Проверки — [observation_history](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_observation_history_test.py), [turret_visit](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_turret_visit_test.py), [position_goal](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_position_goal_test.py), [cover_state](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_cover_state_test.py), [stop](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_stop_test.py).

Связанные работы X09, M20, M22, M48, M70, M97. Архитектурные выводы 1.1, 1.2, 1.6, 2.3, 2.5, 3.5, 4.6.

### Попадание, ранение и смерть

Первое нелетальное попадание противника отмечает стрелявшего. Второе при занятом оружии освобождает его. Если освобождение произошло при переходе к боли, после окончания реакции боец может вернуться к свободному пулемёту. Смерть в состоянии 3 или во время боли сохраняет владельца исходной задачи до перехода к сценарию гибели. Отдельно проверены 128 ранений, 64 освобождения при гибели, 800 сочетаний команд и 936 вариантов порядка попаданий. Доставка выстрела ИИ проверена на границе VM, а для игрока запущены два ожидающих потока GSC в обоих интерпретаторах. Баллистика пулемёта по целям на всей карте здесь не проверялась.

[2bc9ff02](https://github.com/QuistBit/CODPORT-SP/commit/2bc9ff02345299aaf81ba8a0bda8145d4e65e990) · [`ActorGunnerHitCommit`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/src/game/gsc_host/g_cod1_actor_damage_finish.inc#L67), [`ActorMapTurretPain`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/src/game/gsc_host/g_cod1_actor_map_turret.inc#L245), [`ActorMapTurretResume`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/src/game/gsc_host/g_cod1_actor_map_turret.inc#L285), [`ActorMapTurretDeathExit`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/src/game/gsc_host/g_cod1_actor_map_turret.inc#L231), [`actor_look_hits`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/source-revisions/campaign/src/game/cod1_gsc/gsc_vm_r232_actor_look.inc#L165), [`G_Cod1GscPlayerGunRelease`](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_combat_events.inc#L181)

Проверки — [pain](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_pain_test.py), [death_lifetime](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_death_lifetime_test.py), [death_entry](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_death_entry_test.py), [turret_visit](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_turret_visit_test.py), [actor_impact](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_actor_impact_test.py), [actor_ray](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_actor_ray_test.py), [player_death](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_player_death_test.py), [melee_trigger](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_melee_trigger_test.py), [script_blast](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_script_blast_test.py), [world_shot](https://github.com/QuistBit/CODPORT-SP/blob/2bc9ff02345299aaf81ba8a0bda8145d4e65e990/tools/tests/run_campaign_world_shot_test.py).

Связанные работы M78, M83, M97, X38, A68. Архитектурные выводы 1.6, 2.2, 2.3, 4.4, 4.6, 6.4, 6.7.

## Дальнейшая интеграция

Приоритетные участки для следующей сверки — обработка auto_ai и ручной цели в такте обычной карты, восстановление положения лёжа, переходы огня и связанная баллистика. Остаются открыты полное сохранение VM и объектов, а также прохождение кампании. Данные выше не измеряют скорость игры.
