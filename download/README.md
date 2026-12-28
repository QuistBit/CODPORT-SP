# CODPORT-SP E0739 · Actor Benchmark · Windows x86

[Скачать ZIP](https://raw.githubusercontent.com/QuistBit/CODPORT-SP/refs/heads/downloads/e0739-actor-benchmark-x86-lite/download/CODPORT-SP-E0739-ActorBenchmark-x86-Lite.zip) · [Инструкция](https://github.com/QuistBit/CODPORT-SP/blob/28918b6344eeae3167e575ba5b1e6787a3bbfe4a/tools/actor_benchmark/LITE.md) · [Протокол измерений](https://github.com/QuistBit/CODPORT-SP/tree/28918b6344eeae3167e575ba5b1e6787a3bbfe4a/docs/optimization/actor-performance)

Нужна установленная Call of Duty (2003) для PC со своими PK3. Распакуйте архив целиком в отдельную папку. Запустите `ActorBenchmark.cmd` или перетащите на него папку игры, содержащую `Main`. В дневнике выберите «Начать». По умолчанию в группе пять движущихся NPC. `RenderTest.cmd` открывает графический полигон, `Pathfinder.cmd` открывает миссию.

Если запускаете EXE напрямую в каталоге игры на DroidDeck, обновите EXE, три DLL и файлы из `main` вместе. Для стенда добавьте `+set ab_case move +set ab_count 5 +set ab_seed 2003 +spmap actor_benchmark`. Без параметров откроется меню. В консоли можно выбрать `set ab_case cover`, затем `set ab_count 2` и `spmap actor_benchmark`.

Для интерактивного замера на телефоне запустите `+exec actor_follow16.cfg` или `+exec actor_standing5.cfg`. В дневнике нажмите «Начать». Для замера Pathfinder на телефоне используйте `+exec actor_profile.cfg +spmap pathfinder`. На ПК есть `PathfinderProfile.cmd`. Для измерения других карт добавьте `+set logfile 1 +set sv_gscTickProfile 1 +set com_speeds 4`. Журнал при запуске через ActorBenchmark.cmd находится в `profile-actors/main/console.log`. При замене профиля сохраните старый журнал.

В комплект входят бинарные модули порта, созданные для испытаний карты и сценарий стенда, реестр имён ресурсов и пустой реестр оценок. Игровые архивы и оригинальные сценарии кампании в ZIP не входят. Сборка экспериментальная. На большом числе NPC остаются тяжёлые кадры. Прохождение кампании и 60 FPS на Steam Deck и FEX пока не подтверждены.

[Исходники этой сборки](https://github.com/QuistBit/CODPORT-SP/tree/28918b6344eeae3167e575ba5b1e6787a3bbfe4a)

SHA-256 `0d16848e9831b0bc96b52876a53d5a63bd78b123da48fff2edc7738eb2a09c81`
