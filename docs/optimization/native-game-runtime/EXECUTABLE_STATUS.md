# Native executable status

**0732/E0734.** [Pathfinder · запуск EXE без аргументов и возврат из сценарной анимации](evidence/iteration-0732/README.md). В проверке E0734 на Windows GSC запустился без аргументов у EXE на 950 мс. Отдельно проверено приземление при сервере -1966357119. В GAME восстановлен возврат из сценарной анимации в бой.

**0731/E0733.** [Pathfinder · загрузка при отрицательном номере сервера и обход тела](evidence/iteration-0731/README.md). E0733. Исправлен отказ getKeyBinding при отрицательном идентификаторе сервера. Проверена загрузка и высадка на Windows с точным номером из журнала DroidDeck. Исправлен обход погибшего бойца.

**0730/E0732.** [Pathfinder · боевые приказы, контакты и выстрелы](evidence/iteration-0730/README.md). E0732. Pathfinder запускается и проходит высадку на Windows x86 без читов. С `god` включены оба маяка и получена третья задача. Исправлены выстрелы при пересечении, обновление взгляда, смена цели и ожидание в бою.

**0729/E0731.** [Pathfinder · прыжки через препятствия и приказ у дома](evidence/iteration-0729/README.md). Восстановлены выбор парных узлов, переход к сценарию движения и возврат, удержание маршрута при встречном движении и арифметика ранений. В Pathfinder завершены две задачи, закрыты четыре точки появления врагов.

**0728/E0730.** [Pathfinder · бой у дома и потоковые звуки](evidence/iteration-0728/README.md). После удаления точек появления запросы GSC работают с актуальным составом. До перехода к смерти учитываются команды активных потоков укрытия и движения. Освобождение актёра снимает его номер с обходного пути соседей, сохраняя младшее слово. Сокращена подготовка чтения направления и расстояния до врага. Для независимых потоковых эффектов восстановлены пустой канал и auto без замены реплики и таймера GSC.

**0727/E0729.** [Pathfinder · урон, отделение тел и удаление точек появления](evidence/iteration-0727/README.md). Исправлены порядок вычислений DoDamage и обработка попадания в собственный origin бойца. Проверенный запрос головы при смерти действует до отделения тела. Удаление зарегистрированной точки появления завершает привязанные к ней ожидания VM и сохраняет созданных бойцов. Общий обработчик взрывов получает spawnflags модели и размещённой аптечки. При face motion поворот использует уже обновлённую историю направлений.

**0726/E0728.** [Pathfinder · привязка кнопки действия, выстрелы и удаление бойцов](evidence/iteration-0726/README.md). Исправлены обработка привязок вне локали C, завершение анимации попадания при смерти и удаление после сигнала о достижении цели. При выстрелах бойцов учитываются подвижные поверхности и пересечения триггеров урона. Вызов CanSee из GSC обновляет просроченную запись видимости.

**0725/E0727.** [Pathfinder · завершение маршрута, поиск противника и возврат к заданию](evidence/iteration-0725/README.md). Исправлены удаление созданных сценарием бойцов после прибытия к цели, запись dropweapon из обработчика смерти, переходы поиска цели и укрытия. Союзник с невидимым противником сохраняет задание. Повторный расчёт видимости использует текущие данные после ранения и смены ведущего.

**0724/E0726.** [Pathfinder и Dawnville · движение, видимость и подготовка навигации](evidence/iteration-0724/README.md). Исправлены остановки движения у цели, обновление прицеливания после триггера и проверка противника при смене цели в текущей анимации. Сокращено число повторных обходов мира при подготовке навигации.

**0723/E0725.** [Pathfinder · запрос кнопки до завершения загрузки](evidence/iteration-0723/README.md). Исправлен запрос назначения действия при запуске GSC. При отказе игрок получает первичную ошибку вместо результата последующего обхода уже закрытой сессии. Восстановлены смена цели движения, чтение узлов маскировки и обработка контакта во время боевой анимации.

**0722/E0724.** [Pathfinder · десант, бой и смена укрытия](evidence/iteration-0722/README.md). После сумки и маяка десант вступил в бой. В Dawnville событие цели возобновило скрипт Фоули. Обновлены выбор маршрута, обработка контактов, ориентация и передача локальных снимков.

**0721/E0723.** [Dawnville · движение, урон и диалоги между сценариями](evidence/iteration-0721/README.md). Исправлены вывод объектов в GSC, поля WORLD, здоровье бойца, переход к движению, выбор ближайшего узла и события реплик. В Dawnville сценарий получил mortars и дошёл до 25700 мс без ошибки GSC.

**0720/E0722.** [Запуск кампании и связанные сценарии GSC](evidence/iteration-0720/README.md). По исходным сценариям исправлены запуск без начальной группы бойцов, очистка временных массивов VM, очередь команд, движение триггеров и переходы между назначенной целью, анимацией и репликой. На Dawnville достигнут вызов println в строке 3978.

