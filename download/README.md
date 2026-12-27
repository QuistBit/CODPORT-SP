# CODPORT-SP E0734 · Кампания · Windows x86

[Скачать ZIP](https://raw.githubusercontent.com/QuistBit/CODPORT-SP/refs/heads/downloads/e0734-campaign-x86-lite/download/CODPORT-SP-E0734-Campaign-x86-Lite.zip)

## Обновление E0724–E0733

При прямом запуске замените комплект из четырёх файлов в тех же местах, что и раньше. В комплект входят `WolfSP.exe`, `qagamex86.dll`, `cgamex86.dll` и `uix86.dll`. Сохраните свой профиль и назначения клавиш. Переименовывать игровые архивы или изменять файлы GSC не требуется. Дополнительные параметры запуска не требуются. Сразу после запуска в `main/console.log` должна появиться строка `[CODPORT] WolfSP engine E0734`. Размер этого `WolfSP.exe` составляет 2 130 944 байта, SHA-256 `a0d6088f3521054abf662fab535fd021735c438cfcc29bc3a33103fac6443be7`.

Для отдельной установки распакуйте архив в доступную для записи папку. Нужна установленная Call of Duty (2003) для ПК и драйвер OpenGL. Игровые ресурсы, сценарии, сохранения и внешние графические библиотеки в архив не входят. Скрипты запуска `Pathfinder.cmd`, `Burnville.cmd`, `Dawnville.cmd` и `TankDriveCountry.cmd` используют `spmap` и отдельный профиль без читов. Если игра не найдена автоматически, перетащите на нужный CMD папку установки с подкаталогом `Main`. При таком запуске журнал находится в `profile/main/console.log`.

## Запуск Pathfinder

С E0733 запросы клавиш корректно передают и отрицательные идентификаторы сервера. В Pathfinder сценарий маяка запрашивает назначение кнопки действия до передачи управления. Язык интерфейса и посторонние привязки вне таблицы команд игры больше не мешают этому запросу. Пока первый снимок игры ещё не поступил, запрос может получить ответ от уже загруженного локального клиента в пределах подтверждённого запуска. Действие без назначения возвращает штатный результат `KEY_UNBOUND`. Если запуск прерван, окно ошибки показывает причину и строку GSC, когда она известна.

## Что изменилось в E0734


- В журнале видна версия запущенного EXE. При отказе `getkeybinding` во время старта различаются несовпадение ABI, смена сервера или состояния загрузки и отказ клиента. Эти проверки остаются обязательными.
- Последняя ошибка исполнения кампании, переданная через GAME, записывается в `main/campaign-error.log` в текущем профиле. Обычный запуск не стирает этот файл. Для CMD путь будет `profile/main/campaign-error.log`. Запись от предыдущей попытки может остаться после успешного старта.
- Исправлено возобновление движения бойца после прерывания боевого маршрута сценарной анимацией и приказом следовать за целью.

Для перехода к карте из меню откройте консоль и введите `spmap pathfinder`. В качестве параметров EXE для прямого входа можно указать `+spmap pathfinder`. Параметр CMD `ui_e0337ClickPregame` нажимает кнопку на экране перед игрой после запуска GSC.


## Проверка на Windows

Запуск `WolfSP.exe` без аргументов с чистым профилем прошёл через старт GSC на 950 мс. В локальном `autoexec.cfg` были только настройки тестового OpenGL и отложенные команды консоли, включая `spmap pathfinder`. Автонажатие и читы отключены. В отдельном воспроизведении событий те же четыре файла с `sv_serverid=-1966357119` прошли старт GSC на 1350 мс, приземление и более 57 секунд игрового времени. Оба процесса штатно завершились. Исходные архивы ресурсов остались без изменений. Это две разные проверки.


Проверка на RedMagic 11 Pro в DroidDeck с FEX пока не проводилась. Полное прохождение кампании и перенос сохранений с активными сценариями не подтверждены. Carride и Red Square по-прежнему останавливаются на целых литералах за пределами int32. Не используйте эту сборку для обновления старых сохранений.

[Исходный код](https://github.com/QuistBit/CODPORT-SP/tree/8fe1a3a8a718e36dddf52fcd328e287cc82f04e2) · [Клавиши](https://github.com/QuistBit/CODPORT-SP/blob/8fe1a3a8a718e36dddf52fcd328e287cc82f04e2/tools/tests/run_campaign_keybinding_test.py) · [Столкновения](https://github.com/QuistBit/CODPORT-SP/blob/8fe1a3a8a718e36dddf52fcd328e287cc82f04e2/tools/tests/run_campaign_muzzle_test.py) · [Мимика](https://github.com/QuistBit/CODPORT-SP/blob/8fe1a3a8a718e36dddf52fcd328e287cc82f04e2/tools/tests/run_campaign_facial_test.py) · [Маршруты бойцов](https://github.com/QuistBit/CODPORT-SP/blob/8fe1a3a8a718e36dddf52fcd328e287cc82f04e2/tools/tests/run_campaign_detour_owner_test.py) · [Смена цели](https://github.com/QuistBit/CODPORT-SP/blob/8fe1a3a8a718e36dddf52fcd328e287cc82f04e2/tools/tests/run_campaign_stop_test.py) · [Попадания](https://github.com/QuistBit/CODPORT-SP/blob/8fe1a3a8a718e36dddf52fcd328e287cc82f04e2/tools/tests/run_campaign_actor_ray_test.py) · [Арифметика GSC](https://github.com/QuistBit/CODPORT-SP/blob/8fe1a3a8a718e36dddf52fcd328e287cc82f04e2/tools/tests/run_campaign_scalar_promotion_test.py) · [Препятствия](https://github.com/QuistBit/CODPORT-SP/blob/8fe1a3a8a718e36dddf52fcd328e287cc82f04e2/tools/tests/run_campaign_traverse_edge_test.py)

SHA-256 `69610fa3c9cd047bb525681887e9e16f392bc648eade97ee0a0a8fccc49be42f`