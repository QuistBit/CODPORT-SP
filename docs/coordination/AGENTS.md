# Параллельное восстановление CODPORT-SP

**28 декабря 2026 года.** [Порядок архитектурной перестройки](../optimization/ARCHITECTURE_POLICY.md) и [ревизия ограничений](../optimization/ARCHITECTURE_REVIEW.md) имеют приоритет над прежними требованиями к сохранению кода порта. Приоритет P0 — стоимость работы Actor при сохранении поведения оригинала. Назначения ниже относятся к указанным срезам. Ведущий согласует совместную замену интерфейсов и потребителей.

<!-- deferred-research:begin -->

## [Реестр исследований](../deferred-research/README.md)

Исполнитель сохраняет новое событие и проверенные материалы в своей контрольной точке согласно [регламенту](../deferred-research/MAINTENANCE.md). Ведущий учитывает их при ближайшей штатной сверке.

Прерваны — [X59](../deferred-research/cases/X59/HANDOFF.md) · [M69](../deferred-research/cases/M69/HANDOFF.md) · [M50](../deferred-research/cases/M50/HANDOFF.md).

<!-- deferred-research:end -->

**[E0672–E0674](../optimization/native-game-runtime/evidence/iteration-0672/README.md)** Ведущий работал самостоятельно. X59, M69 и M50 остаются приостановлены.

## [E0671](../optimization/native-game-runtime/evidence/iteration-0669/README.md) · 20 декабря, 09:03 МСК

После смены приоритетов ведущий выполняет интеграцию и испытания самостоятельно. Новых исполнителей 0. Существующие рабочие каталоги и контрольные точки сохранены. Специалист привлекается только для отдельного вопроса с проверяемым критерием завершения.

[Очередь по 325 результатам](../optimization/native-game-runtime/evidence/iteration-0669/WORKER_RESULTS.md) · [42 решения по архитектуре](../optimization/native-game-runtime/evidence/iteration-0669/ARCHITECTURE_REVIEW.md)

## [E0670](../optimization/native-game-runtime/evidence/iteration-0668/README.md) · 18 декабря, 12:30 МСК

Ведущий на optimization/native-game-runtime, родитель `de7e0f8b1960eb413ae8cfbe9f4e4ffd847c3f49`, принял одну производственную дельту X86. Отдельно проверены тексты X99, X100, X102, X103. На 12:30 МСК три локальные ветки и их контрольные точки подтверждены. Их полное содержимое в основную ветку не переносилось.

| Исполнитель и ветка | Локальный коммит | Область и статус |
|---|---|---|
| Анимация, optimization/sp-xanim-events | X104 `9386b59d226cef27d4e38b2a65fee4f80d9d7bb4` | Срок жизни подписки при смене модели. Статический результат, после Drain остаются зависимости X38 и X40. |
| Движение, optimization/sp-actor-goals | M112 `e2dde8d020c0d7bea5eed9a73e4da59b1f5e7cd8` | Выборка CGAME и UI для общей очереди M110 и M111. Ожидается проверка ведущим. |
| Звук и измерение, optimization/sp-audio-loop | A100 `e5f931e35f30504f34b429875556b9a9f31e242e` | Проверка бюджетов VM дополняет A95. Нужен свежий профиль A96. |

## [E0669](../optimization/native-game-runtime/evidence/iteration-0667/README.md) · 18 декабря, 11:56 МСК

Ведущий на optimization/native-game-runtime, база `9ac023f63f760d4de3f3733bccf8baa3caafea53`, проверил E0669, парность ввода, источники времени и чистоту перехода. Срез локальных результатов специалистов на 11:44 МСК, по 13 коммитам без слияния веток.

