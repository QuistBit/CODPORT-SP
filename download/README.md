# CODPORT-SP E0733 · Кампания · Windows x86

[Скачать ZIP](https://raw.githubusercontent.com/QuistBit/CODPORT-SP/refs/heads/downloads/e0733-campaign-x86-lite/download/CODPORT-SP-E0733-Campaign-x86-Lite.zip)

## Обновление E0724–E0732

При прямом запуске замените комплект из четырёх файлов в тех же местах, что и раньше. В комплект входят `WolfSP.exe`, `qagamex86.dll`, `cgamex86.dll` и `uix86.dll`. Сохраните свой профиль и назначения клавиш. Переименовывать игровые архивы или изменять файлы GSC не требуется. Дополнительные параметры запуска не требуются. Если загрузка снова прервётся, в `main/console.log` ищите строки с `[GSC binding]` и первую ошибку `[GSC R77]`.

Для отдельной установки распакуйте архив в доступную для записи папку. Нужна установленная Call of Duty (2003) для ПК и драйвер OpenGL. Игровые ресурсы, сценарии, сохранения и внешние графические библиотеки в архив не входят. Скрипты запуска `Pathfinder.cmd`, `Burnville.cmd`, `Dawnville.cmd` и `TankDriveCountry.cmd` используют `spmap` и отдельный профиль без читов. Если игра не найдена автоматически, перетащите на нужный CMD папку установки с подкаталогом `Main`. При таком запуске журнал находится в `profile/main/console.log`.

## Запуск Pathfinder

В Pathfinder сценарий маяка запрашивает назначение кнопки действия до передачи управления. Язык интерфейса и посторонние привязки вне таблицы команд игры больше не мешают этому запросу. Пока первый снимок игры ещё не поступил, запрос может получить ответ от уже загруженного локального клиента в пределах подтверждённого запуска. Действие без назначения возвращает штатный результат `KEY_UNBOUND`. Если запуск прерван, окно ошибки показывает причину и строку GSC, когда она известна.

## Что изменилось в E0733

* Исправлена остановка в `beacon_think` на строке 1119 при отрицательном `sv_serverid`. Идентификатор берётся из счётчика времени, у которого может быть установлен старший бит. Сервер и клиент сохраняют и сверяют все 32 бита. Проверки совпадения карты, состояния загрузки и владельца запроса продолжают действовать. Исправление находится в `WolfSP.exe`.
* При обходе тела погибшего бойца расчёт пути учитывает, что игровой объект может остаться на месте после удаления из команды. Устаревший объект по-прежнему отклоняется.


## Проверка на Windows

В тесте запроса кнопки действия воспроизведён отказ на исходном коде при `sv_serverid=-1966583677`. После правки прошли 96 запросов в каждой из двух конфигураций, включая AddressSanitizer. В обычном запуске без читов Pathfinder прошёл загрузку и высадку. На той же библиотеке GAME перед изменением `WolfSP.exe` в отдельном прогоне с бессмертием активированы оба маяка. У двери дома союзник дошёл до цели, а переход от боя к сценарию удара по двери остановился. Работа над ним продолжается.

Проверка на RedMagic 11 Pro в DroidDeck с FEX пока не проводилась. Полное прохождение кампании и перенос сохранений с активными сценариями не подтверждены. Carride и Red Square по-прежнему останавливаются на целых литералах за пределами int32. Не используйте эту сборку для обновления старых сохранений.

[Исходный код](https://github.com/QuistBit/CODPORT-SP/tree/bc3f870ddccc5a94d4e34269e38eadadd4a39edb) · [Клавиши](https://github.com/QuistBit/CODPORT-SP/blob/bc3f870ddccc5a94d4e34269e38eadadd4a39edb/tools/tests/run_campaign_keybinding_test.py) · [Столкновения](https://github.com/QuistBit/CODPORT-SP/blob/bc3f870ddccc5a94d4e34269e38eadadd4a39edb/tools/tests/run_campaign_muzzle_test.py) · [Мимика](https://github.com/QuistBit/CODPORT-SP/blob/bc3f870ddccc5a94d4e34269e38eadadd4a39edb/tools/tests/run_campaign_facial_test.py) · [Маршруты бойцов](https://github.com/QuistBit/CODPORT-SP/blob/bc3f870ddccc5a94d4e34269e38eadadd4a39edb/tools/tests/run_campaign_detour_owner_test.py) · [Смена цели](https://github.com/QuistBit/CODPORT-SP/blob/bc3f870ddccc5a94d4e34269e38eadadd4a39edb/tools/tests/run_campaign_stop_test.py) · [Попадания](https://github.com/QuistBit/CODPORT-SP/blob/bc3f870ddccc5a94d4e34269e38eadadd4a39edb/tools/tests/run_campaign_actor_ray_test.py) · [Арифметика GSC](https://github.com/QuistBit/CODPORT-SP/blob/bc3f870ddccc5a94d4e34269e38eadadd4a39edb/tools/tests/run_campaign_scalar_promotion_test.py) · [Препятствия](https://github.com/QuistBit/CODPORT-SP/blob/bc3f870ddccc5a94d4e34269e38eadadd4a39edb/tools/tests/run_campaign_traverse_edge_test.py)

SHA-256 `0292fa7be2f7a3122cd6014d11ea4159849f93c9ffb7981fe05cb616c376d91c`