**0719/E0721.** [Pathfinder и связанные сценарии десанта](evidence/iteration-0719/README.md). Сценарии десанта в двух режимах VM, передача цели при повторном занятии слота бойца и состояние MG42 при подготовке графа. Пользователь подтвердил выход на десантирование в E0721.

**0718/E0720.** [Pathfinder. Обход падающего бойца и стрельба после высадки](evidence/iteration-0718/README.md). Исправлена остановка E0719 у укрытия 139. В Pathfinder две проверки Lite без god дошли до цели 3. После высадки бойцы ищут линию огня и стреляют. У стрелка в окне проверены 40 поз до контакта пули с бойцом другой команды.

**0717/E0719.** [Pathfinder. Контакт бойцов, строй, укрытия и загрузка предметов](evidence/iteration-0717/README.md). После высадки бойцы расходятся, меняют противника и сохраняют точку в строю при движении к укрытию. В прогоне 440 появился стрелок у окна. В двух запусках Lite без god проверены установка маяка и начало цели 3. Сокращено время подготовки предметов.

**0716/E0718.** [Pathfinder. Выбор цели и движение к укрытиям после высадки](evidence/iteration-0716/README.md). После маяка у трёх новых противников подтверждены разные цели и движение к укрытиям. Обновлены выбор цели до и после INIT, расчёт пути, остановка при встречном движении и чтение позы перед гибелью. Два запуска Lite прошли до активации цели 3 со стрельбой и с гранатой. Полное прохождение не подтверждено.

**0715/E0717.** [Pathfinder после маяка. Десант, обход союзников и первая волна](evidence/iteration-0715/README.md). После включения маяка четверо десантников получили разные цели рядом с игроком. Двое обошли друг друга. Первый противник проверил четырёх союзников. Вторая точка появления вызвала проверку видимости до INIT. Вышел архив E0717 Lite.

**0714/E0716.** [Высадка союзников, завершение анимации гибели и отвязка от родителя](evidence/iteration-0714/README.md). После взрыва завершена передача тела часового. В Pathfinder две командные зоны сработали по касанию. Боец отсоединился с активной анимацией. Следующая остановка на setgoalentity игрока в строке 1009.

**0713/E0715.** [Pathfinder. Граната, гибель на бегу и начало высадки](evidence/iteration-0713/README.md). В Pathfinder два прохода Lite до маяка начались с разных атак на часового. Исправлены бросок гранаты, урон от взрыва и переход от бега к гибели. В 365 после установки маяка первый десантник снизился до высоты 107,4.

**0712/E0714.** [Pathfinder. Ранение, гибель бойца и боевая очередь](evidence/iteration-0712/README.md). Проверены мимика после ранения, учёт переданных тел и чтение положения оружия при смене боевого потока. В 339 игрок прошёл бункер и установил маяк. Опубликован E0714 Lite для Windows x86.

**0711/E0713.** [Pathfinder. Анимация самолёта и начало высадки](evidence/iteration-0711/README.md). Самолёт получил animdone. После установки маяка и начала десантирования сценарий создал бойца с углами точки появления. Следующая остановка на запуске потока у нового получателя.

**0710/E0712.** [Pathfinder. Ранение часового и установка маяка](evidence/iteration-0710/README.md). Проверены смерть и ранение часового с возвратом к бою, проезд грузовиков и установка маяка. После вызова автосохранения остановка на анимации самолёта.

**0709/E0711.** [Pathfinder. Грузовик и бой у укрытий](evidence/iteration-0709/README.md). Убраны остановки при удалении водителя и грузовика, смене хвата и замене цели в движении. Проверены раннее попадание в голову, переход к бункеру и стрельба из укрытий.

**0708/E0710.** [Pathfinder. Часовой, укрытия и грузовики](evidence/iteration-0708/README.md). Разобраны пять запусков у дерева. Проверены раннее попадание в голову, четыре удара и обмен оружия. На отдельной сборке машина с водителем дошла до конца пути.

**0707/E0709.** [Pathfinder. Выход из бункера и активация маяка](evidence/iteration-0707/README.md). После боя в бункере сработали start_wave и цепочка 100. Игрок дошёл до маяка и вызвал trigger_use. В fast_truck отсутствует объект транспорта. Проверка связей навигации ускорена.

**0706/E0708.** [Pathfinder. Команды анимации и видимость гранаты](evidence/iteration-0706/README.md). Контроллер принимает команды лица и перехода на бег в фазе сценарных событий. Устранены неверная форма запроса видимости и отказ чтения команды погибшего актёра.

**0705/E0707.** [Pathfinder. Реакция охраны бункера на выстрел](evidence/iteration-0705/README.md). Пули игрока активируют объём у стола. Подтверждены смена шахматной анимации на fight, выход охранника в бой и поражение игрока гранатой.

**0704/E0706.** [Pathfinder. Бой у шахмат, удар по игроку и выход к start_wave](evidence/iteration-0704/README.md). В прямом запуске Pathfinder игрок убил часового и обоих охранников, пережил взрыв, взял аптечку и активировал start_wave. Оригинальный enemy_waves не нашёл trigger_friendlychain по script_chain.