| Ветка | Контрольные точки | Решение |
|---|---|---|
| optimization/sp-xanim-events | X96 `5bf7ced208943229e56751a7fd7e8530b9a6b1ec`, X97 `b2bdd9330f9bf20c7346dbf4fb58076736e31174`, X98 `0aa00a12eedd13d5402aa1e60745ced01cfe05c7`, X99 `36fdf6c7299f81452998844c59f9cba1c7b0323e` | Ведущий проверил X96–98. X99 ожидает парного воспроизведения. |
| optimization/sp-actor-goals | M103 `4c3c70249f97a271e2a82e07ac36977ef1edc24f`, M104 `b95c3cc9a1d26f7d3fcf0bcbc5fa1fdb6b35f718`, M105 `341797210d4cf0fa94400e776bf4ce1bb5f7a4e4`, M106 `7d5b07889ac786f757022735cebb1e135ee6088c`, M107 `b85ca0bb7de43aa89f03c9d3def4fd1e23d9b872` | Приняты выводы M103–105. M106 и M107 остаются в очереди ABI. |
| optimization/sp-audio-loop | A92 `0ba90192fa6cd8e60e5a3e68502858c32acf618a`, A93 `48bd04f46fcfb78b4990a40d96057619fa42c870`, A94 `d133060e23a897c9dac1bf14952a5a98fc9b03c7`, A95 `8ae41f0597836f0e38b96d5b4ed28a5843ce37ea` | Приняты ограничения A93 и A94. A92 и A95 требуют сверки с источниками VM. |

Три рабочих каталога изолированы. Хеши обозначают локальные коммиты. Выбранные снимки проверок для чтения в GitHub включены в материалы E0669.

Позже получены X100 `cd33104235a314812c50be3a8d38ce91f284c274`, M108 `e1974df3ea7f7b5d32b344b36344cf408909a8b0`, A96 `a99a404a71b96b5f6d07de16f36a83ba5b25175c`. В рецензии заключения `e78edc6ccea414e986c9bced12bdbcd97fad24bf` участвовали три специалиста. Завершены A97 `2df24af9c250ea291bbf24ea1d9b868aa7eeb577`, M109 `337d7aa21d016aa882fc0739f31f7550f7657797`, X101 `636a58026ef1d7743db250d1650a21c65f5094bb`. Ведущий проверил 23 дополнительных фрагмента по 22 файлам порта.

## [E0668](../optimization/native-game-runtime/evidence/iteration-0666/README.md) · 18 декабря, 10:43 МСК

Срез инвентаризации охватывает исходные ветки и 680 записей о заданиях Codex. Подтверждены три незавершённых исследования специалистов. В независимых задачах завершены X94 и X95, M101 и M102, A90 и A91. Все шесть локальных коммитов закреплены в COMPONENT.json. Их наличие не означает изменения общей рабочей сборки.

## [E0667](../optimization/native-game-runtime/evidence/iteration-0665/README.md) · 18 декабря, 09:40 МСК

Ведущий на optimization/native-game-runtime от fec10e0ab8d5 проверил M95, M96, A86 и закрытый прогон. База специалистов 6b594d1614ed. Ветка optimization/sp-actor-goals закончила M100 на 61eb0f84a47f, optimization/sp-audio-loop закончила A89 на 9a4d6dcda02c, optimization/sp-xanim-events закончила X93 на dc7d4c741234. На 09:38 МСК их задачи завершены. У каждого собственный CHECKPOINT.json, ведущий поддерживает общий реестр. Незавершённые X59 и M69 не возобновлялись. В sp-goals сохраняется прежний незарегистрированный каталог M50.

## [E0666](../optimization/native-game-runtime/evidence/iteration-0664/README.md) · 18 декабря, 08:54 МСК

Ведущий на optimization/native-game-runtime от 68afe4878cfd проверил и перенёс M89 и M90. Общая база специалистов 6b594d1614ed. На 08:54 МСК sp-goals на optimization/sp-actor-goals завершил M96 (6e557b5a5a2e), sp-audio на optimization/sp-audio-loop завершил A86 (c0651d3ae40f). В sp-xanim на optimization/sp-xanim-events готов X87 (513ee04ead86), на момент сверки шла проверка X88. У каждого собственный CHECKPOINT.json, ведущий обновляет общий реестр. Статус X59 и M69 сохраняется.

## [E0665](../optimization/native-game-runtime/evidence/iteration-0663/README.md) · 18 декабря, 07:53 МСК

Ведущий на optimization/native-game-runtime от 6927cfd61690 провёл один диагностический сеанс Training. После проверки 25cf75603cbc (A78), 487962f32146 (X80), 8ece3b349cb4 (M88) приняты три разбора. Контрольные точки сохраняются раздельно, реестр обновляется с операциями ведущего. Исходная база работников 6b594d1614ed.

