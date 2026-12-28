# CODPORT-SP E0737 · Actor Benchmark · Windows x86

[Скачать ZIP](https://raw.githubusercontent.com/QuistBit/CODPORT-SP/refs/heads/downloads/e0737-actor-benchmark-x86-lite/download/CODPORT-SP-E0737-ActorBenchmark-x86-Lite.zip) · [Инструкция](https://github.com/QuistBit/CODPORT-SP/blob/159ef9592a3fe45f1762d7d9cad50d8bfe5c3e0f/tools/actor_benchmark/LITE.md) · [Протокол измерений](https://github.com/QuistBit/CODPORT-SP/tree/159ef9592a3fe45f1762d7d9cad50d8bfe5c3e0f/docs/optimization/actor-performance)

Нужна установленная Call of Duty (2003) для PC со своими PK3. Распакуйте архив целиком в отдельную папку. Запустите `ActorBenchmark.cmd` или перетащите на него папку игры, содержащую `Main`. В дневнике выберите «Начать». По умолчанию в группе пять движущихся NPC. `RenderTest.cmd` открывает графический полигон, `Pathfinder.cmd` открывает миссию.

Если запускаете EXE напрямую в каталоге игры на DroidDeck, обновите EXE, три DLL и файлы из `main` вместе. Для стенда добавьте `+set ab_case move +set ab_count 5 +set ab_seed 2003 +spmap actor_benchmark`. Без параметров откроется меню. В консоли можно выбрать `set ab_case cover`, затем `set ab_count 2` и `spmap actor_benchmark`.

Для замеров добавьте `+set logfile 1 +set sv_gscTickProfile 1 +set com_speeds 4`. Журнал при запуске через ActorBenchmark.cmd находится в `profile-actors/main/console.log`. При замене профиля сохраните старый журнал.

В комплект входят бинарные модули порта, созданные для испытаний карты и сценарий стенда, реестр имён ресурсов и пустой реестр оценок. Игровые архивы и оригинальные сценарии кампании в ZIP не входят. Сборка экспериментальная. На большом числе NPC остаются тяжёлые кадры. Прохождение кампании и 60 FPS на Steam Deck и FEX пока не подтверждены.

[Исходники этой сборки](https://github.com/QuistBit/CODPORT-SP/tree/159ef9592a3fe45f1762d7d9cad50d8bfe5c3e0f)

SHA-256 `20211b5fd3e19544b329b8d35655920bf9f8187ff7658794759ce909ecf4a347`