**0703/E0705.** [Pathfinder. Прерывание шахматной сцены и передача тела после смерти](evidence/iteration-0703/README.md). В бункере сценарный охранник погиб за шахматами. Второй остался в бою и в route192 тоже получил смертельное попадание. Разбор его анимации прерван в phase6.

**0702/E0704.** [Бой в бункере Pathfinder, обход и распознавание союзников](evidence/iteration-0702/README.md). Pathfinder. После подбора снаряжения игрок смертельно ранил 537 до выхода из сценки. Следующий кадр отклонил смену состояния. Интегрированы обход соседа и проверка союзника.

**0701/E0703.** [Проверка огня и позы другого бойца между обновлениями](evidence/iteration-0701/README.md). В бункере на Pathfinder оба часовых открыли огонь. Выстрел 537 прошёл проверку модели 536 во время обработки GSC. Остаётся обход соседа.

**0700/E0702.** [Позиционные цели и встречное движение после прерывания анимации](evidence/iteration-0700/README.md). Оба часовых в бункере вышли из сцены с шахматами и выбрали игрока целью. GAME применяет сохранённые координаты без назначения фиктивного узла.

**0699/E0701.** [Мимика, поза и прерывание шахмат в Pathfinder](evidence/iteration-0699/README.md). Видна модель после смертельного попадания. Игрок подобрал вещмешок и вошёл в бункер. Оба часовых начали реагировать, один сменил позу, второй остановился при выходе из сценарной анимации.

**0698/E0700.** [Переход к смерти бойца и обработка касаний](evidence/iteration-0698/README.md). В Pathfinder боец начал animscripts/death, изменил коллизию и вышел из команды. Игрок дошёл до диалога часовых. Проверена остановка из-за независимой мимики.

**0697/E0699.** [Пули игрока, реакция GSC на смерть бойца и меню поражения](evidence/iteration-0697/README.md). В Pathfinder подтверждены попадания по скелету, урон по зонам и продолжение GSC после смертельного попадания. Переход контроллера к состоянию 6 остаётся открытым.

**0696/E0698.** [Укрытие, выстрел из-за угла и смерть игрока в Pathfinder](evidence/iteration-0696/README.md). Боец 178 дошёл до укрытия 153, возобновил стрельбу и смертельно ранил игрока. Проверен переход к команде открытия экрана смерти.

**0695/E0697.** [Переход к укрытию, узлы GSC и проход рядом с игроком](evidence/iteration-0695/README.md). В Pathfinder боец 178 выбрал укрытие 153, дважды подтвердил выбор и дошёл до остановки. Добавлена передача узла в GSC. В последующих прогонах повторный вход в эту ветвь на карте ещё не получен.

**0694/E0696.** [Укрытие, прерывание перезарядки и лицевые клипы](evidence/iteration-0694/README.md). На Pathfinder противник прошёл прерывание перезарядки, продолжил бой и выбрал бросок гранаты. На 63 350 мс проверка игрового мира отклонила гранату. Переход в укрытие проверен отдельно.

**0693/E0695.** [Потеря видимости и преследование по графу](evidence/iteration-0693/README.md). На Pathfinder противник дошёл до запасного поиска, сменил позицию и снова получил линию огня. При выборе пригодного укрытия во время interruptPoint остаётся отказ. Прохождение дальше не подтверждено.

**0692/E0694.** [Поиск линии огня и маршрут из точки прерывания GSC](evidence/iteration-0692/README.md). Противник в Pathfinder выбрал боковое смещение при перекрытой линии огня. Через 650 мс линия огня открылась. Поиск пути к укрытию из GSC прошёл проверку на восьми запросах. Занятие укрытия ещё не подтверждено.

**0691/E0693.** [Поворот после остановки, поиск укрытия и обход стены](evidence/iteration-0691/README.md). В Pathfinder противник выбирает направление после остановки, продолжает путь по GSC и перестраивает маршрут у стены. В одном прогоне зафиксированы 52 выстрела и четыре попадания. Смертельный урон ещё останавливает игру.

**0690/E0692.** [Переход в положение лёжа и повторная стрельба из карабина](evidence/iteration-0690/README.md). В ранней встрече Pathfinder противник ложится, поворачивает, встаёт на колено и повторяет выстрелы. Возврат из прерванного перехода дошёл до действия 202. Поиск цели и поворот после остановки ещё открыты.

**0689/E0691.** [Выстрел Actor, здоровье игрока, остановка в бою и управление взглядом](evidence/iteration-0689/README.md). В Pathfinder подтверждены выстрел из kar98k, нелетальное попадание в игрока, продолжение трассы и работа отдельного потока lookAtTarget. Встреча ещё не завершена.

**0688/E0690.** [Ранняя встреча, цель сценария и направление выстрела Actor](evidence/iteration-0688/README.md). Противник сохраняет выбранного игрока во время смены цели GSC, следует к узлу при краткой потере видимости и рассчитывает выстрел из оружия на ходу. На Pathfinder луч достиг игрока. В этом проходе повреждение и событие выстрела ещё не переданы.