## [E0664](../optimization/native-game-runtime/evidence/iteration-0662/README.md) · 18 декабря, 07:14 МСК

Ведущий выполнил один прямой Pathfinder и сверил процесс с неизменными архивами. Три независимых разбора A75, M85 и X77 включены после сверки локальных коммитов и первичных данных. Сохранены индивидуальные контрольные точки. Игровая очередь остаётся у ведущего.

## [E0663](../optimization/native-game-runtime/evidence/iteration-0661/README.md) · 18 декабря, 06:35 МСК

Ведущий в optimization/native-game-runtime на 5219a9106bc75feee7bd23c6887a3732bbeb7c91 свёл пять файлов GAME. База специалистов 6b594d1614ed4a4c97b2bbe60f57c3d0d8bcd8ed. Ветка optimization/sp-actor-goals на de37aa952c6bd3031b7dab07eeedf23ae59f563a завершила M82, выдано M83 по продолжению курса. Ветка optimization/sp-xanim-events на 13fe15809887377b9fefc0c0d8b2e962ee9b4f0a проверяет применение X69 и X74 в X75. Ветка optimization/sp-audio-loop на a9e19b08c88abc36461d881a4ef8229560cb782e готовит проверку журналов A72. Работают прежние рабочие каталоги, один писатель на каталог, один игровой процесс у ведущего. Каждый ведёт свой CHECKPOINT.json, ведущий обновляет общий реестр.

## [E0662](../optimization/native-game-runtime/evidence/iteration-0660/README.md) · 18 декабря, 05:51 МСК

Общая база специалистов 6b594d1614ed4a4c97b2bbe60f57c3d0d8bcd8ed. Ведущий в optimization/native-game-runtime, родитель 21261380a0a5f9ffd073d6816bad47887ae8cafd, единственный общий mutex. Работают прежние рабочие каталоги. На момент сверки sp-actor-goals завершил M76 на 48bdaa7a2674e42d4493f30a1a85c840f2c716a0, sp-xanim-events завершил X69 на 250b360c2cf2a39da1417ef0c361798980ea173c, sp-audio-loop завершил A66 на 3c66509c2b3f33e434a312c59498cf4854716b75. Задания M77, X70 и A67 выданы. Каждый участник ведёт собственный CHECKPOINT.json, ведущий обновляет реестр и исключает повтор успешных проверок после восстановления.

## [E0661](../optimization/native-game-runtime/evidence/iteration-0659/README.md) · 18 декабря, 04:54 МСК

Ведущий использовал прежнюю ветку и единый mutex. Обе игры и все сборки GAME прошли последовательно. Рабочие каталоги специалистов сохраняются. Ведущий ведёт реестр, каждый участник сохраняет индивидуальный CHECKPOINT до и после операций и фиксирует фактический код завершения.

## [E0660](../optimization/native-game-runtime/evidence/iteration-0658/README.md) · 18 декабря, 03:47 МСК

Ведущий на c84f39ca943a668ba16130e8de1b0002080ad905 проверил две конфигурации Training. Единственная игровая очередь отработала последовательно с паузой компиляций. В трёх уже выделенных каталогах продолжаются работа с допуском GAME, событиями VM и измерением затрат. Восстановление после прерывания опирается на отдельные контрольные точки и общий реестр.

## [E0659](../optimization/native-game-runtime/evidence/iteration-0657/README.md) · 18 декабря, 03:00 МСК

Ведущий на c6af21f43a86d31d00851dcc78d672e306462c5f проверил реальный первый визит в Pathfinder. Приняты диагностические материалы M44/47/48/49/54 и X41/42/43/45/46/47/48. Коды, входы, контрольные суммы и компилируемые единицы закреплены в материалах E0659. У каждого из четырёх исполнителей остаётся собственная контрольная точка.

## [E0658](../optimization/native-game-runtime/evidence/iteration-0656/README.md) · 18 декабря, 02:20 МСК

