# E0721 · исполнение связанных сценариев и откат движения

В [99a2d032](https://github.com/QuistBit/CODPORT-SP/commit/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d) на ветке `optimization/native-game-runtime` проверен установленный модуль `animscripts/predict.gsc` с двумя исполнителями VM. В движущемся примере высота бойца последовательно менялась с 7 до 6, 3 и −2. После EndPrediction высота снова равнялась 7. Все три вызова LerpPosition получили сохранённые координаты и углы, включая компоненту Z. На неподвижном бойце высота оставалась равна 7.

[Реестр с привязками к коду](GSC_PREDICTION.json) · [Предыдущая сверка графов 33 карт](GSC_EXECUTION.md) · [Архив 325 работ](../iteration-0669/WORKER_RESULTS.md) · [42 архитектурных вывода](../iteration-0669/ARCHITECTURE_REVIEW.md)

Для 322 работ повторно проверена принадлежность коммита архивной ветке. Три записи без коммита остались без изменений. По сравнению с исходной оценкой изменились 34 из 42 ссылочных файлов. Они затрагивают 41 вывод. Связь с кодом не повышает оценку готовности автоматически.

## Проверенная цепочка

Режим без архива использует четыре небольших тестовых модуля. При передаче локального PK3 загружается весь исходный модуль без редактирования. В обоих случаях работают компилятор, очередь VM, физический расчёт и журнал XAnim порта. Объект, его модель, клип и ответы трассировки задаёт стенд. Проверка контроллера выполняется отдельно.

| Шаг | Что проверялось |
|---|---|
| BeginPrediction → start | Вход с текущим владельцем, сохранение дерева и полей, создание списка команд |
| tumbleWall → getNotetrack | Новый поток успевает подписаться. Пересечение метки, ответ без значения и конец клипа не оставляют зависших задач |
| stumbleWall → PredictOriginAndAngles | Путь без столкновения, три шага и три записи для воспроизведения |
| groundEntChanged → EndPrediction | В тестовых модулях одна потеря опоры будит один поток. При его исполнении восстановленная опора равна world. Неподвижный боец не отправляет событие |
| playback → moveH → end | Вычисляемый вызов, PredictAnim без повторной метки, LerpPosition, ожидание 50 мс и удаление обработанных записей |

В установленном наборе карт у 29 объектов задано `script_balcony = 1`. В Pathfinder это запись 1877, офицер у окна. Карты и число записей — airfield (3), berlin (2), burnville (1), carride (1), chateau (10), factory (1), pathfinder (1), powcamp (1), redsquare (2), sewer (4), ship (1), trainstation (2). Этот признак сам по себе не гарантирует выбор ветви. Для неё требуется подходящая поза, затем проверка контакта в death::testPrediction.

## Активные изменения

### Гибель и смена водителя

После смертельного урона снимается связь водителя с машиной. При удалении объекта очищается вторая сторона связи. Запрос владельца, проверка готовности и выстрел сверяют ту же жизнь и посадку. В тесте trigger запускает два turret_fire, затем fireTurret, урон и lockLightVis. Стенд задаёт контакты и точки крепления. Проверены 40 освобождений и смен владельца. Стационарные орудия имеют отдельный путь.

[4831d6c5](https://github.com/QuistBit/CODPORT-SP/commit/4831d6c54a559dc6a16e0601f4c24a0217bf532c) · [`G_Cod1VehicleAfterDeath`](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_vehicle_seat.inc#L230), [`GscVehicleForgetDriver`](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_vehicle_host.inc#L304), [`GscVehicleSeatProof`](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_vehicle_methods.inc#L288)

Проверки — [actor_ray](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/tests/run_campaign_actor_ray_test.py), [player_death](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/tests/run_campaign_player_death_test.py), [script_blast](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/tests/run_campaign_script_blast_test.py), [vehicle_retirement](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/tests/run_campaign_vehicle_retirement_test.py), [vehicle_driver](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/tests/run_campaign_vehicle_driver_test.py), [vehicle_fire](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/tests/run_campaign_vehicle_fire_test.py), [vehicle_seat](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/tests/run_campaign_vehicle_seat_test.py), [vehicle_switch_link](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/tests/run_campaign_vehicle_switch_link_test.py), [world_shot](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/tests/run_campaign_world_shot_test.py), [vehicle_chain](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/tests/run_campaign_vehicle_chain_test.py), [player_link](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/tests/run_campaign_player_link_test.py).

Связанные работы M97, M90, A43. Архитектурные выводы 2.1, 6.2, 6.9.

### Срок wait

Убрана однократная прибавка 50 мс для jumpers. До исправления четыре одинаковых ожидания в одной VM получали сроки 100, 50, 50, 50 мс. Теперь при старте от нуля все четыре получают 50 мс. Очередь на самой правой границе обслуживается отдельно. Проверены 48 расписаний, включая разные частоты кадров. Маршрут Training после изменения целиком не запускался.

[81ce056d](https://github.com/QuistBit/CODPORT-SP/commit/81ce056d522c46648e51bee1715dc918f1bff8d9) · [`r237_timed_wait`](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/source-revisions/campaign/src/game/cod1_gsc/gsc_vm_r237_frame_buckets.inc#L75)

Проверки — [wait_deadline](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/tests/run_campaign_wait_deadline_test.py), [script_chain](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/tests/run_campaign_script_chain_test.py), [use_by](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/tests/run_campaign_use_by_test.py).

Связанные работы X33, X55, A43. Архитектурные выводы 1.4, 4.4, 6.4, 6.7.

### Остановка автоматического шага

Когда после частичного шага установлен бит 0x10000, обработка этого слота прекращается. Операция не публикует завершение анимации и не повторяет уже переданную метку. На пути обучения сохранены 35 прежних случаев и добавлены 20 проверок прерывания, бюджета, перехода к следующему бойцу и очистки флага.

[de9fc208](https://github.com/QuistBit/CODPORT-SP/commit/de9fc208488a69dbd5041817f8b401b14a738b0a) · [`ActorClockSuppress`](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_turret_host.inc#L636)

Проверки — [clock_suppression](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/tests/run_campaign_clock_suppression_test.py).

Связанные работы X01, X33. Архитектурные выводы 4.1, 4.2, 4.5, 6.6.

### Владелец прогноза

Прогноз принимает только текущий поток выбранной death::main или его подтверждённое продолжение. Проверяются задача, экземпляр VM, Session, боец, поколение кадра и дерево анимации. 45 проверок владельца охватывают первичный вход, потомков, возобновление и отказы. Сама проверка владельца не вычисляет движение.

[b439012a](https://github.com/QuistBit/CODPORT-SP/commit/b439012ad005892e2085dda501e903036874aa42) · [`R243MapPrediction`](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/src/game/cod1_gsc/gsc_vm_map_main.inc#L229), [`MapSessionPrediction`](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/src/game/cod1_gsc/gsc_session_map_main.inc#L125), [`GscMapPredictionFrame`](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_native_thread_frame.inc#L130)

Проверки — [prediction_owner](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/tests/run_campaign_prediction_owner_test.py).

Связанные работы M45, X55, X33. Архитектурные выводы 1.4, 4.2, 4.4, 6.4.

### Передача main контроллеру и откат

Восстановлен откат изменений карты в разреженном XAnim, включая дополнительный шаг после передачи main контроллеру. В прогноз входят установка анимации, её метка, поворот и режим без гравитации. При ручном воспроизведении обычное движение не перезаписывает позицию. Проверены 26 узлов часов, отдельная регистрация, смена фазы и владельца. По M45 в восстановление входят 382 байта полей. Два угла взгляда Actor и поле опоры сетевой сущности находятся вне этих диапазонов.

[4721da71](https://github.com/QuistBit/CODPORT-SP/commit/4721da71b7f97f3d421fa0ed264f0c260cd7788d) · [`ActorReserveExchange`](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/src/game/gsc_host/g_cod1_actor_reserve.inc#L302), [`ActorMapReservedClock`](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/src/game/gsc_host/g_cod1_actor_map_clock.inc#L35), [`ActorMapReservedMain`](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_locomotion_select.inc#L371), [`ActorXAnimFrameCommit`](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_face_frame.inc#L527), [`ActorMapManualPosition`](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/src/game/gsc_host/g_cod1_actor_path_step.inc#L643)

Проверки — [prediction_reserve](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/tests/run_campaign_prediction_reserve_test.py).

Связанные работы M45, X01, X55, M10. Архитектурные выводы 2.2, 4.1, 4.2, 4.3, 4.5, 6.6.

### Исполнение исходного GSC

Выполнены start, stumbleWall или tumbleWall, playback и end из установленного animscripts/predict.gsc. Проверены переходы через waittill с меткой и без неё, три записи движения, последующее обращение по указателю на функцию, LerpPosition и выход из nophysics. 16 вариантов исходного модуля и 8 синтетических цепочек для двух интерпретаторов, двух запусков VM и двух видов движения. Клип, модель и трассы заданы тестом. Полный путь death::main с выбором клипа, столкновением с перилами и переходом в тело в эту проверку не входит.

[99a2d032](https://github.com/QuistBit/CODPORT-SP/commit/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d) · [`G_Cod1ActorPredictionInvoke`](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/src/game/gsc_host/g_cod1_actor_reserve.inc#L547), [`ActorPredictionPublish`](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_locomotion_resources.inc#L1090)

Проверки — [prediction_chain](https://github.com/QuistBit/CODPORT-SP/blob/99a2d032b555f8460ed7f8ba3c9f6c963fe87d5d/tools/tests/run_campaign_prediction_chain_test.py).

Связанные работы M45, X55. Архитектурные выводы 4.1, 4.4, 4.5, 6.4.

## Воспроизведение проверки

В среде MSVC x86 из корня ветки задайте переменную PowerShell `$archive` с путём к локальному PK3 с этим модулем. Оба варианта работают без запуска карты.

```powershell
python -B tools/tests/run_campaign_prediction_chain_test.py
python -B tools/tests/run_campaign_prediction_chain_test.py --archive $archive
python -B tools/tests/run_campaign_prediction_chain_test.py --archive $archive --asan
```

В этой серии проверено 18 компонентов в оптимизированной сборке и с AddressSanitizer. Сборка [4721da71](https://github.com/QuistBit/CODPORT-SP/commit/4721da71b7f97f3d421fa0ed264f0c260cd7788d) прошла проверку GAME 86, пары с CGAME 61 и наблюдателя. Следующий коммит изменил только тест. Игра в этой серии не запускалась, производительность и продвижение по картам заново не измерялись.

Открыты смена режима движения в середине повторного шага контроллера, работа стационарных орудий с бойцами на обычной карте, три числовых литерала в carride и redsquare, а также полное сохранение и загрузка.