**0687/E0689.** [Боевой маршрут, смена MAIN и прицеливание по GSC](evidence/iteration-0687/README.md). Противник на Pathfinder применил шесть весов прицела к текущему XAnim, перешёл из боевой стойки на бег и получил от ShootRunningVolley команду shoot с целью-игроком. Выстрел пока не выполнен.

**0686/E0688.** [Проверка выстрела, смена стойки и поворот к игроку](evidence/iteration-0686/README.md). На Pathfinder противник прошёл проверку линии огня, сменил стойку и повернулся к игроку. После SetAnimKnob получена команда SetAimAnims с шестью узлами.

**0685/E0687.** [Выбор укрытия и переход к штатному скрипту боя](evidence/iteration-0685/README.md). После обнаружения игрока состояние 4 передало управление состоянию 2. Сохранены потоки, запущенные до возврата combat::main. Проверка выстрела дошла до запроса tag_flash.

**0684/E0686.** [Остановка, новая команда GSC и обнаружение игрока](evidence/iteration-0684/README.md). Противник завершил первую пробежку, принял следующий setgoalnode и выбрал видимого игрока. Реакция после обнаружения ещё открыта.

**0683/E0685.** [От сценарного поворота до первого узла пешком](evidence/iteration-0683/README.md). После поворота NPC прошёл путь из семи точек, сменил бег на шаг и физически достиг узла. Завершение пути ещё открыто.

**0682/E0684.** [Смена цели в работающем MAIN и стоимость проверки GSC](evidence/iteration-0682/README.md). GAME сохранила активный MAIN при повторном setgoalnode. На 190 тактах бега среднее GAME снизилось с 375,05 до 174,82 мс.

**0681/E0683.** [Команды GSC после паузы и смена цели в Pathfinder](evidence/iteration-0681/README.md). GAME 86 принимает команды действующего потока бега после wait, читает GetEye между шагами анимации и передаёт последующие позы в CGAME. В 34700 мс новое назначение № 3 потеряло связь с графом.

**0680/E0682.** [Взгляд и дочерние потоки при переходе к бегу](evidence/iteration-0680/README.md). Для GAME 86 исправлены время и источник GetEye. В Pathfinder обычный run::main получил позу головы, применил четыре направления и зарегистрировал переход. Следующий вызов после wait остановлен в 24950 мс.

**0679/E0681.** [Сценарий бега на маршруте действующего актёра](evidence/iteration-0679/README.md). GAME 86 и CGAME 61 собираются с --campaign. В Pathfinder отрисовщик принял тело и оружие. После поворота актёр построил путь и вошёл в штатный run::main.

**0678/E0680.** [Контроллер GSC и первая поза противника у дерева](evidence/iteration-0678/README.md). В сборке 86/61 клиент принял позу 178, сервер сменил клипы 914, 913, 912. После возврата в 4 остановка в 24800 мс.

**0677/E0679.** [Session и контроллер карты](evidence/iteration-0677/README.md). Проверка поставщика анимации Actor в Session для карт без турельного профиля.

**0676/E0678.** [Каталог поз](evidence/iteration-0676/README.md). ENGINE, GAME и CGAME обновлены согласованно, UI сохранён. Проверены ABI 77/59 и 85/61, запуск 85/61 на Mesa.

**E0677.** [NODE](evidence/iteration-0675/NODE.json) проверен на 85/61. Упакован отдельный ZIP на VPS. Обычная 77/59 прошла проверку ABI.

**E0676.** [GAME 77/59](evidence/iteration-0674/GAME.json) прошёл загрузку. Локальный ZIP для ручного просмотра содержит отдельный вариант PHASE 85/61.

**E0675.** [GAME 77/59](evidence/iteration-0673/GAME.json) прошёл проверку загрузки. Оба игровых прогона использовали отдельные диагностические GAME 85/61. Релиз не обновлялся.

**E0674.** MSVC x86, [GAME 77/59](evidence/iteration-0672/normal01.json) b51ee4be, [GAME 85/61](evidence/iteration-0672/dialog01.json) ab98b880. Оба прошли проверку ABI. Для игрового прогона использован только отдельный комплект 85/61 с наблюдателем. Нового релиза нет.

**2026-12-10 — fresh accepted full x86 user build distributed.** EXE+3DLLs+OpenAL at ZIP root, direct WolfSP.exe/Proton, no BAT/PS/CFG; current root copy in user's separate game directory.299dependencies and exported load/ABI query checks PASS; no full gameplay acceptance. P9 executable/module naming remains unfinished; CoDSP.exe is not replaced. [2026-12-10 user build](deliveries/2026-12-10-fa1c2ac/README.md)

**E0239/0237 — CRC review ENGINE rebuilt from unzip.c+61qualified objects/link/3DLLreuse/no warnings. Source/binary hashes retained; no new distribution or activation, E0185 user archives unchanged.** [evidence/native stream CRC restoration](evidence/iteration-0237/README.md)

**E0238/0236 — No new production build/distribution. E0236 ENGINE/3DLL hashes reused because accepted source is unchanged; native/actual-unzip plain+ASan and two release benchmark executables compiled. E0185 user archives retained.** [evidence/native current-open and rejected16KiB](evidence/iteration-0236/README.md)