Ведущий сверил A38–41, M51 и X44 по одному запуску Training. Собраны три единицы GAME. Результаты всех трёх направлений соединены по хешу одного интервала и идентичности входов. У каждого отдельная точка восстановления. После остановки задачи M50 сохранился её подготовленный пример. Он не принят как завершённая проверка.

## [E0657](../optimization/native-game-runtime/evidence/iteration-0655/README.md) · 18 декабря, 01:35 МСК

Ведущий на d7a433efb4904ca258fe7dae78998220418464a7 провёл Training. Срез локальных веток от 6b594d1614ed4a4c97b2bbe60f57c3d0d8bcd8ed. M49 8b2c9af0e3c606212174de1da89405c03a5ee500 проверяет терминальный вызов Think. X40 7ec1fa3bcd53331818d04d66c4d4e7de1be7c801 проверяет первую очередь. A38 f0466145d9a231f179a6369d26b5a08dbac513f0 подготовил сравнение 190 слов. На срезе все три дерева чисты. A38 ещё не принят в игровой опыт.

## [E0656](../optimization/native-game-runtime/evidence/iteration-0654/README.md) · 18 декабря, 00:54 МСК

Ведущий на 537fc954ea4d0aa60ed95e1a3a97f0b9eb76fa4c принял чтение отметок M37, двух пулов M38 и текущего времени X32d. Ветки от 6b594d1614ed4a4c97b2bbe60f57c3d0d8bcd8ed на момент среза
- optimization/sp-actor-goals — 4ad6f5131af869d28a142b663d8e3d3bcf8d2aa5, M42 завершён, M43 сверяет движение в 1150.
- optimization/sp-xanim-events — 93f25190d33477986586741599d71a733b1aadeb, X34 завершён, X35 проверяет физическое время первой смены MAIN.
- optimization/sp-audio-loop — 8f3cd7a157fbed8a422bef12f5272805cd191f5a, A32 завершён, A33 проверяет выгрузку диагностик Training.
Каталоги, сборочные области и контрольные точки раздельны. Во время игры компиляции были отложены.

## [E0655](../optimization/native-game-runtime/evidence/iteration-0653/README.md) · 18 декабря, 00:26 МСК

У ведущего подтверждены один процесс и одна очередь. M37 завершён после независимого разбора порядка вызова. X32c подтвердил частные операции дерева, A29 связал причины команд в стенде. Три исполнителя продолжают в прежних каталогах с собственными контрольными точками.

## [E0654](../optimization/native-game-runtime/evidence/iteration-0652/README.md) · 17 декабря, 23:50 МСК

Ведущий в optimization/native-game-runtime на f272749d538f9a47ec34441ce356052f8d0cf179 проверил первую позу под удержанием текущей строки. База специалистов 6b594d1614ed4a4c97b2bbe60f57c3d0d8bcd8ed. В optimization/sp-actor-goals готов M32 6db49e42ce5eeef5bf02aeebb3dbf2092a7c11df, в optimization/sp-audio-loop готов A26 1a1c89b8742801636eb598b5ee564c9aa4a3583e, в optimization/sp-xanim-events готов X30 3f640508ccfdc1483ffb1bf3dd60a879982bc648. На момент среза продолжаются M33, A27 и X31. Рабочие деревья и контрольные точки раздельные.

## [E0653](../optimization/native-game-runtime/evidence/iteration-0651/README.md) · 17 декабря, 23:11 МСК

Ведущий в optimization/native-game-runtime на 8ebc011c324d2f73d86721bbc8b26447bca6fcd4 провёл общую проверку E0653. База специалистов 6b594d1614ed4a4c97b2bbe60f57c3d0d8bcd8ed. В optimization/sp-actor-goals готов M27 96d6948e1ea7c7bab78fdc90c22ed6a70874b09f, в optimization/sp-audio-loop готов A21 42afa9e0d9c77224608eafc7966fd9eae9dda321, в optimization/sp-xanim-events готов X27 f6e7e9a08a4abd19cef1f5b8a6ddf64c147a921c. Продолжаются M28, A22 и X28. Общая очередь игры свободна.

## [E0652](../optimization/native-game-runtime/evidence/iteration-0650/README.md) · 17 декабря, 22:38 МСК

