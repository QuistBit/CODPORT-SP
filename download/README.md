# CODPORT-SP E0741 Experimental · Pathfinder и Actor Benchmark · Windows x86

[Скачать ZIP](https://raw.githubusercontent.com/QuistBit/CODPORT-SP/refs/heads/downloads/e0741-experimental-x86-lite/download/CODPORT-SP-E0741-Experimental-x86-Lite.zip) · [Инструкция](https://github.com/QuistBit/CODPORT-SP/blob/03d5830950023c2562c74ca94b41ffe973d24054/tools/actor_benchmark/LITE.md) · [Протокол измерений](https://github.com/QuistBit/CODPORT-SP/tree/03d5830950023c2562c74ca94b41ffe973d24054/docs/optimization/actor-performance)

Сборка проверяет просадку FPS при высадке в Pathfinder. В ней изменены проверка памяти Actor, повторные локальные чтения GSC и повторный обход данных навигации. Исправлен отказ при допустимом переходе из стойки в приседание. Частота симуляции, состав отряда и настройки графики сохранены. Измерений этой версии на телефоне пока нет.

Нужна установленная Call of Duty (2003) для PC со своими PK3. Распакуйте архив целиком в отдельную папку. Запустите `ActorBenchmark.cmd` или перетащите на него папку игры, содержащую `Main`. В дневнике выберите «Начать». По умолчанию в группе пять движущихся NPC. `RenderTest.cmd` открывает графический полигон, `Pathfinder.cmd` открывает миссию.

Если запускаете EXE напрямую в каталоге игры на DroidDeck, обновите EXE, три DLL и файлы из `main` вместе. Для стенда добавьте `+set ab_case move +set ab_count 5 +set ab_seed 2003 +spmap actor_benchmark`. Без параметров откроется меню. В этой версии обычный запуск с активным журналом позволяет проверить время кадра и число серверных шагов в тяжёлых кадрах. Для проверки высадки откройте Pathfinder из меню или укажите `+spmap pathfinder`. После боя выйдите штатно. Сохраните `main/console.log` с записями `[ACTOR_FRAME]` до следующего запуска. Для контрольного замера без этих датчиков укажите `+set com_actorTelemetry 0`. [Описание полей и анализ журнала](https://github.com/QuistBit/CODPORT-SP/blob/03d5830950023c2562c74ca94b41ffe973d24054/tools/actor_benchmark/FRAME_TIMINGS.md).

В консоли стенда можно выбрать `set ab_case cover`, затем `set ab_count 2` и `spmap actor_benchmark`.

Для замера на телефоне выберите `+exec actor_empty0.cfg`, `+exec actor_standing5.cfg`, `+exec actor_standing16.cfg`, `+exec actor_follow5.cfg` или `+exec actor_follow16.cfg`. Параметры графики сохраняются. Чтобы проверить, какой драйвер выбрала система, найдите `GL_RENDERER` в журнале. В дневнике нажмите «Начать». Для расширенного профиля Pathfinder на телефоне используйте `+exec actor_profile.cfg +spmap pathfinder`. На ПК есть `PathfinderProfile.cmd`. Для измерения других карт добавьте `+set logfile 1 +set sv_gscTickProfile 2 +set com_speeds 4`. Журнал при запуске через ActorBenchmark.cmd находится в `profile-actors/main/console.log`. При замене профиля сохраните старый журнал.

В комплект входят бинарные модули порта, созданные для испытаний карты и сценарий стенда, реестр имён ресурсов и пустой реестр оценок. Игровые архивы и оригинальные сценарии кампании в ZIP не входят. Сборка экспериментальная. В Truck Ride ещё возможна остановка GSC при прицеливании. В комплекте нет программного драйвера OpenGL. На большом числе NPC остаются тяжёлые кадры. Прохождение кампании и 60 FPS на Steam Deck и FEX пока не подтверждены.

[Исходники этой сборки](https://github.com/QuistBit/CODPORT-SP/tree/03d5830950023c2562c74ca94b41ffe973d24054)

SHA-256 `51f0eaf3b12f9064a40fa11dbc7e7c93f06bd3972e7df4d8e8ff186ec5450184`