**E0237/0235 — No new production build/distribution. Unchanged E0236 ENGINE/3DLL hashes and compile receipts reused; actual unzip.c and VFS compiled in new plain/ASan components. User E0185 GAME/ZIP unchanged.** [evidence/native ZIP reopen owner](evidence/iteration-0235/README.md)

**E0236/0234 — Review ENGINE files.c rebuilt,61qualified objects/link/3DLLreuse/no warnings. No new distribution or activation; E0185 user archives retained.** [evidence/native loose admission](evidence/iteration-0234/README.md)

**E0235/0233 — reader review ENGINE built, no new distribution.** files.c1freshTU+61qualified objects/link/3DLLreuse/no warnings. [Dependency/header/source/module hashes](evidence/iteration-0233/validation-summary.json). Source activation/full-game/naming remain pending; E0185 archives retained. [evidence/native reader ABI and prefixes](evidence/iteration-0233/README.md)

**E0234/0232 — path review ENGINE built, no new distribution.** files.c1freshTU+61qualified E0233 objects/link/3DLLreuse/no warnings. [Build/dependency/header/module hashes](evidence/iteration-0232/validation-summary.json). Naming/full-game and review activation remain pending; user E0185 archives retained. [evidence/caller-owned OS paths](evidence/iteration-0232/README.md)

**E0233/0231 — cleanup review ENGINE built, no distribution.** files/common2freshTU+60qualified objects/link/3DLLreuse/no warnings; [dependency/header matrix/module hashes](evidence/iteration-0231/validation-summary.json). Accepted review remains unactivated; naming/Windows/full-game checks pending, user E0185 archives retained. [evidence/explicit quit cleanup](evidence/iteration-0231/README.md)

**E0232/0230 — no new whole build/distribution.** Source/build inputs unchanged; accepted E0231 ENGINE and3DLLs hash-reused. Native contract fixture compiled plain+ASan with real probe, not full game acceptance. User E0185 archives/naming/Windows status unchanged. [evidence/loaded metadata contract](evidence/iteration-0230/README.md)

**E0231/0229 — referenced owner review ENGINE built, no distribution.** files.c1freshTU+61qualified objects/link/3DLLreuse/no warnings; [sourceDependencies/module hashes](evidence/iteration-0229/validation-summary.json). Active/user E0185 binaries/archives and executable naming/full-game acceptance unchanged. [evidence/referenced metadata owner](evidence/iteration-0229/README.md)

**E0230/0228 — pak policy review ENGINE built, no distribution.** files.c1freshTU+61qualified objects/link/3DLLreuse/no warnings; [sourceDependencies/module hashes](evidence/iteration-0228/validation-summary.json). Executable naming/Windows/full-game acceptance unchanged; active/user E0185 archives retained. [evidence/native pak comparison](evidence/iteration-0228/README.md)

**E0229/0227 — reference-owner review ENGINE built, no new distribution.** files.c1freshTU+61qualified objects/link/3DLLhashreuse/no warnings; [sourceDependencies/module hashes](evidence/iteration-0227/validation-summary.json). Naming/Windows/full-game acceptance unchanged; active/user E0185 archives retained. [evidence/native pack reference owner](evidence/iteration-0227/README.md)

**E0228/0226 — review ENGINE rebuilt, no distribution.** files.c1freshTU+61qualified objects/link,3DLLhashreuse/no warnings; [sourceDependencies/module hashes](evidence/iteration-0226/validation-summary.json). Executable naming/full Windows/game acceptance unchanged; user E0185 archives retained. [evidence/loaded pack exports](evidence/iteration-0226/README.md)

**E0227/0225 — language-policy review ENGINE rebuilt, no distribution.** [evidence/language selection and translation](evidence/iteration-0225/README.md)1freshfiles/61qualified objects/link/3DLLhashreuse/no warnings. [Four module hashes/sourceDependencies](evidence/iteration-0225/validation-summary.json). Active/user GAME/ZIP unchanged; native error/UI/export and full Windows/game acceptance remain partial.

**E0226/0224 — catalog review ENGINE built, no new distribution.** [evidence/connected StringEd catalog](evidence/iteration-0224/README.md)1freshfiles TU/newcatalog include+header/61qualified objects/link/3DLLhashreuse/no warnings. [Four module hashes/sourceDependencies](evidence/iteration-0224/validation-summary.json). Active/user GAME/ZIP unchanged; full executable/PE/retail ABI/Windows/game acceptance remains partial.

**E0225/0223 — no production binary change.** [evidence/original StringEd storage](evidence/iteration-0223/README.md) Native storage fixture plain+ASan PASS; exact E0223 ENGINE/link/three DLL hashes reused because active/review source is unchanged. No new distribution/executable/Windows/game/retail ABI acceptance.

**E0224/0222 — no production binary change.** [evidence/original StringEd admission](evidence/iteration-0222/README.md) Fixture/native reference compiles plain+ASan PASS; previous E0223 ENGINE2freshTUs+60objects/link/3DLL hashes reused because active/review sources unchanged. No new distribution/executable/Windows/game/retail ABI acceptance.