Ведущий в optimization/native-game-runtime от 0b1180586575bcbaf12f5e3d6b3fac736a09e4ec подготовил компонент E0652 и сверку зависимостей. База специалистов 6b594d1614ed4a4c97b2bbe60f57c3d0d8bcd8ed. В optimization/sp-actor-goals завершён M25 76af55c3bb3c403310b1144d5f0897b29f654ed8. В optimization/sp-audio-loop завершён A20 cbe4e62f9f7fee53b2ee9a6f3569634a2ae472a4. В optimization/sp-xanim-events завершён X23 830c303191fbb89dbacad023b8dbd3038954286c, идёт X24. У каждого отдельные журналы и точки восстановления. Игровая очередь свободна.

## [E0651](../optimization/native-game-runtime/evidence/iteration-0649/README.md) · 17 декабря, 22:25 МСК

Ведущий в optimization/native-game-runtime от c802c3b8eab02522f4d47d64299b34b328cf5d0a подготовил компонент E0651. База специалистов 6b594d1614ed4a4c97b2bbe60f57c3d0d8bcd8ed. В optimization/sp-actor-goals завершён M22 d810731bdce60cd7bba517237d19bd4a86ab5145, идёт M23. В optimization/sp-audio-loop завершён A18 519c6d4acb4b1ab6133c0107768bba9d8a2502d0, идёт A19. В optimization/sp-xanim-events завершён X22 c6e8b098f971632e978d00095ad844b2dbffd37a, идёт X23. Сохранены отдельные рабочие каталоги и контрольные точки. Игровая очередь свободна.

## [E0650](../optimization/native-game-runtime/evidence/iteration-0648/README.md) · 17 декабря, 22:12 МСК

Ведущий в optimization/native-game-runtime от d09303dbdaec8c59075634a8756e4a6de442d11f завершил проверку E0650. База специалистов 6b594d1614ed4a4c97b2bbe60f57c3d0d8bcd8ed. В optimization/sp-actor-goals завершён M21 94a255d46af34dec2f927b80b380ba7a89687697, идёт M22. В optimization/sp-audio-loop завершён A17 f21dcf18edf6709e9f6ab744485a79301e7df3a1, идёт A18. В optimization/sp-xanim-events завершён X20 9ce6c53d1b504e368e4d480cb77c7481cfe80657, идёт X21. Проверены три рабочие области и отдельные контрольные точки. Игровых запусков нет.

## [E0649](../optimization/native-game-runtime/evidence/iteration-0647/README.md) · 17 декабря, 21:49 МСК

Ведущий выполнил E0649 от f54bbabebf87b68acfb42e7433635d2ebe9e181e в optimization/native-game-runtime. База остальных 6b594d1614ed4a4c97b2bbe60f57c3d0d8bcd8ed. На момент сверки 21:49 МСК в optimization/sp-actor-goals завершён M18 4a62e9924c3cfe2f8d3ac090c49846afb36cbdd8, начат M19 по восприятию. В optimization/sp-audio-loop завершён A14 faf935eac15c017b124344456c0abeec59a6a620, начат A15 по микшеру. В optimization/sp-xanim завершён X17 ba6461813abe0a6e0a2c532eb8e9aab817498414, рабочая область X18 занята проверкой настоящего stop. У каждого отдельная точка восстановления. Единственный игровой процесс ведущего завершён.

## [E0648](../optimization/native-game-runtime/evidence/iteration-0646/README.md) · 17 декабря, 21:14 МСК

Ведущий от dba24a04835755975fa9155851f4a72445d0355c в optimization/native-game-runtime проверил M14 и реализовал E0648. База специалистов 6b594d1614ed4a4c97b2bbe60f57c3d0d8bcd8ed. Сохранены три отдельных каталога и три ветки. Завершившие поручения готовы к следующей работе.

| Ветка | Каталог | Последний локальный результат | Приём |
|---|---|---|---|
| optimization/sp-actor-goals | sp-goals | M16 22f0a951c5ea29253d283bb100ad22ec98d55673 | M14 проверен. M15 и M16 ожидают сверки на карте и в коде |
| optimization/sp-xanim-events | sp-xanim | X16 39aa139dc2dc8b40f603dad5b1f929ee29aa8221 | Десять компонентных случаев требуют отдельной проверки ведущим |
| optimization/sp-audio-loop | sp-audio | A12 dbdfe9932b68bfb1f31f05dc4245b7b2e619f889 | Нужны проверка ведущим A10 и замкнутый интервал на карте |

