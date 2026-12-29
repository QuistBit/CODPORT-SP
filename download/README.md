# CODPORT-SP E0740 Experimental · Actor Benchmark · Windows x86

[Скачать ZIP](https://raw.githubusercontent.com/QuistBit/CODPORT-SP/refs/heads/downloads/e0740-experimental-x86-lite/download/CODPORT-SP-E0740-Experimental-x86-Lite.zip) · [Инструкция](https://github.com/QuistBit/CODPORT-SP/blob/39ebc3ad962c7ae82d2580a64c158d66e33dfd56/tools/actor_benchmark/LITE.md) · [Протокол измерений](https://github.com/QuistBit/CODPORT-SP/tree/39ebc3ad962c7ae82d2580a64c158d66e33dfd56/docs/optimization/actor-performance)

Нужна установленная Call of Duty (2003) для PC со своими PK3. Распакуйте архив целиком в отдельную папку. Запустите `ActorBenchmark.cmd` или перетащите на него папку игры, содержащую `Main`. В дневнике выберите «Начать». По умолчанию в группе пять движущихся NPC. `RenderTest.cmd` открывает графический полигон, `Pathfinder.cmd` открывает миссию.

Если запускаете EXE напрямую в каталоге игры на DroidDeck, обновите EXE, три DLL и файлы из `main` вместе. Для стенда добавьте `+set ab_case move +set ab_count 5 +set ab_seed 2003 +spmap actor_benchmark`. Без параметров откроется меню. В консоли можно выбрать `set ab_case cover`, затем `set ab_count 2` и `spmap actor_benchmark`.

Для замера на телефоне выберите `+exec actor_empty0.cfg`, `+exec actor_standing5.cfg`, `+exec actor_standing16.cfg`, `+exec actor_follow5.cfg` или `+exec actor_follow16.cfg`. Параметры графики сохраняются. Чтобы проверить, какой драйвер выбрала система, найдите `GL_RENDERER` в журнале. В дневнике нажмите «Начать». Для замера Pathfinder на телефоне используйте `+exec actor_profile.cfg +spmap pathfinder`. На ПК есть `PathfinderProfile.cmd`. Для измерения других карт добавьте `+set logfile 1 +set sv_gscTickProfile 2 +set com_speeds 4`. Журнал при запуске через ActorBenchmark.cmd находится в `profile-actors/main/console.log`. При замене профиля сохраните старый журнал.

В комплект входят бинарные модули порта, созданные для испытаний карты и сценарий стенда, реестр имён ресурсов и пустой реестр оценок. Игровые архивы и оригинальные сценарии кампании в ZIP не входят. Сборка экспериментальная. На Red Square и Truck Ride остаются известные остановки GSC. В комплекте нет программного драйвера OpenGL. На большом числе NPC остаются тяжёлые кадры. Прохождение кампании и 60 FPS на Steam Deck и FEX пока не подтверждены.

[Исходники этой сборки](https://github.com/QuistBit/CODPORT-SP/tree/39ebc3ad962c7ae82d2580a64c158d66e33dfd56)

SHA-256 `31412d7078cf8b49d406455c2d3c879efc2be71a908003855bd2f09339a87da6`