**E0223/0221 — review ENGINE linked after language-count wiring, no distribution activation.** [evidence/language availability](evidence/iteration-0221/README.md)2freshcommon/files TUs/new private header+60qualified objects/link,3DLLhashreuse/no warnings. [Commands/sourceDependencies/four module hashes](evidence/iteration-0221/validation-summary.json). Original catalog/Windows/menu/game acceptance and executable/PE/retail ABI remain partial; user GAME/ZIP unchanged.

**E0222/0220 — configuration review ENGINE rebuilt, no distribution activation.** [evidence/native localized directories](evidence/iteration-0220/README.md)1freshfiles TU/new include +61qualified objects/link,3DLLreuse, no warnings. [Four module hashes/toolchain/sourceDependencies](evidence/iteration-0220/validation-summary.json). Active source/user GAME/ZIP unchanged; full executable/PE/retail ABI/Windows/game acceptance remains partial.

**E0221/0219 — configuration review ENGINE rebuilt, not a distribution change.** [evidence/localized PK3 ownership](evidence/iteration-0219/README.md) One files.c TU/new private include +61qualified objects/link,3DLLreuse, no warnings. [Four module hashes/toolchain/dependencies](evidence/iteration-0219/validation-summary.json). Active source and user GAME/ZIP unchanged; names/PE/retail ABI/full Windows startup remain partial. No new release or original-resource archive.

**E0218/0216 — configuration review ENGINE rebuilt with one Cvar TU.** 61qualified objects and3DLLs reused; component Cvar/archive11groups plain+ASan PASS. Original clear order retained; full startup/CFG/profile/VFS/OS and native executable naming remain pending. [Evidence](evidence/iteration-0216/README.md).

**E0217/0215 — connected Windows recommendation PARTIAL/review only.** Implemented a connected Windows/common/Cvar recommendation proposal with a real WinMain hardware producer and real common consumer. Native-style CSV selection replaces Windows RTCW quality recipes; copied selected values survive resource free, configure.cfg executes first, then forced/archive values, hardware profile and optional snd_restart. Startup recommendations now precede the final command-line overrides. The active source remains unchanged; archive/CFG/OS integration is still pending.70common+194Windows groups/config ASan/3freshENGINE TUs/link, zeroC4013. Private paired header/getter/prompt/forced-archive setter has real owners; no DLL ABI change. Candidate full34028afad7c0ee9b5bbdaad67ebb8f0526487412/srcb0e87cc59f6694bf592c5e051df88ce787b3f442. Archive-dirty clear after early recommendation, actual Cvar reset/latch/config persistence, original CFG/VFS and full OS/startup remain unaccepted; no blanket MATCHED or activation. [evidence/connected recommendation review](evidence/iteration-0215/README.md)

**E0216/0214 — original hardware/profile algorithms BOUNDED.** Qualified the actual original hardware and profile algorithms under recorded OS/COM/Cvar boundaries. Fifteen original functions execute CPU timing, memory fallback/rounding, DirectDraw/WGL video fallback/rounding, profile tolerances and forced profile writes. Actual WinMain inlines the hardware producer before Com_Init; the standalone4514d0 helper has no direct E8/E9 caller in the captured image.152groups/config ASan/15functions/45jump preservation; memory uses available-virtual warning/physical1024cap, DD uses total bytes, profile flags65 and four forced writes acknowledge changed hardware before prompt. Native WinMain owner and DeleteDC ABI established; OS devices/Cvar serialization/locale/SSE/full startup remain unaccepted. No placeholder/provider registration, source or module change. [evidence/native hardware and profile policy](evidence/iteration-0214/README.md)

**E0213/0211 — connected Windows/common startup owner PARTIAL, review-only.** Implemented a connected Windows/common startup owner in the isolated configuration proposal: WinMain calls the hidden PID-marker controller before Com_Init, YES sets a private common persistent latch, Com_SafeMode uses it only after scanning/consuming command-line requests, and Sys_Quit performs paired owned cleanup. Actual module-basename matching and handle cleanup are implemented; no guessed Cvar or unused setter. [evidence/paired Windows-common proposal/limits](evidence/iteration-0211/README.md)29groups/config ASan/native16branches,2ENGINE TUs/link/60objects/3DLL reuse PASS. Private setter/header has real consumers; no new Cvar or DLL ABI change. Authored English early dialogs and owned cleanup/path-failure guards are explicit; original low-memory/localization/recommended/full OS/profile remain pending. No active source or binary replacement.

**E0212/0210 — native Windows startup owner BOUNDED, port bridge pending.** Qualified the actual original Windows startup controller, executable-derived marker basename and clean-delete window. The previously unresolved dialog import is MessageBoxA: its captured pointer matches the direct current x86 USER32 export, while GetProcAddress returns a different pointer. No cause or bypass of that difference is assumed. The configuration proposal is unchanged; its Windows/common bridge remains to be implemented. [evidence/native Windows lifecycle/limits](evidence/iteration-0210/README.md) Hidden relative-CWD `__basename` marker stores DWORD PID;20groups/config ASan/16native branches. Real OS process provider/allowdupe/error/full quit and private common latch implementation remain open; no new Cvar or API was added. Direct MessageBoxA export identity resolves the prior address mismatch without bypassing GetProcAddress. No source or binary activation.

