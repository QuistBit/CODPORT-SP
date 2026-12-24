# E0721 · от вызова GSC до игрового объекта

В [aa99a5d3](https://github.com/QuistBit/CODPORT-SP/commit/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a) на ветке `optimization/native-game-runtime` для всех **94 174 обращений к методам в 31 привязанном графе** найден обработчик. Из общего числа 33 графов два останавливаются на разборе чисел. Этот результат характеризует привязку. Исполнение каждого маршрута и прохождение кампании ещё предстоит проверить.

[Предыдущая сверка](GSC_LINK_STATUS.md) · [Реестр и графы в JSON](GSC_EXECUTION.json) · [Программа обхода](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/tests/run_campaign_script_inventory.py)

| Одинаковый набор модулей и точек входа | [5ed65470](https://github.com/QuistBit/CODPORT-SP/commit/5ed65470d6baa5faff5f5b8124a8a25d8a9e7f02) | [aa99a5d3](https://github.com/QuistBit/CODPORT-SP/commit/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a) |
|---|---:|---:|
| Графы со всеми методами | 22 | 31 |
| Обращения без обработчика с учётом повторов общих модулей | 19 | 0 |
| Из них достижимы от main по именам | 12 | 0 |
| Уникальные места | 10 | 0 |
| Разные имена | 8 | 0 |

## Какие связи добавлены

Последняя колонка показывает число графов, в которых место встречается при обходе по именам. Подключение файла через общий модуль может добавить то же место в другие графы. Участие в графе не означает, что этот путь будет выбран.

| Модуль и функция | Строка | Метод | Карты | По именам |
|---|---:|---|---|---:|
| `maps/_drones::large_group` | 259 | `makefakeai` | stalingrad | 0 |
| `maps/_tankdrive::main` | 98 | `useby` | credits, railyard, tankdrivecountry, tankdrivetown | 2 |
| `maps/_tankdrive::tank_hud_fireicon` | 280 | `isturretready` | credits, railyard, tankdrivecountry, tankdrivetown | 2 |
| `maps/_tankdrive::friendly_tanks_think` | 503 | `addvehicletocompass` | credits, railyard, tankdrivecountry, tankdrivetown | 2 |
| `maps/credits::launchcredit` | 1253 | `moveovertime` | credits | 1 |
| `maps/pavlov::defense_stopwatch` | 1945 | `settimer` | pavlov | 1 |
| `maps/pegasusday::objective_stopwatch` | 2773 | `settimer` | pegasusday | 1 |
| `maps/powcamp::objective_stopwatch` | 113 | `settimer` | powcamp | 1 |
| `maps/sewer::main` | 9 | `setreverb` | sewer | 1 |
| `maps/stalingrad::spawn_explode_guys` | 8025 | `locklightvis` | stalingrad | 1 |

В цепочке `maps/_tankdrive` → `maps/_t34` скрипт выбирает дерево и запускает поток игрока. Вызов `useBy` передаёт активатора ожидающим `trigger`. Команда водителя обновляет корпус и прицел. При готовом орудии уведомление `turret_fire` будит сценарий, который вызывает `FireTurret` и `setAnimKnobRestart`. Индикатор проверяет `isTurretReady`. В этом срезе посадка и чтение из второго модуля проверены вместе. Выстрел, траектория и команды анимации имеют отдельные проверки.

## Проверка исследованного списка

Сверены все 325 ID из [E0671](../iteration-0669/WORKER_RESULTS.md) и 42 [вывода](../iteration-0669/ARCHITECTURE_REVIEW.json). По исходным веткам подтверждена достижимость 322 различных коммитов. Статус трёх [прерванных задач](../../../../deferred-research/README.md) сохранён. Для всех 42 путей выбран действующий исходник с учётом профиля кампании. Изменились 34 файла, затронув 41 вывод. Различие версии само по себе не означает изменение вывода.

Индекс связывает 43 задач и 35 выводов с конкретными изменениями. Ссылки показывают зависимость и не присваивают исследованию статус полной интеграции. Сохранены исходные решения, ссылки на прежние проверки и версии файлов. В JSON отмечены 16 последующих изменений кода. В ходе работы для семи групп проверены 22 разных теста с оптимизацией и с AddressSanitizer. Среди них есть проверки с управляемыми подменами внешнего окружения. Сборка GAME x86 согласована с CGAME и ENGINE по ABI 86/61.

### Готовность башни и компас

Техника на компасе учитывает место в пуле, видимость и занятость. isTurretReady сравнивает знаковую задержку и дважды проверяет владельца.

Проверены 65 536 пар координат и границы времени маркера. Геометрию клиентского слоя ещё нужно оценить на самой карте.

[58f34f16](https://github.com/QuistBit/CODPORT-SP/commit/58f34f16a7e505c3755d3a7652b3645b7f6d47ec) · [`C1VCM14_Pack`](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/src/game/bg_cod1_vehicle_compass14.h#L49) · [`GscVehicleReadState`](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_vehicle_methods.inc#L327)

Связанные исследования M97, A94. Архитектурные выводы 5.4, 6.5.

Проверки — [vehicle_compass](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/tests/run_campaign_vehicle_compass_test.py), [vehicle_switch_link](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/tests/run_campaign_vehicle_switch_link_test.py).

### Таймеры и подписи

Таймеры, локализованная подпись и moveOverTime проходят через VM, Session, GAME и команду CGAME с общей шкалой времени. Проверены 256 слотов и границы округления.

Для девяти отрисовок таймера прочитаны три исходные подписи и данные шрифта. Проверка команд отрисовки не измеряет итог на экране. Чтение индекса label остаётся открытым.

[81453937](https://github.com/QuistBit/CODPORT-SP/commit/814539379eb46cf4fb81a7de997fac2f83ec7a1d) · [`hud_method_invoke`](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/src/game/cod1_gsc/gsc_vm_hud_elements.inc#L167) · [`GscTestHudInvoke`](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/src/game/gsc_host/g_cod1_hud_elements_host.inc#L90) · [`CG_Cod1HudElementsDraw`](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/src/cgame/cg_cod1_hud_elements.inc#L132)

Связанные исследования A94. Архитектурные выводы 4.4, 5.4.

Проверки — [hud_timed](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/tests/run_campaign_hud_timed_test.py), [hud_draw](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/tests/run_campaign_hud_draw_test.py).

### Звук помещений

setReverb допускает первый корневой поток. В программном звуковом тракте связаны команда CGAME, исходные данные 26 помещений, голоса, циклы, потоки и затухание.

Проверены 12 режимов x87 и 5 431 296 стереопар на набор. Дополнительный тракт OpenAL/EAX в эту проверку не входит.

[ddafeb3a](https://github.com/QuistBit/CODPORT-SP/commit/ddafeb3ab9701329a6fcbe02d002731bb8e50c49) · [`CG_Cod1ReverbCommand`](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/src/cgame/cg_cod1_reverb.inc#L27) · [`S_Cod1ReverbMix`](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/src/client/snd_cod1_reverb.inc#L260)

Связанные исследования A23, A05. Архитектурные выводы 4.7, 2.6.

Проверки — [player_motion](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/tests/run_campaign_player_motion_test.py), [blend_pcm](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/tests/run_campaign_blend_pcm_test.py), [sound_blend](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/tests/run_campaign_sound_blend_test.py).

### Модели и освещение

Модель после makeFakeAI сохраняет своё дерево и форму при setModel, перемещении и удалении. lockLightVis и unlockLightVis меняют флаги текущего объекта.

Проверены оба интерпретатора и 25 переходов и отказов модели. Паритет освещения в рендерере не установлен.

[9ffbda59](https://github.com/QuistBit/CODPORT-SP/commit/9ffbda599842badc7e311929f2134be3c3ed9cb6) · [`G_Cod1ModelWorldAction`](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/src/game/gsc_host/g_cod1_model_flags.inc#L72) · [`entity_collision_invoke`](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/src/game/cod1_gsc/gsc_vm_entity_collision.inc#L23)

Связанные исследования X105, X75. Архитектурные выводы 2.1, 5.4.

Проверки — [model_flags](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/tests/run_campaign_model_flags_test.py), [placed_origin](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/tests/run_campaign_placed_origin_test.py), [move_world](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/tests/run_campaign_move_world_test.py), [script_chain](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/tests/run_campaign_script_chain_test.py).

### Движение и подвеска

У гусеничной техники работают шесть контактов подвески. Команда водителя проходит через разворот, разгон, проверку капсулы, ступень и пересчёт скорости. Пустая машина после выхода тормозит с нейтральной командой.

Проверены 361 направление, 1 401 уклон и 26 направлений выхода из пересечения. Воспроизведение звука двигателя и движение гусениц проверяются отдельно.

[3e0f1c84](https://github.com/QuistBit/CODPORT-SP/commit/3e0f1c8417884c5aef80cc2da4e0e1b956a0d811) · [`C1VW14_Contact`](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/source-revisions/campaign/src/game/bg_cod1_vehicle_ground14.h#L8) · [`C1VD14_Begin`](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/source-revisions/campaign/src/game/bg_cod1_vehicle_drive14.h#L78) · [`C1VD14_Move`](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/source-revisions/campaign/src/game/bg_cod1_vehicle_move14.h#L169) · [`GscVehicleDriveFrame`](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_vehicle_driver.inc#L72)

Связанные исследования M66, M72, M97. Архитектурные выводы 6.1, 6.5, 5.4.

Проверки — [vehicle_ground](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/tests/run_campaign_vehicle_ground_test.py), [vehicle_drive](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/tests/run_campaign_vehicle_drive_test.py), [vehicle_move](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/tests/run_campaign_vehicle_move_test.py), [world_contact](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/tests/run_campaign_world_contact_test.py), [recovery](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/tests/run_campaign_recovery_test.py).

### Кнопка огня и прицел

Когда орудие готово и кнопка нажата, turret_fire попадает в очередь до расчёта новой цели. Препятствие между стволом и вспышкой отменяет луч от глаза. Перезарядка меняется с шагом в 50 мс.

Угол, наклон, столкновения, 34 прерывания движения и 73 прерывания прицеливания проверены на компонентах. Полный цикл с анимацией и полётом снаряда в миссии не измерялся.

[f5dca49a](https://github.com/QuistBit/CODPORT-SP/commit/f5dca49a6bb7360fe1cd4d91de4235de6891e503) · [`GscVehicleDriverWeapon`](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_vehicle_driver_weapon.inc#L32) · [`C1VA14_Aim`](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/source-revisions/campaign/src/game/bg_cod1_vehicle_aim14.h#L86) · [`GscVehicleDischarge`](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_vehicle_fire.inc#L51)

Связанные исследования M40, M97. Архитектурные выводы 2.6, 6.5, 6.9.

Проверки — [vehicle_aim](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/tests/run_campaign_vehicle_aim_test.py), [vehicle_driver](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/tests/run_campaign_vehicle_driver_test.py), [vehicle_fire](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/tests/run_campaign_vehicle_fire_test.py).

### Игрок и место водителя

useBy ставит trigger с активатором в очередь и вызывает обработчик GAME. В двух модулях проверены посадка, владелец, готовность орудия и выход через другую машину. Для tag_player используется реальная привязка. Поза при выходе берётся из tag_detach или от корпуса.

В тесте источником поз служат контролируемые матрицы. Проверены оба интерпретатора, 13 вариантов отказа useBy и 64 прерывания при чтении точек. Остаются автоматический выход, ограничения вида лёжа и обработчики других типов объектов.

[aa99a5d3](https://github.com/QuistBit/CODPORT-SP/commit/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a) · [`entity_use_by_invoke`](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/source-revisions/campaign/src/game/cod1_gsc/gsc_vm_use_by.inc#L31) · [`GscVehicleSeatChange`](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_vehicle_seat.inc#L167) · [`G_Cod1VehicleSeatBinding`](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_entity_links.inc#L458)

Связанные исследования M90, M97, A43, X75. Архитектурные выводы 1.3, 1.4, 2.1, 6.2, 6.4, 6.9.

Проверки — [use_by](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/tests/run_campaign_use_by_test.py), [vehicle_seat](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/tests/run_campaign_vehicle_seat_test.py), [player_link](https://github.com/QuistBit/CODPORT-SP/blob/aa99a5d3e1a7ae2e380bb9274eb8a71b29d8fe5a/tools/tests/run_campaign_player_link_test.py).

## Результаты по картам

Анализатор обходит 21 общую точку входа, сценарии карты, имена из BSP и квалифицированные обращения. Повторно использованные модули считаются в каждом графе. Проверены 2 117 запросов для актёров, 343 для узлов и 91 для стационарных орудий.

| Карта | Собрано модулей | Дескрипторы | Листья | Методы | Без обработчика | Ограничение |
|---|---:|---:|---:|---:|---:|---|
| airfield | 97/97 | 10 | 760 | 3729 | 0 | — |
| allied_start | 46/46 | 0 | 605 | 2037 | 0 | — |
| berlin | 117/117 | 35 | 645 | 2963 | 0 | — |
| brecourt | 143/143 | 43 | 696 | 3342 | 0 | — |
| burnville | 163/163 | 42 | 670 | 3285 | 0 | — |
| carride | 150/151 | — | — | — | — | Целое вне int32, 1605:12 |
| chateau | 116/116 | 21 | 665 | 3089 | 0 | — |
| credits | 157/157 | 28 | 714 | 3658 | 0 | — |
| dam | 121/121 | 31 | 766 | 3944 | 0 | — |
| dawnville | 141/141 | 33 | 699 | 3469 | 0 | — |
| factory | 113/113 | 51 | 627 | 2960 | 0 | — |
| hurtgen | 142/142 | 25 | 670 | 3111 | 0 | — |
| pathfinder | 140/140 | 26 | 715 | 3600 | 0 | — |
| pavlov | 106/106 | 45 | 712 | 3435 | 0 | — |
| pegasusday | 121/121 | 47 | 686 | 3083 | 0 | — |
| pegasusnight | 114/114 | 47 | 750 | 3110 | 0 | — |
| powcamp | 163/163 | 47 | 642 | 3072 | 0 | — |
| railyard | 130/130 | 47 | 691 | 3457 | 0 | — |
| redsquare | 101/102 | — | — | — | — | Целое вне int32, 1547:21 |
| rocket | 77/77 | 28 | 636 | 2754 | 0 | — |
| ru_stalingrad | 46/46 | 0 | 605 | 2034 | 0 | — |
| sewer | 85/85 | 42 | 608 | 2588 | 0 | — |
| ship | 74/74 | 20 | 658 | 2649 | 0 | — |
| stalingrad | 111/111 | 17 | 1139 | 3921 | 0 | — · закрыта floatguys |
| tankdrivecountry | 77/77 | 6 | 726 | 3326 | 0 | — |
| tankdrivetown | 101/101 | 21 | 807 | 4111 | 0 | — |
| training | 106/106 | 13 | 683 | 2970 | 0 | — |
| trainstation | 109/109 | 48 | 611 | 2605 | 0 | — |
| truckride | 98/98 | 12 | 758 | 3712 | 0 | — |
| uk_6ab | 46/46 | 0 | 605 | 2033 | 0 | — |
| uk_sas | 46/46 | 0 | 605 | 2037 | 0 | — |
| us_intro | 46/46 | 0 | 605 | 2063 | 0 | — |
| us_mid | 46/46 | 0 | 605 | 2027 | 0 | — |

## Что ещё может прервать исполнение

* Два исходника содержат числовые литералы за пределами int32. Первая остановка в `carride` на строке 1605, в `redsquare` на строке 1547. Нужна проверка правила преобразования. Сценарии сохранены без исправлений.
* У `maps/stalingrad_anim::floatguys` не найдено дерево `stalingrad_floaters`. Эта точка не использовалась для подтверждения работающей анимации.
* На 31 граф приходится 19 895 вычисляемых обращений, 8 603 waittill, 737 waittillmatch, 6 933 endon и 6 212 notify. Конкретный адрес, поколение владельца и момент доставки определяются при исполнении.
* В работе остаются освобождение места при гибели игрока или машины, полный цикл стационарного орудия, проверка времени в jumpers из вывода 6.7 и полное состояние сохранения игры.
