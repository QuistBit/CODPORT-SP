# E0721 · связанные вызовы GSC и их обработчики

Срез [5ed65470](https://github.com/QuistBit/CODPORT-SP/commit/5ed65470d6baa5faff5f5b8124a8a25d8a9e7f02) ветки `optimization/native-game-runtime`. В [данных](GSC_LINK_STATUS.json) приведены 48 изменений после [предыдущей сверки](GSC_RUNTIME_LINKS.md), проверенные исходники, 33 графа, 95 обработанных мест и 10 оставшихся. Прежние измерения сохранены.

**31 из 33 графов привязан. В 22 из 31 все обращения к методам получили обработчик.** В девяти других остаётся 19 обращений с учётом повторов общих модулей. Это статическая проверка. Даже при полном наборе обработчиков могут отказать разрешение вычисляемого адреса, проверка типа, поток, физика или доступ к дереву.

| По одинаковым 31 графам | [a3a2d8ec](https://github.com/QuistBit/CODPORT-SP/commit/a3a2d8ec4019934cc13abb11953a52137d9c9f78) | [5ed65470](https://github.com/QuistBit/CODPORT-SP/commit/5ed65470d6baa5faff5f5b8124a8a25d8a9e7f02) |
|---|---:|---:|
| Вызовы методов | 94 174 | 94 174 |
| Графы со всеми обработчиками | 11 | 22 |
| Без обработчика с повторами между картами | 276 | 19 |
| Из них в обходе по именам от main | 179 | 12 |
| Разные места без обработчика | 105 | 10 |
| Разные имена без обработчика | 28 | 8 |

## Оставшиеся места

Группировка объединяет одинаковые модуль, функцию, строку, столбец, метод, число аргументов и вид вызова. В обходе по именам участвуют ссылки на функции. Выбор ветвей и вычисляемые адреса здесь не моделируются. Последний столбец означает, что модуль включён в граф, но именованный путь от main не установлен.

| Модуль, функция и место | Метод | Аргументы | По именам от main | Только в составе графа |
|---|---|---:|---|---|
| `_drones::large_group 259:3` | `makefakeai` | 0 | — | stalingrad |
| `_tankdrive::main 98:3` | `useby` | 1 | tankdrivecountry, tankdrivetown | credits, railyard |
| `_tankdrive::tank_hud_fireicon 280:27` | `isturretready` | 0 | tankdrivecountry, tankdrivetown | credits, railyard |
| `_tankdrive::friendly_tanks_think 503:2` | `addvehicletocompass` | 0 | tankdrivecountry, tankdrivetown | credits, railyard |
| `credits::launchcredit 1253:2` | `moveovertime` | 1 | credits | — |
| `pavlov::defense_stopwatch 1945:2` | `settimer` | 1 | pavlov | — |
| `pegasusday::objective_stopwatch 2773:2` | `settimer` | 1 | pegasusday | — |
| `powcamp::objective_stopwatch 113:2` | `settimer` | 1 | powcamp | — |
| `sewer::main 9:2` | `setreverb` | 3 | sewer | — |
| `stalingrad::spawn_explode_guys 8025:2` | `locklightvis` | 0 | stalingrad | — |

Разбор Carride прерывается в `give_health` на 1605:12. В Red Square первый такой отказ возникает в `enemy_officer_animate` на 1547:21. Литералы 9999999999 и 100000000000 больше диапазона int32. В Red Square ещё один такой литерал есть в `squad_assault`. Правило исходного преобразования требует подтверждения. В Stalingrad недоступны деревья `spotter` и `stalingrad_floaters`. У `maps/stalingrad_anim::floatguys` исполнение остаётся закрытым.

## Новые привязки

| Метод | Разные места | С повторами | В обходе по именам |
|---|---:|---:|---:|
| `fireturret` | 14 | 46 | 33 |
| `playerlinkto` | 11 | 26 | 13 |
| `rotatepitch` | 8 | 26 | 17 |
| `setflaggedanimrestart` | 8 | 24 | 12 |
| `setsoundblend` | 6 | 24 | 18 |
| `allowleanleft` | 5 | 5 | 5 |
| `allowleanright` | 5 | 5 | 5 |
| `joltbody` | 5 | 20 | 8 |
| `setswitchnode` | 5 | 17 | 9 |
| `getvehicleowner` | 4 | 19 | 10 |
| `movez` | 4 | 4 | 2 |
| `enablelinkto` | 3 | 3 | 3 |
| `makevehicleunusable` | 3 | 3 | 3 |
| `makevehicleusable` | 3 | 3 | 3 |
| `movex` | 3 | 3 | 3 |
| `setflaggedanim` | 3 | 10 | 7 |
| `viewkick` | 2 | 13 | 13 |
| `movey` | 1 | 1 | 1 |
| `setautopickup` | 1 | 4 | 1 |
| `setvelocity` | 1 | 1 | 1 |

## Сопоставление с исследованным списком

[325 записей E0671](../iteration-0669/WORKER_RESULTS.md) сверены с архивными вершинами трёх семейств. Для 322 подтверждена достижимость коммита. Три прерванные задачи сохраняют прежний статус без коммита.

Для [42 архитектурных выводов](../iteration-0669/ARCHITECTURE_REVIEW.md) выбраны текущие файлы с приоритетом версии кампании. С E0671 изменились 34 из 42 ссылочных файлов. Они затрагивают 41 вывод. С учётом прежних сверок 41 задач и 34 выводов связаны с проверенными областями кода. Это указатели для проверки, статус принятия архивной работы не менялся.

Для семи групп ниже выполнен 31 тест в двух режимах, с оптимизацией и с AddressSanitizer. Поле `current_blob` указывает версию теста на дату среза. Результаты относятся к соответствующим этапам. Сборка x86 прошла проверку GAME 86, CGAME 61 и наблюдателя. Для этой сверки игра не запускалась.

* На стороне сервера сверено 25 520 строк меток у 28 моделей, в том числе 21 с управлением корпусом и 12 с управлением оружием. Учтено 8 200 повторных обращений к кэшу.
* Для клиента на 27 моделях проверено 411 строк позы. У 20 моделей задействован корпус, у 11 задействовано оружие.
* Для огня проверено 3 813 траекторий и 440 циклов моделей. Учтено 80 пуль, 400 снарядов и 20 контролируемых отказов. Эти проверки используют данные установленной игры. Ресурсы в отчёт не включены.

### Деревья объектов и движение

Цели анимации, в том числе повтор и флаги, применяются к дереву выбранного объекта. Относительные перемещения и наклон используют общие фазы движения и завершение на серверном такте.

Чтение смещений корня клипа проверяется отдельно от пригодности полного скелета для воспроизведения.

[053b2ea9](https://github.com/QuistBit/CODPORT-SP/commit/053b2ea99914fa8f42b877ce9a3170417d0b4482) · [`entity_goal_operands`](https://github.com/QuistBit/CODPORT-SP/blob/5ed65470d6baa5faff5f5b8124a8a25d8a9e7f02/tools/source-revisions/campaign/src/game/cod1_gsc/gsc_vm_r232_actor_animations.inc#L310) · [`GscEntityGoalInvoke`](https://github.com/QuistBit/CODPORT-SP/blob/5ed65470d6baa5faff5f5b8124a8a25d8a9e7f02/src/game/gsc_host/g_cod1_entity_playback.inc#L51) · [`yaw_motion_invoke`](https://github.com/QuistBit/CODPORT-SP/blob/5ed65470d6baa5faff5f5b8124a8a25d8a9e7f02/src/game/cod1_gsc/gsc_vm_yaw_motion.inc#L20)

Связанные исследования X75, X68, X91. Архитектурные выводы 4.1, 5.1, 5.2, 5.4.

### Игрок

Разрешения наклона и заданная скорость учитываются при движении. Автоподбор меняет результат контакта с предметом, а импульс камеры доходит до угла и разброса.

Движение и клиентское предсказание проверены по компонентам. Плавность на мобильном устройстве здесь не измерялась.

[0bab9be9](https://github.com/QuistBit/CODPORT-SP/commit/0bab9be9ca48154092574cf54c73458aceac6f53) · [`PlayerNativeInvoke`](https://github.com/QuistBit/CODPORT-SP/blob/5ed65470d6baa5faff5f5b8124a8a25d8a9e7f02/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_player_natives.inc#L140)

Связанные исследования M66, M72. Архитектурные выводы 6.1, 6.5, 6.9.

### Звук и время жизни

Метод setSoundBlend принимает пару звуков с одной волной. Привязка учитывает время жизни объекта, смену потока и удаление. Оба конца диапазона проходят через клиентский микшер.

Завершение ожиданий проверяется и при повторном занятии номера объекта. Совпадения одного номера недостаточно для доставки старого события новому владельцу.

[779244a0](https://github.com/QuistBit/CODPORT-SP/commit/779244a0af7b36a949139a4f976ca4e29de0104e) · [`loop_sound_invoke`](https://github.com/QuistBit/CODPORT-SP/blob/5ed65470d6baa5faff5f5b8124a8a25d8a9e7f02/src/game/cod1_gsc/gsc_vm_loop_sound.inc#L43)

Связанные исследования X105, M40. Архитектурные выводы 2.1, 2.6, 4.7, 5.4.

### Игрок, области и контакт

Привязка игрока следует за меткой модели и сохраняет историю камеры. При движении области срабатывания обновляются столкновения и записи пути. Для бойца и техники различаются контакт, фильтр урона и активация.

Связь с моделью сама по себе не передаёт управление водителю.

[47b4edb2](https://github.com/QuistBit/CODPORT-SP/commit/47b4edb2f9b6e0a88c9adf8bb414d8756bbe2f4a) · [`entity_link_invoke`](https://github.com/QuistBit/CODPORT-SP/blob/5ed65470d6baa5faff5f5b8124a8a25d8a9e7f02/src/game/cod1_gsc/gsc_vm_entity_links.inc#L20) · [`EntityLinkInvoke`](https://github.com/QuistBit/CODPORT-SP/blob/5ed65470d6baa5faff5f5b8124a8a25d8a9e7f02/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_entity_links.inc#L517) · [`G_Cod1EntityLinkBrushFrame`](https://github.com/QuistBit/CODPORT-SP/blob/5ed65470d6baa5faff5f5b8124a8a25d8a9e7f02/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_entity_links.inc#L660)

Связанные исследования M72, M90, A43. Архитектурные выводы 6.2, 6.5, 6.9.

### Путь, корпус и башня

Переключение узлов действует на маршрут одной машины. Толчок корпуса и наведение учитываются при вычислении меток и клиентской позы. Флаги доступности, запрос водителя, регистрация оружия и сообщения о видимости используют живую запись машины.

Нужны посадка и выход игрока, режим управления и отдельная опора для техники типа 1. Проверка меток на модели не доказывает проходимость маршрута.

[978d724b](https://github.com/QuistBit/CODPORT-SP/commit/978d724bc0d93b20dca5ff540c1c901914316d7b) · [`GscVehicleSwitch`](https://github.com/QuistBit/CODPORT-SP/blob/5ed65470d6baa5faff5f5b8124a8a25d8a9e7f02/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_vehicle_methods.inc#L160) · [`GscVehicleAimFrame`](https://github.com/QuistBit/CODPORT-SP/blob/5ed65470d6baa5faff5f5b8124a8a25d8a9e7f02/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_vehicle_frame.inc#L216) · [`GscVehicleRegisterWeapon`](https://github.com/QuistBit/CODPORT-SP/blob/5ed65470d6baa5faff5f5b8124a8a25d8a9e7f02/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_vehicle_weapon.inc#L17)

Связанные исследования M97, X75. Архитектурные выводы 5.4, 5.5.

### Огонь и получение урона

Залп использует положение стволов в момент вызова. Луч, запуск снаряда, отдача и получение урона сохраняют сведения о конкретной машине. Реакция бойца и игрока допускает стрелка без записи живого бойца.

Действия уже отработавших стволов сохраняются, если следующий ствол не прошёл проверку.

[a683ca55](https://github.com/QuistBit/CODPORT-SP/commit/a683ca554719f02bace1da709fe221bc99594244) · [`GscVehicleDischarge`](https://github.com/QuistBit/CODPORT-SP/blob/5ed65470d6baa5faff5f5b8124a8a25d8a9e7f02/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_vehicle_fire.inc#L51) · [`G_Cod1VehicleProjectile`](https://github.com/QuistBit/CODPORT-SP/blob/5ed65470d6baa5faff5f5b8124a8a25d8a9e7f02/src/game/g_cod1_vehicle_projectile.inc#L58)

Связанные исследования M97, M34, M40, M85, X24. Архитектурные выводы 2.3, 2.6, 5.4, 5.5, 6.9.

### Сценарий, полёт и взрыв

fireTurret проходит через два исполнителя GSC, сеанс и GAME. Выбор стволов, попадание, полёт, материал, радиус урона, уведомления и эффекты клиента связаны с той же машиной. Вызовы с источником WORLD остаются отдельным случаем.

В составной проверке четырёх модулей использован контролируемый мир. Последовательность damage, death и trigger проверена для этого случая. Остальные сцены с огнём требуют отдельной живой проверки.

[5ed65470](https://github.com/QuistBit/CODPORT-SP/commit/5ed65470d6baa5faff5f5b8124a8a25d8a9e7f02) · [`vehicle_fire_invoke`](https://github.com/QuistBit/CODPORT-SP/blob/5ed65470d6baa5faff5f5b8124a8a25d8a9e7f02/src/game/cod1_gsc/gsc_vm_damage_command.inc#L245) · [`GscTestShotDispatch`](https://github.com/QuistBit/CODPORT-SP/blob/5ed65470d6baa5faff5f5b8124a8a25d8a9e7f02/src/game/gsc_host/g_cod1_damage_command.inc#L139) · [`VehicleProjectileFrame`](https://github.com/QuistBit/CODPORT-SP/blob/5ed65470d6baa5faff5f5b8124a8a25d8a9e7f02/src/game/g_cod1_vehicle_flight.inc#L104)

Связанные исследования M98, A43, M40, M90. Архитектурные выводы 2.6, 6.2, 6.4.

## Результаты по картам

[Проверка](../../../../../tools/tests/run_campaign_script_inventory.py) использует [компилятор и загрузчик](../../../../../tools/tests/campaign_script_inventory.c) с обычным профилем карты, 21 общим модулем и дополнительными зависимостями размещений BSP. Входы относятся к обязательным функциям из размещений. Прочерк в числовом столбце означает, что предыдущая стадия не завершилась.

| Карта | Модули | Входы | Листья | Вызовы методов | Без метода | Что остаётся |
|---|---:|---:|---:|---:|---:|---|
| airfield | 97/97 | 10 | 760 | 3729 | 0 | — |
| allied_start | 46/46 | 0 | 605 | 2037 | 0 | — |
| berlin | 117/117 | 35 | 645 | 2963 | 0 | — |
| brecourt | 143/143 | 43 | 696 | 3342 | 0 | — |
| burnville | 163/163 | 42 | 670 | 3285 | 0 | — |
| carride | 150/151 | — | — | — | — | Целое вне int32, 1605:12 |
| chateau | 116/116 | 21 | 665 | 3089 | 0 | — |
| credits | 157/157 | 28 | 714 | 3658 | 4 | addvehicletocompass, isturretready, moveovertime, useby |
| dam | 121/121 | 31 | 766 | 3944 | 0 | — |
| dawnville | 141/141 | 33 | 699 | 3469 | 0 | — |
| factory | 113/113 | 51 | 627 | 2960 | 0 | — |
| hurtgen | 142/142 | 25 | 670 | 3111 | 0 | — |
| pathfinder | 140/140 | 26 | 715 | 3600 | 0 | — |
| pavlov | 106/106 | 45 | 712 | 3435 | 1 | settimer |
| pegasusday | 121/121 | 47 | 686 | 3083 | 1 | settimer |
| pegasusnight | 114/114 | 47 | 750 | 3110 | 0 | — |
| powcamp | 163/163 | 47 | 642 | 3072 | 1 | settimer |
| railyard | 130/130 | 47 | 691 | 3457 | 3 | addvehicletocompass, isturretready, useby |
| redsquare | 101/102 | — | — | — | — | Целое вне int32, 1547:21 |
| rocket | 77/77 | 28 | 636 | 2754 | 0 | — |
| ru_stalingrad | 46/46 | 0 | 605 | 2034 | 0 | — |
| sewer | 85/85 | 42 | 608 | 2588 | 1 | setreverb |
| ship | 74/74 | 20 | 658 | 2649 | 0 | — |
| stalingrad | 111/111 | 17 | 1139 | 3921 | 2 | locklightvis, makefakeai · закрыта floatguys |
| tankdrivecountry | 77/77 | 6 | 726 | 3326 | 3 | addvehicletocompass, isturretready, useby |
| tankdrivetown | 101/101 | 21 | 807 | 4111 | 3 | addvehicletocompass, isturretready, useby |
| training | 106/106 | 13 | 683 | 2970 | 0 | — |
| trainstation | 109/109 | 48 | 611 | 2605 | 0 | — |
| truckride | 98/98 | 12 | 758 | 3712 | 0 | — |
| uk_6ab | 46/46 | 0 | 605 | 2033 | 0 | — |
| uk_sas | 46/46 | 0 | 605 | 2037 | 0 | — |
| us_intro | 46/46 | 0 | 605 | 2063 | 0 | — |
| us_mid | 46/46 | 0 | 605 | 2027 | 0 | — |

## Что ещё проверять

Итоги по 31 графу с повторениями включают 785 обязательных входов, 21 364 привязки листьев, 19 895 вычисляемых обращений, 8 603 waittill, 737 waittillmatch, 6 933 endon и 6 212 notify. Для корректной доставки нужны правильная очередь, время жизни обоих участников и обработка остановки потока. Подсчёт вызовов не показывает, дошло ли каждое уведомление.

В очереди остаются смена водителя, работа расчёта стационарной установки по кадрам, совместное воспроизведение деревьев, проверка поправки времени в jumpers из вывода 6.7 и полное сохранение состояний VM и мира. Сквозное прохождение не измерялось.