## [E0647](../optimization/native-game-runtime/evidence/iteration-0645/README.md) · 17 декабря, 20:44 МСК

Ведущий выполнил E0647 от 89acb51afe3ef8d0a8ce750ac23c268e822e5bdf в optimization/native-game-runtime. Три независимых рабочих каталога от 6b594d1614ed4a4c97b2bbe60f57c3d0d8bcd8ed. После M13 и X12 сверены все четыре контрольные точки и чистые ветки. Новые задачи выданы после игрового прогона.

| Ветка | Каталог | Последний локальный результат | В работе |
|---|---|---|---|
| optimization/sp-actor-goals | sp-goals | M13 6074a279307113374723f45c246a7c328c54cdf7 | M14, чтение размещённого узла |
| optimization/sp-xanim-events | sp-xanim | X12 3b968e56788746dee7299041d57e0a13aa0682de | X13, привязка замены ожидающего MAIN |
| optimization/sp-audio-loop | sp-audio | A09 9e4295ad1028bc4aed29fdbbf75636ee7d5f7a65 | A10, отдельная компонентная сборка |

## [E0646](../optimization/native-game-runtime/evidence/iteration-0644/README.md) · 17 декабря, 20:18 МСК

Ведущий от 9706235f проверил исправление цели у Sentient в отдельном кандидате. Все три исполнителя завершили поручения, их реестр и исходные вершины сверены. База 6b594d1614ed4a4c97b2bbe60f57c3d0d8bcd8ed. Рабочие каталоги сохранены.

| Ветка | Каталог | Последний результат | Проверка у ведущего |
|---|---|---|---|
| optimization/sp-actor-goals | sp-goals | M10 47395e6a0e32f96133a16ff2757ced01b1058b51, M11 ca4fd233a0f0eb052895f9e869042b61c038bab1 | M10 воспроизведён. M11 ожидает сверки истории таймера |
| optimization/sp-xanim-events | sp-xanim | X10 d89d52880093ff72f3f33785503dd3c063e83e57, X11 0941227c9eaef459f57525e62e94ae8182bb42c8 | Проверены зависимости и места подключения. Живых наблюдений пока нет |
| optimization/sp-audio-loop | sp-audio | A08 406096d4bf4618927c5eeddacc605f543848c4ab | Ожидает проверки сборки и звукового измерения |

## [E0645](../optimization/native-game-runtime/evidence/iteration-0643/README.md) · 17 декабря, 19:55 МСК

Ведущий от e963a62e проверил E0645. Общая база исполнителей 6b594d1614ed4a4c97b2bbe60f57c3d0d8bcd8ed. Все три исполнителя завершили работу локально. Каталоги чисты. Проверены контрольные точки и актуальность вершин.

| Ветка | Каталог | Последний результат | Следующая зависимость |
|---|---|---|---|
| optimization/sp-actor-goals | sp-goals | M09 49815c337cbd381a8f1f4dd48e593fe902f8603f | Граф вне занятой Session, кэш и видимость |
| optimization/sp-xanim-events | sp-xanim | X09 c7311f92931be39b909893833aea85274bcf1b39 | Допуск реального адреса MAIN |
| optimization/sp-audio-loop | sp-audio | A08 406096d4bf4618927c5eeddacc605f543848c4ab | Сборка и отдельный слот звукового наблюдения |

## [E0644](../optimization/native-game-runtime/evidence/iteration-0642/README.md) · 17 декабря, 19:29 МСК

Ведущий от e2fcb267 завершил наблюдение E0644. На тех же ветках и в прежних каталогах от базы 6b594d16 начаты три независимые задачи. В sp-goals от 1bed2344 идёт M08 по приёму узловой цели, в sp-xanim от 11a00fc7 идёт X08 по судьбе MAIN, в sp-audio от b1c2f849 идёт A08 по совместимости наблюдателей. У каждого собственный CHECKPOINT.json, реестр у ведущего.