**E0206/0204 — genuine arena and independent server binding qualified.** Replaced the authored arena boundary with the actual original MT size table, intrusive free tree, splitting/coalescing and allocator/free/init, composed through the native interner and configuration-bank callers. The usable pool is65535eight-byte units, and freed IDs/addresses can be reused immediately. Original server configuration strings are now statically tied to that same native owner. [evidence/arena+server binding/limits](evidence/iteration-0204/README.md)32groups/config plain+ASan/98conditional checks, no source/ABI/name activation. Candidate target is real server string owner with compatible consumers, preserving2560/current headers/protected client structures. Actual MT diagnostics/nonlocal VM unwind and full lifecycle remain pending; old numeric-ID/pointer assumptions rejected. E0202 build/E0185/OFF sound intact.

**E0205/0203 — native configuration-bank ownership qualified, arena/integration pending.** Executed the actual native interner/hash/reference destruction together with client configuration-bank initialization, command updates and cleanup. Live empty rows share a retained nonzero ID; the16-bit header word stores owners minus1, so zero means one live owner. User-mask and full-length collision behavior are now qualified; native arena/reset integration remains before production adoption. [evidence/owner contract/limits](evidence/iteration-0203/README.md)8complete original functions/18groups/config plain+hostASan and41conditional-instruction preservation pass.2048live slots share retained nonzero emptyID; zeroID only uninitialized/cleared reader state, not ordinary live empty. Current2560/copied-state/ownership safeguards and distinct ABI gates retained. Actual MT/reset/network/server/GSC consumers still required before paired source adoption; no module/client/frame/name change. E0202 build/E0185/OFF sound unchanged.

**E0204/0202 — actual bootstrap data contract, pending native layout/ownership integration.** Qualified actual original UI API negotiation and initialization call order, the shared160-byte renderer metadata copy and16-bit interned client configuration-string references. The port uses a7268-byte renderer record and copied integer-offset gameState strings. These are concrete data/ownership boundaries; no version-only or layout-cast repair was accepted. [evidence/contract/limits](evidence/iteration-0202/README.md) Original complete UI gate/init order, CG0noarg consumer/metadata/configstring2/versioncod-sp statically traced.49groups/config plain+hostASan pass. Native160byte record width132/height136 versus current7268/7236/7240; current copied-state/bounds/2560slots and distinct UI4/state44 compatibility gates retained. Original string16bit ID/current pool+8ID+4 reader is not allocator/refcount/lifetime proof. No source/name/ABI/client frame change; full native module/game acceptance pending. Next actual common configstring producer/ownership; E0202 module hashes/E0185/OFF sound intact.

**E0203/0201 — original loader and entry contract, P9M1A component-qualified.** Qualified the actual original native DLL loader, three dllEntry setters and selected vmMain dispatch arguments. Its core path/export/bind/refusal order matches the tested port loader core; matching export names still do not imply ABI compatibility. Actual original UI query returns6 while current port returns4. No production constant/name/ABI change accepted. [evidence/contract/limits](evidence/iteration-0201/README.md) Actual constructor names game/cgame/ui; path/export/publish/bind/refusal order98cases plain+hostASan. Plain three real setters, originalUI6/port4 and6real dispatch argument groups pass. CG0forwardsnone versus port init2, CG3forwards6 versus port draw/host metadata; UI1forwardsnone versus port boolean. Internal register calling conventions do not alter the external cdecl integer boundary. Full syscall/init/lifecycle/frame semantics/native names/metadata unaccepted; no constant/name/source change. E0202 four-module165dep build and E0185/archives/OFF sound unchanged.

**E0202/0200 — P9M0 prerequisite closed; native names/loader contract next.** Closed the two active CG implicit-declaration boundaries with the exact existing static predicate prototype and unchanged shared sibling-path helper. Current and pinned541A caller graphs now have the real helper body; no snapshot/mapping, numerical algorithm, routing, wire type or actor ownership guard changed. [evidence/limits](evidence/iteration-0200/README.md) Exact static int(const entityState_t*) prototype and original sibling-path signature/body, no exported syscall/wire/layout change. Fresh4module165dep/export build zeroC4013, actual current/pinned callers and routing/R49 plain+ASan PASS. Matching dllEntry/vmMain exports do not prove retail module ABI; P9M1 loader/name/init/unload/argument contract remains IN_PROGRESS. OFF sound already qualified same closure and stays separate; user artifacts unchanged. Full DObj/client/game/Training acceptance pending.

