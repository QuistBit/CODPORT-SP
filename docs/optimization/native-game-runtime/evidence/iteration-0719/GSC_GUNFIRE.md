# E0721 · от выбора цели до уведомлений GSC

Сверка ветки `optimization/native-game-runtime` после десяти коммитов от [2bc9ff02](https://github.com/QuistBit/CODPORT-SP/commit/2bc9ff02345299aaf81ba8a0bda8145d4e65e990) до [72802f65](https://github.com/QuistBit/CODPORT-SP/commit/72802f65ef1070bb6720b349eac2a84550e09216).

[Текущий указатель работ, файлов и проверок](GSC_GUNFIRE.json) · [Вход в сценарии и занятие оружия](GSC_MOUNTED.md) · [Движение и управление](GSC_PREDICTION.md) · [Исходная очередь](../../../../coordination/INTEGRATION_QUEUE.md)

## Как связаны сценарии

1. Контроллер бойца выбирает сценарий оружия из данных карты. После занятия пулемёта запускаются поток бойца и отдельный поток дерева оружия.
2. Обход сущностей после кадра GSC меняет наведение. Переход через состояние покоя доставляет `turretstatechange`. Сценарий задаёт длительность очереди и пауз.
3. Команда `ShootTurret` вызывает расчёт одного выстрела. Список пострадавших сохраняет порядок попаданий. Доставленные события могут завершать и будить разные задачи в том же такте VM.
4. Освобождение оружия пострадавшим доставляет `turretownerchange` на его пулемёт. Ожидание на пулемёте источника продолжает действовать.

## Границы проверки

Сверены 325 строк изученного списка с историей каждой ветки и 322 сохранённых коммита. Три строки без коммитов сохраняют свой исходный статус. Из 42 файлов, на которых основаны 42 архитектурных вывода, содержимое 34 изменилось. Они относятся к 41 выводу. Поле `related_evidence` связывает результаты с текущими файлами и номерами строк. Для прежних проверок оставлены ссылки на отчёт, составленный в момент проверки. Оценка каждой исходной работы сохранена.

13 наборов компонентных проверок прошли под MSVC с оптимизацией и с AddressSanitizer. Оба интерпретатора исполняли неизменённые `animscripts/mg42/stand` и `animscripts/mg42/common`. Полный запуск игры в этом пакете изменений не проводился. Контроль сборки x86 охватывает GAME 86 и CGAME 61. Совместимость интерфейсов не доказывает прохождение миссии.

### Такт оружия

На обычной карте установленное оружие получает первый такт через 100 мс, затем каждые 50 мс по ходу обхода сущностей. Скелет задаёт геометрию для 31 пробы угла покоя. Переход между нулевым и ненулевым состоянием стрельбы будит ожидающий поток turretstatechange. Время сверено на 192 первых тактах с моделью MG42 и на 1600 вариантах управления. Уведомления после закрытия кадра проверены в отдельной Session с двумя ожидающими потоками.

[c3ae4a25](https://github.com/QuistBit/CODPORT-SP/commit/c3ae4a25502f563ab84e2c3ca4ad7b63b0b7171b) · [`G_Cod1TurretPlacedTurn`](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/source-revisions/campaign/src/game/g_main.c#L2975), [`TurretTurnFirst`](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/src/game/gsc_host/g_cod1_turret_map_think.inc#L52), [`TurretTurnRegular`](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/src/game/gsc_host/g_cod1_turret_map_think.inc#L188), [`G_Cod1GscPlacedGunEvent`](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_gsc_test.c#L2968)

Проверки — [turret_turn](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/tests/run_campaign_turret_turn_test.py), [path_events](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/tests/run_campaign_path_events_test.py), [script_blast](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/tests/run_campaign_script_blast_test.py), [bipod_spawn](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/tests/run_campaign_bipod_spawn_test.py).

Связанные работы X14, M48, M70, M97. Архитектурные выводы 1.1, 1.2, 1.6, 2.5, 3.5.

### Автоматический поиск и доводка

Автоматический поиск без стрелка удерживает живую цель до 4000 мс включительно. Затем проверяет одного кандидата за такт. Запрос GSC сохранён отдельно. Учитываются место игрока в машине, линия огня и точка доводки, которую оружие запоминает до истечения срока. Проверены 50 сочетаний команды и типа цели и 60 случаев доводки. Проверка места в технике использует настоящий код входа и выхода. Движение самой машины здесь не моделируется.

[afda181d](https://github.com/QuistBit/CODPORT-SP/commit/afda181d23f80f6dca829e273db20bb658b9cae5) · [`TurretTurnPick`](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/src/game/gsc_host/g_cod1_turret_map_auto.inc#L62), [`TurretTurnEligible`](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/src/game/gsc_host/g_cod1_turret_map_auto.inc#L7), [`G_Cod1VehicleDriverCovered`](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_vehicle_seat.inc#L10), [`C1TT_TrackSentient`](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/src/game/bg_cod1_turret_target.h#L225)

Проверки — [turret_turn](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/tests/run_campaign_turret_turn_test.py), [vehicle_seat](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/tests/run_campaign_vehicle_seat_test.py), [turret_use](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/tests/run_campaign_turret_use_test.py).

Связанные работы M20, M22, M24, X75. Архитектурные выводы 2.3, 2.4, 3.2, 3.5.

### Стрелок и память цели

При занятом оружии учитываются позиция стрелка, противник, последнее ранение и запрос GSC. В течение 5 секунд с момента наблюдения оружие может наводиться на запомненную точку. Сценарий получает turretownerchange после физического освобождения. Запись срока в унаследованную строку не возвращает видимость прежнего бойца. Для 4913 поворотов проверен признак завершения. Есть отдельные случаи на границах 64 и 256 единиц, 1000 и 5000 мс. В испытании выбора входные данные ИИ, занятость и ответы мира задаются тестом.

[c940de3d](https://github.com/QuistBit/CODPORT-SP/commit/c940de3d4bbdf59231f65e0209ec6b9dd75cf902) · [`TurretGunnerDecide`](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/src/game/gsc_host/g_cod1_turret_map_gunner.inc#L289), [`TurretGunnerLost`](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/src/game/gsc_host/g_cod1_turret_map_gunner.inc#L226), [`TurretGunnerCommit`](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/src/game/gsc_host/g_cod1_turret_map_gunner.inc#L62), [`C1TU14_Drive`](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/src/game/bg_cod1_turret_unoccupied14.h#L22)

Проверки — [turret_turn](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/tests/run_campaign_turret_turn_test.py), [turret_visit](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/tests/run_campaign_turret_visit_test.py), [turret_use](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/tests/run_campaign_turret_use_test.py).

Связанные работы M20, M22, M48, M70, X09, X75. Архитектурные выводы 1.6, 2.3, 2.4, 3.2, 3.5.

### События одного выстрела

Одна команда ShootTurret сохраняет список получателей по ходу луча и одного стрелка. Для каждого получателя отправляется damage с величиной и источником, затем при необходимости death или turretownerchange оружию пострадавшего. Повторный вызов для того же получателя отклоняется. В обеих VM загружены исходные stand и common. При заданных результатах попаданий 17 и 8 проверены два получателя, порядок пробуждения потоков, гибель и освобождение второго оружия. Восемь повреждённых последовательностей отклонены до первого уведомления.

[13d52f53](https://github.com/QuistBit/CODPORT-SP/commit/13d52f53ff19c96fac7003da5cf8bbf15372cfe5) · [`native_turret_ray`](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/source-revisions/campaign/src/game/cod1_gsc/gsc_vm_native_turret_events.inc#L86), [`session_native_turret_ray`](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/source-revisions/campaign/src/game/cod1_gsc/gsc_session_r232_turrets.inc#L73), [`G_Cod1NativeTurretHitActor`](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_native_turret_events.inc#L58), [`native_turret_release`](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/source-revisions/campaign/src/game/cod1_gsc/gsc_vm_native_turret_events.inc#L145)

Проверки — [mg42_chain](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/tests/run_campaign_mg42_chain_test.py), [script_blast](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/tests/run_campaign_script_blast_test.py).

Связанные работы X09, X38, A68, M97. Архитектурные выводы 1.3, 1.4, 4.1, 4.4, 4.6, 6.4, 6.7.

### Попадания и урон

Установленный пулемёт с бойцом использует общую проверку попадания в часть тела. Смена исключаемой сущности при пробитии сохраняет источник урона. Возможны последовательные попадания в бойца, игрока и корпус машины. Выпадение оружия при гибели игрока допускает только подтверждённое новое выделение предмета. На 48 вариантах с заданными ответами трассировки проверены уменьшение урона 125 → 62 → 31, союзники, бессмертие и остановка на машине. Проверки уведомлений VM и физической последовательности разделены. Выстрел без владельца и пробитие материала с битом 0x10 остаются отдельными задачами.

[72802f65](https://github.com/QuistBit/CODPORT-SP/commit/72802f65ef1070bb6720b349eac2a84550e09216) · [`TurretShotInvoke`](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_turret_shot_host.inc#L67), [`TurretShotMapRay`](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/src/game/gsc_host/g_cod1_turret_map_ray.inc#L98), [`ActorBulletRay`](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_shoot.inc#L319), [`ActorBulletStrikeCommit`](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/src/game/gsc_host/g_cod1_actor_bullet.inc#L87), [`ActorPlayerDeathOwned`](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/src/game/gsc_host/g_cod1_actor_player_death.inc#L23)

Проверки — [actor_ray](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/tests/run_campaign_actor_ray_test.py), [player_death](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/tests/run_campaign_player_death_test.py), [actor_impact](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/tests/run_campaign_actor_impact_test.py), [melee_trigger](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/tests/run_campaign_melee_trigger_test.py), [world_shot](https://github.com/QuistBit/CODPORT-SP/blob/72802f65ef1070bb6720b349eac2a84550e09216/tools/tests/run_campaign_world_shot_test.py).

Связанные работы M78, M83, M97, X75, A68. Архитектурные выводы 1.6, 2.2, 2.3, 4.4, 4.6, 6.4, 6.7.

## Повторная сверка сценариев карты

Строгий профиль скомпилировал 807 из 809 модулей. Для Pathfinder связаны 140 модулей, включая 1041 функцию и 9801 место вызова. В 18 BSP есть назначение stand, в пяти есть prone. Три BSP содержат вариант без сценария стрелка. Карта может попадать в несколько групп. Счётчики относятся к зависимостям каждой карты и не складываются. В Pathfinder найдено 643 вычисляемых вызова, 233 вызова notify, 250 endon, 352 waittill и 28 waittillmatch. Конкретный адресат вычисляемого вызова может зависеть от данных времени исполнения.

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

## Оставшиеся связи

Следующие проверки должны охватить связку с реальными командами анимации бойца в положении лёжа и переходом в восстановление, выстрел из оружия без стрелка и большие числовые литералы. Полная цепочка миссии от постановки цели до смены карты ещё не подтверждена.