К 19:31 МСК M08 завершён локальным коммитом 893526dabcd1368bc27ea4eeb0b001637a82fffa, X08 завершён в c55dd9ff86319fb492041fcbe1150b0c2ee9ca45. Оба рабочих каталога чисты, A08 продолжает работу. Новые результаты ожидают отдельной приёмки.

## [E0643](../optimization/native-game-runtime/evidence/iteration-0641/README.md) · 17 декабря, 19:08 МСК

Ведущий на optimization/native-game-runtime от 524f84bc закончил сверку отдельного GAME E0643. У специалистов по семь локальных коммитов от общей базы 6b594d1614ed4a4c97b2bbe60f57c3d0d8bcd8ed. Все три задания завершены, общий игровой слот свободен. Перечислены локальные вершины. Решение об интеграции остаётся за ведущим.

| Ветка | Каталог | Вершина | Результат |
|---|---|---|---|
| optimization/sp-audio-loop | sp-audio | A07 b1c2f8498477ba46c6b56d9ba8a850301a8a1a51 | Наблюдение удаления и замены голоса. Нужна парная интеграция |
| optimization/sp-actor-goals | sp-goals | M07 1bed23440e8760b2aca96b150837749b31618d08 | M06 57e779d6 установил порядок назначений. M07 подготовил снимки положения и цели |
| optimization/sp-xanim-events | sp-xanim | X07 11a00fc7d801561f027b72873347ed7ce258e7c7 | X06 528c7b94 предсказал смежное освобождение. X07 разделил источники доказательств для возврата в 4 |

## [E0642](../optimization/native-game-runtime/evidence/iteration-0640/README.md) · 17 декабря, 18:33 МСК

Ведущий на optimization/native-game-runtime от eea92629 завершил один запуск C01. На момент сверки реестра от 18:33:48 МСК X06 готов, M06 и A07 ещё выполняются. Общая база рабочих веток 6b594d1614ed4a4c97b2bbe60f57c3d0d8bcd8ed. Изменений общих интерфейсов нет.

| Ветка | Каталог | Последний коммит | Область и текущая задача |
|---|---|---|---|
| optimization/sp-audio-loop | sp-audio | A06 2b24c4839e7439f6c950980ccf82b748cecaa5d8 | A07 проверяет публикацию и снятие голоса, ожидается парная проверка |
| optimization/sp-actor-goals | sp-goals | M05 b30bca89139800140ffc9b0f41a57f175f33ee8f | M06 проверяет узлы и задачу движения 178 |
| optimization/sp-xanim-events | sp-xanim | X06 528c7b9417a88fc502682acaa7b0ed31207632ce | Снятие регистрации и владелец MAIN, ожидается проверка ведущего |

## [E0641](../optimization/native-game-runtime/evidence/iteration-0639/README.md) · 17 декабря, 18:12 МСК

Ведущий на optimization/native-game-runtime от 391a1d6f провёл один C01. Сверены локальные коммиты и контрольные точки трёх специалистов. Общая база рабочих веток 6b594d1614ed4a4c97b2bbe60f57c3d0d8bcd8ed. Все три задания завершены, рабочие каталоги чисты. Запуском игры, публикацией и ABI управляет ведущий.

| Ветка | Каталог | Готово | Проверенная вершина | Зависимость |
|---|---|---|---|---|
| optimization/sp-audio-loop | sp-audio | A01–A06 | 2b24c4839e7439f6c950980ccf82b748cecaa5d8 | Парный запуск GAME, CGAME и ENGINE с A01 и A06 |
| optimization/sp-actor-goals | sp-goals | M01–M05 | b30bca89139800140ffc9b0f41a57f175f33ee8f | Предикат select и дальнейшая проверка goal |
| optimization/sp-xanim-events | sp-xanim | X01–X05 | 3b4f062432a365e05ffb150a59d1db147a1feba7 | Состояние дерева при захвате и проверка prone |

## [E0640](../optimization/native-game-runtime/evidence/iteration-0638/README.md) · 17 декабря, 17:11 МСК

Ведущий продолжает C01 от b695020c в optimization/native-game-runtime. Три специалиста закончили поручения. Сверены чистые рабочие деревья и десять локальных коммитов от 6b594d16. Интеграции пока нет.