**E0201/0199 — P9 console filename owner.** Actual common owner/failure output now console.log; supported tools use canonical-first/legacy-read fallback and reset polling cursor. [evidence/limits](evidence/iteration-0199/README.md) Native buffering/async/flush/FS base-home-search/flags retained.9groups/config ASan/reader blocks/10Python compile/fresh4modules165deps/exports PASS; two unchanged baseline CG declaration warnings recorded, no full CG/game ABI acceptance. GAME/user archives/OFF sound unchanged; original whole logging/output/config/native module names/GUI/save/campaign still pending.

**E0055 /0053 update.** Own debugdump captured AV/context, notthepriornondebugCPPtype; knownGL_EXTENSIONS spanreaches writableboundary. Evidence-based explicit childMesa year2005 profile leaves GL4.6/requiredchecks active and permits normaloriginal rendererInit/shadersfinish; nextMiles waveOutOpen failure with0outputdevices andWTSDisconnected. Noaudio/display/OSbypass, nooriginalmenu/gamegrant. Production0fe unchanged. [Evidence](evidence/iteration-0053/README.md).

**E0054 /0052 update.** Пара app-local PE32MesaDLL проверена поarchive/PE/imports и фактическимloadedhashes. Bothoriginal/port reached llvmpipeOpenGL4.6; original thenE06D7363 beforemenu, throwingcallerunknown. Portmainmenu capturedafterforegroundactivation; Down/clicks didnottransition, no reliableinput/gameplay grant. WTSActive/capture succeeded thistrial. Production0fe unchanged, no systemdriver/source/Steam/GSC changes. [Results](evidence/iteration-0052/README.md).

**E0053 /0051 update.** Child-only Steam directory PATH снял Failed to find Steam; actual Steam.dll hash+unchanged inputs подтверждены. Retail system GDI Generic1.1 rejected required graphics features доmenu. Current display session WTSDisconnected, screenshots CreateForMonitor0x80070057; новых визуальных/input checkpoints нет. Source0fe unchanged. [Evidence](evidence/iteration-0051/README.md).

Дата:4 декабря2026; E0052 / iteration0050. Parent `ac040d6976a21f0e5a161455aca7eb6d6a22317c`, производственный src-tree `0fe962e5eb7495f8727f177ddc42b0a228895658` без изменений. Это baseline/карта оставшейся работы, не приёмка P9.

Цель — собственный `CoDSP.exe` с оригинально согласованной загрузкой модулей, метаданными, конфигурацией и поведением. Переименование не является реализацией. Retail-подписи не копировать; порт явно идентифицировать как reconstructed build.

| Область | Статус | Подтверждённое состояние / проверка |
|---|---|---|
| EXE/target | MISMATCH | `tools/windows-x86.json:724` выдаёт `WolfSP.exe`; целевой `CoDSP.exe` ещё не реализован |
| GAME target | MISMATCH | `tools/windows-x86.json:1336`: `qagamex86.dll`; server `VM_Create("qagame",...)` в `src/server/sv_game.c:1160`; целевой `gamex86.dll` требует loader/ABI этапа |
| CGAME/UI names | PARTIAL | `cgamex86.dll`/`uix86.dll` совпадают именами; это не подтверждает ABI |
| Game window title | PARTIAL | `src/win32/resource.h:33` / `win_glimp.c:618`: Call of Duty; окно наблюдалось E0051; retail window/metadata parity не проверена |
| Icon | MISMATCH | `src/win32/winquake.rc:56` использует `qe3.ico`; оригинальная иконка/права распространения не исследованы |
| PE metadata/version | UNVERIFIED | Сохранены disk PE metadata/hashes обеих сборок; полный version resources/подписи/manifest не сопоставлены |
| Version strings / user text | PARTIAL | В consumer diagnostics ещё встречается WolfSP.exe; единый аудит пользовательских строк открыт |
| Packaging / clean installation | UNVERIFIED | E0051 использовал отдельные runtime/profile paths; запуск порта из original directory не принимался |

[PE metadata](evidence/iteration-0050/compatibility-pe-metadata.json) фиксирует x86 PE32 и экспорты без коммерческих бинарников. [ABI](MODULE_ABI_STATUS.md), [конфигурация](CONFIG_STATUS.md), [VFS](FILESYSTEM_STATUS.md) имеют самостоятельные критерии.

- [ ] CoDSP target + loader module naming согласованы с оригинальными точками входа.
- [ ] Экспорты, syscall ABI, arguments/results, init/shutdown/unload сопоставлены.
- [ ] Иконка, version/PE metadata и пользовательские строки проверены; retail подписи не имитируются.
- [ ] Сборка и все инструменты используют новые пути без потери ранее принятых оптимизаций.
- [ ] console.log, чистый original default.cfg, сохранение настроек и оригинальные menu consumers работают.
- [ ] Training полностью завершён с переходом в us_intro; остальные отличия документированы.

Изменения ENGINE/loader/renderer/client выполняются отдельной клиентской/интеграционной веткой после устойчивого server checkpoint. Автоматического merge/rebase нет. Следующий шаг P9: сравнить реальный retail module entry/syscall contract с текущим `VM_Create`/`Sys_LoadDll`, составить связный патч целевого naming и инструментов; cosmetic rename не принимать.