| Ветка | Каталог | Завершено | Вершина | Ожидается |
|---|---|---|---|---|
| optimization/sp-audio-loop | sp-audio | A01–A04 | de662fdffd882f4bc136a64e7eecd0d47c039adc | Источник 178 и парная сборка |
| optimization/sp-actor-goals | sp-goals | M01–M03 | ea9df5d8738cb06bfe52eb30cb5671d7909d3f9e | Think, момент goal и исполнение подписчика |
| optimization/sp-xanim-events | sp-xanim | X01–X03 | 6cec3d7b82a3298bdaff6fd6a4798387241a9381 | Оба end и передача позы |

### Предыдущая запись E0639

Рабочая платформа Windows x86. Ведущий ведёт ветку `optimization/native-game-runtime`, общий mutex, очередь сборок, игровые сеансы, [технический журнал](../optimization/native-game-runtime/STATE.md) и [готовность движка](../optimization/ENGINE_SYSTEMS_READINESS.md). Работу распределяет текущий Persistent-чат. У специалистов отдельные локальные ветки и связанные Git worktree. Их процессы работают в пределах сессии по конкретным поручениям. Нового расписания нет.

## Правила передачи

- Один писатель для каждого каталога. У каждого отдельно build/worker с подкаталогами temp, logs, obj, results и profile. Для игрового сеанса ведущий использует собственные каталоги runtime и profile под надзором supervisor. Локальные исходные игровые данные доступны только для чтения.
- Отчёт специалиста включает базовый SHA, коммит своей ветки, границы изменений, доводы, тесты, потребителей, ограничения и предложения по F, A, I, V и P. Рабочие материалы в docs/coordination/work/<направление>. Модификации кандидата проверяются по содержимому исходных файлов. Самостоятельная публикация в ветку интеграции запрещена.
- Проверку, отбор отдельных изменений и выпуск проводит ведущий. У специалиста нет права принимать собственный результат в общую сборку. Неизвестные отличия, включая поколение владельца или другую последовательность, требуют проверки. Автоматического слияния нет.
- При возобновлении проверить Git и фактическое состояние агентов, сохранить оставшиеся изменения. Прежний статус в этом файле относится только к зафиксированному моменту. Назначать продолжение существующему исполнителю после проверки владельца и зависимостей. Снятая задача и ожидание проверки не считаются активной разработкой.

## Срез E0639

Фактические состояния проверены 17 декабря 2026 года в 15:07 МСК. База всех четырёх участников `6b594d1614ed4a4c97b2bbe60f57c3d0d8bcd8ed`. В столбцах коммита и итерации указано состояние на момент среза. У специалиста до первой поставки нет собственного завершённого опыта. База приведена отдельно.

| Исполнитель | Ветка и каталог Git worktree | Задание | Завершено | Последний коммит | Состояние, зависимость и препятствие |
|---|---|---|---|---|---|
| /root | optimization/native-game-runtime · CODPORT-SP-native-game-runtime | C01, кампания и приёмка | 0636, проверен запуск 0637 | 6b594d16 | Работает. VM и GAME дошли до отказа R204 в исходном сценарии |
| /root/audio | optimization/sp-audio-loop · sp-audio/CODPORT-SP | A01, микшер | — | — | Работает. Воспроизведено пересечение проходов DMA, требуется проверка срока жизни голоса |
| /root/motion | optimization/sp-actor-goals · sp-goals/CODPORT-SP | M01, прямая цель | — | — | Работает. Проверка повторного входа, движения и callback. Входы GAME только для чтения |
| /root/animation | optimization/sp-xanim-events · sp-xanim/CODPORT-SP | X01, два end | — | — | Работает. Два уведомления наблюдались, их фазы и владельцы требуют проверки |

[Границы ответственности](SYSTEM_OWNERSHIP.md) · [Зависимости](DEPENDENCIES.md) · [Задачи](TASK_QUEUE.md) · [Проверка изменений](INTEGRATION_QUEUE.md) · [Препятствия](BLOCKERS.md) · [История](INTEGRATION_HISTORY.md) · [Загрузка и результат](PARALLEL_PERFORMANCE.md)
