# Изменение готовности систем Call of Duty SP

[Сводка](ENGINE_SYSTEMS_READINESS.md) · [JSON](ENGINE_SYSTEMS_READINESS.json)

Записи идут от новых к старым. Изменения в п.п. рассчитываются только для двух доступных общих оценок. Изменения критериев при N/A сохраняются отдельно.

## 0732 · [E0734](native-game-runtime/evidence/iteration-0732/README.md)

В проверке E0734 на Windows GSC запустился без аргументов у EXE на 950 мс. Отдельно проверено приземление при сервере -1966357119. В GAME восстановлен возврат из сценарной анимации в бой. Оценки сохранены.

Затронуты в технической работе — [ENGINE · запуск Windows x86 и цикл приложения](ENGINE_SYSTEMS_READINESS.md#s-engine), [Серверный кадр и планировщик GAME](ENGINE_SYSTEMS_READINESS.md#s-server), [Клиент ENGINE · подключение и смена состояния](ENGINE_SYSTEMS_READINESS.md#s-client), [Windows, клавиатура, мышь и usercmd](ENGINE_SYSTEMS_READINESS.md#s-input), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route), [NPC · атака, стрельба и укрытия](ENGINE_SYSTEMS_READINESS.md#s-npc-combat).

Критерии и оценки не изменились.

## 0731 · [E0733](native-game-runtime/evidence/iteration-0731/README.md)

E0733. Исправлен отказ getKeyBinding при отрицательном идентификаторе сервера. Проверена загрузка и высадка на Windows с точным номером из журнала DroidDeck. Исправлен обход погибшего бойца. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [NPC · атака, стрельба и укрытия](ENGINE_SYSTEMS_READINESS.md#s-npc-combat), [Серверный кадр и планировщик GAME](ENGINE_SYSTEMS_READINESS.md#s-server), [ENGINE · запуск Windows x86 и цикл приложения](ENGINE_SYSTEMS_READINESS.md#s-engine), [Клиент ENGINE · подключение и смена состояния](ENGINE_SYSTEMS_READINESS.md#s-client), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [Windows, клавиатура, мышь и usercmd](ENGINE_SYSTEMS_READINESS.md#s-input), [Владелец программы карты, session и INIT](ENGINE_SYSTEMS_READINESS.md#s-bootstrap).

Критерии и оценки не изменились.

## 0730 · [E0732](native-game-runtime/evidence/iteration-0730/README.md)

E0732. Pathfinder запускается и проходит высадку на Windows x86 без читов. С `god` включены оба маяка и получена третья задача. Исправлены выстрелы при пересечении, обновление взгляда, смена цели и ожидание в бою. Оценки сохранены.

Затронуты в технической работе — [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [NPC · атака, стрельба и укрытия](ENGINE_SYSTEMS_READINESS.md#s-npc-combat), [Оружие · определения, режимы и выбор](ENGINE_SYSTEMS_READINESS.md#s-weapon).

**Сверка зависимостей.** Проверены 82 системы, 201 зависимость без циклов и 167 уникальных путей исходников. Сверены вызов привязки через GAME, сервер, клиент и CGAME, движение после смены цели, завершение анимации, контакты и передача попадания от сервера в GAME. В обоих запусках выпуска совпали четыре бинарных файла и интерфейсы 86/61. Остаётся проверить обход после выхода бойца из команды. Завершение кампании и сохранение действующей VM не подтверждены.

Критерии и оценки не изменились.

## 0729 · [E0731](native-game-runtime/evidence/iteration-0729/README.md)

Восстановлены выбор парных узлов, переход к сценарию движения и возврат, удержание маршрута при встречном движении и арифметика ранений. В Pathfinder завершены две задачи, закрыты четыре точки появления врагов. Оценки сохранены.

Затронуты в технической работе — [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [PathNodes · граф, видимость и связи](ENGINE_SYSTEMS_READINESS.md#s-nodes), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [NPC · атака, стрельба и укрытия](ENGINE_SYSTEMS_READINESS.md#s-npc-combat), [Оружие · определения, режимы и выбор](ENGINE_SYSTEMS_READINESS.md#s-weapon).

Критерии и оценки не изменились.

## 0728 · [E0730](native-game-runtime/evidence/iteration-0728/README.md)

После удаления точек появления запросы GSC работают с актуальным составом. До перехода к смерти учитываются команды активных потоков укрытия и движения. Освобождение актёра снимает его номер с обходного пути соседей, сохраняя младшее слово. Сокращена подготовка чтения направления и расстояния до врага. Для независимых потоковых эффектов восстановлены пустой канал и auto без замены реплики и таймера GSC. Оценки сохранены.

Затронуты в технической работе — [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [PathNodes · граф, видимость и связи](ENGINE_SYSTEMS_READINESS.md#s-nodes), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [NPC · атака, стрельба и укрытия](ENGINE_SYSTEMS_READINESS.md#s-npc-combat), [Оружие · определения, режимы и выбор](ENGINE_SYSTEMS_READINESS.md#s-weapon), [Звук · S_RegisterSound, алиасы и декодирование](ENGINE_SYSTEMS_READINESS.md#s-sound), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame).

Критерии и оценки не изменились.

## 0727 · [E0729](native-game-runtime/evidence/iteration-0727/README.md)

Исправлены порядок вычислений DoDamage и обработка попадания в собственный origin бойца. Проверенный запрос головы при смерти действует до отделения тела. Удаление зарегистрированной точки появления завершает привязанные к ней ожидания VM и сохраняет созданных бойцов. Общий обработчик взрывов получает spawnflags модели и размещённой аптечки. При face motion поворот использует уже обновлённую историю направлений. Оценки сохранены.

Затронуты в технической работе — [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [PathNodes · граф, видимость и связи](ENGINE_SYSTEMS_READINESS.md#s-nodes), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [NPC · атака, стрельба и укрытия](ENGINE_SYSTEMS_READINESS.md#s-npc-combat), [Оружие · определения, режимы и выбор](ENGINE_SYSTEMS_READINESS.md#s-weapon).

Критерии и оценки не изменились.

## 0726 · [E0728](native-game-runtime/evidence/iteration-0726/README.md)

Исправлены обработка привязок вне локали C, завершение анимации попадания при смерти и удаление после сигнала о достижении цели. При выстрелах бойцов учитываются подвижные поверхности и пересечения триггеров урона. Вызов CanSee из GSC обновляет просроченную запись видимости. Оценки сохранены.

Затронуты в технической работе — [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [PathNodes · граф, видимость и связи](ENGINE_SYSTEMS_READINESS.md#s-nodes), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [NPC · атака, стрельба и укрытия](ENGINE_SYSTEMS_READINESS.md#s-npc-combat), [Windows, клавиатура, мышь и usercmd](ENGINE_SYSTEMS_READINESS.md#s-input), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [Клиент ENGINE · подключение и смена состояния](ENGINE_SYSTEMS_READINESS.md#s-client), [Триггеры, области и активация](ENGINE_SYSTEMS_READINESS.md#s-trigger), [Оружие · определения, режимы и выбор](ENGINE_SYSTEMS_READINESS.md#s-weapon).

Критерии и оценки не изменились.

## 0725 · [E0727](native-game-runtime/evidence/iteration-0725/README.md)

Исправлены удаление созданных сценарием бойцов после прибытия к цели, запись dropweapon из обработчика смерти, переходы поиска цели и укрытия. Союзник с невидимым противником сохраняет задание. Повторный расчёт видимости использует текущие данные после ранения и смены ведущего. Оценки сохранены.

Затронуты в технической работе — [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [PathNodes · граф, видимость и связи](ENGINE_SYSTEMS_READINESS.md#s-nodes), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [NPC · атака, стрельба и укрытия](ENGINE_SYSTEMS_READINESS.md#s-npc-combat).

Критерии и оценки не изменились.

## 0724 · [E0726](native-game-runtime/evidence/iteration-0724/README.md)

Исправлены остановки движения у цели, обновление прицеливания после триггера и проверка противника при смене цели в текущей анимации. Сокращено число повторных обходов мира при подготовке навигации. Оценки сохранены.

Затронуты в технической работе — [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [PathNodes · граф, видимость и связи](ENGINE_SYSTEMS_READINESS.md#s-nodes), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [Серверный кадр и планировщик GAME](ENGINE_SYSTEMS_READINESS.md#s-server), [CM и SV · формы, маски и трассировка](ENGINE_SYSTEMS_READINESS.md#s-collision), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [NPC · атака, стрельба и укрытия](ENGINE_SYSTEMS_READINESS.md#s-npc-combat), [ENGINE · запуск Windows x86 и цикл приложения](ENGINE_SYSTEMS_READINESS.md#s-engine).

Критерии и оценки не изменились.

## 0723 · [E0725](native-game-runtime/evidence/iteration-0723/README.md)

Исправлен запрос назначения действия при запуске GSC. При отказе игрок получает первичную ошибку вместо результата последующего обхода уже закрытой сессии. Восстановлены смена цели движения, чтение узлов маскировки и обработка контакта во время боевой анимации. Оценки сохранены.

Затронуты в технической работе — [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [PathNodes · граф, видимость и связи](ENGINE_SYSTEMS_READINESS.md#s-nodes), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [Серверный кадр и планировщик GAME](ENGINE_SYSTEMS_READINESS.md#s-server), [CM и SV · формы, маски и трассировка](ENGINE_SYSTEMS_READINESS.md#s-collision), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [NPC · атака, стрельба и укрытия](ENGINE_SYSTEMS_READINESS.md#s-npc-combat), [Клиент ENGINE · подключение и смена состояния](ENGINE_SYSTEMS_READINESS.md#s-client), [ENGINE · запуск Windows x86 и цикл приложения](ENGINE_SYSTEMS_READINESS.md#s-engine), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [Владелец программы карты, session и INIT](ENGINE_SYSTEMS_READINESS.md#s-bootstrap), [Cvar, CFG и привязки настроек](ENGINE_SYSTEMS_READINESS.md#s-config), [Windows, клавиатура, мышь и usercmd](ENGINE_SYSTEMS_READINESS.md#s-input).

Критерии и оценки не изменились.

## 0722 · [E0724](native-game-runtime/evidence/iteration-0722/README.md)

После сумки и маяка десант вступил в бой. В Dawnville событие цели возобновило скрипт Фоули. Обновлены выбор маршрута, обработка контактов, ориентация и передача локальных снимков. Оценки сохранены.

Затронуты в технической работе — [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [Здоровье, урон и события попадания](ENGINE_SYSTEMS_READINESS.md#s-damage), [PathNodes · граф, видимость и связи](ENGINE_SYSTEMS_READINESS.md#s-nodes), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [Триггеры, области и активация](ENGINE_SYSTEMS_READINESS.md#s-trigger), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [Серверный кадр и планировщик GAME](ENGINE_SYSTEMS_READINESS.md#s-server), [CM и SV · формы, маски и трассировка](ENGINE_SYSTEMS_READINESS.md#s-collision), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [DObj · скелет, кости и теги](ENGINE_SYSTEMS_READINESS.md#s-dobj), [Notetrack · регистрация, доставка и продолжение](ENGINE_SYSTEMS_READINESS.md#s-notes), [Выбор противника и оценка угроз](ENGINE_SYSTEMS_READINESS.md#s-threat), [Группы и координация NPC](ENGINE_SYSTEMS_READINESS.md#s-squad), [ENGINE · point sight и кеш видимости](ENGINE_SYSTEMS_READINESS.md#s-sight-query), [NPC · атака, стрельба и укрытия](ENGINE_SYSTEMS_READINESS.md#s-npc-combat), [Взгляд, поворот корпуса и ориентация](ENGINE_SYSTEMS_READINESS.md#s-look), [Серверные snapshots и передача состояния](ENGINE_SYSTEMS_READINESS.md#s-snapshot), [Клиент ENGINE · подключение и смена состояния](ENGINE_SYSTEMS_READINESS.md#s-client), [ENGINE · запуск Windows x86 и цикл приложения](ENGINE_SYSTEMS_READINESS.md#s-engine).

Критерии и оценки не изменились.

## 0721 · [E0723](native-game-runtime/evidence/iteration-0721/README.md)

Исправлены вывод объектов в GSC, поля WORLD, здоровье бойца, переход к движению, выбор ближайшего узла и события реплик. В Dawnville сценарий получил mortars и дошёл до 25700 мс без ошибки GSC. Оценки сохранены.

Затронуты в технической работе — [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · значения, ссылки и массивы](ENGINE_SYSTEMS_READINESS.md#s-values), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [Здоровье, урон и события попадания](ENGINE_SYSTEMS_READINESS.md#s-damage), [PathNodes · граф, видимость и связи](ENGINE_SYSTEMS_READINESS.md#s-nodes), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [Триггеры, области и активация](ENGINE_SYSTEMS_READINESS.md#s-trigger), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [Серверный кадр и планировщик GAME](ENGINE_SYSTEMS_READINESS.md#s-server), [CM и SV · формы, маски и трассировка](ENGINE_SYSTEMS_READINESS.md#s-collision), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [DObj · скелет, кости и теги](ENGINE_SYSTEMS_READINESS.md#s-dobj), [Notetrack · регистрация, доставка и продолжение](ENGINE_SYSTEMS_READINESS.md#s-notes), [Звук · S_RegisterSound, алиасы и декодирование](ENGINE_SYSTEMS_READINESS.md#s-sound), [Диалоги, голос и sounddone](ENGINE_SYSTEMS_READINESS.md#s-dialogue).

Критерии и оценки не изменились.

## 0720 · [E0722](native-game-runtime/evidence/iteration-0720/README.md)

По исходным сценариям исправлены запуск без начальной группы бойцов, очистка временных массивов VM, очередь команд, движение триггеров и переходы между назначенной целью, анимацией и репликой. На Dawnville достигнут вызов println в строке 3978. Оценки сохранены.

Затронуты в технической работе — [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [Стационарное оружие и турели](ENGINE_SYSTEMS_READINESS.md#s-turret), [Транспорт · VehicleNode, движение и события](ENGINE_SYSTEMS_READINESS.md#s-vehicles), [Здоровье, урон и события попадания](ENGINE_SYSTEMS_READINESS.md#s-damage), [PathNodes · граф, видимость и связи](ENGINE_SYSTEMS_READINESS.md#s-nodes), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [Триггеры, области и активация](ENGINE_SYSTEMS_READINESS.md#s-trigger), [Связи сущностей · linkto, unlink и обход дочерних объектов](ENGINE_SYSTEMS_READINESS.md#s-entity-link), [Владелец программы карты, session и INIT](ENGINE_SYSTEMS_READINESS.md#s-bootstrap), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [Реестры ресурсов, precache и configstrings](ENGINE_SYSTEMS_READINESS.md#s-resources), [Серверный кадр и планировщик GAME](ENGINE_SYSTEMS_READINESS.md#s-server), [Клиент ENGINE · подключение и смена состояния](ENGINE_SYSTEMS_READINESS.md#s-client), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [Серверные snapshots и передача состояния](ENGINE_SYSTEMS_READINESS.md#s-snapshot), [Цели, компас, подсказки и HUD](ENGINE_SYSTEMS_READINESS.md#s-hud), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [DObj · скелет, кости и теги](ENGINE_SYSTEMS_READINESS.md#s-dobj).

**Сверка зависимостей.** Проверены 82 системы, 201 зависимость без циклов и 167 уникальных путей исходников. Сопоставлены обе стороны очереди команд, владелец актёра и привязка узлов к графу, дерево анимаций GAME, обновление позы и регистрация событий. Отдельно проверены номера и состав сборок. Достигнутые границы не подтверждают прохождение кампании и сериализацию.

Критерии и оценки не изменились.

## 0719 · [E0721](native-game-runtime/evidence/iteration-0719/README.md)

Сценарии десанта в двух режимах VM, передача цели при повторном занятии слота бойца и состояние MG42 при подготовке графа. Пользователь подтвердил выход на десантирование в E0721. Оценки сохранены.

Затронуты в технической работе — [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [Стационарное оружие и турели](ENGINE_SYSTEMS_READINESS.md#s-turret), [Транспорт · VehicleNode, движение и события](ENGINE_SYSTEMS_READINESS.md#s-vehicles), [Здоровье, урон и события попадания](ENGINE_SYSTEMS_READINESS.md#s-damage), [PathNodes · граф, видимость и связи](ENGINE_SYSTEMS_READINESS.md#s-nodes), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route).

Критерии и оценки не изменились.

## 0718 · [E0720](native-game-runtime/evidence/iteration-0718/README.md)

Исправлена остановка E0719 у укрытия 139. В Pathfinder две проверки Lite без god дошли до цели 3. После высадки бойцы ищут линию огня и стреляют. У стрелка в окне проверены 40 поз до контакта пули с бойцом другой команды. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [Группы и координация NPC](ENGINE_SYSTEMS_READINESS.md#s-squad), [PathNodes · граф, видимость и связи](ENGINE_SYSTEMS_READINESS.md#s-nodes), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [NPC · атака, стрельба и укрытия](ENGINE_SYSTEMS_READINESS.md#s-npc-combat), [Выбор противника и оценка угроз](ENGINE_SYSTEMS_READINESS.md#s-threat), [Восприятие · глаза, сектор и видимость](ENGINE_SYSTEMS_READINESS.md#s-vision), [ENGINE · point sight и кеш видимости](ENGINE_SYSTEMS_READINESS.md#s-sight-query), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [DObj · скелет, кости и теги](ENGINE_SYSTEMS_READINESS.md#s-dobj), [Взгляд, поворот корпуса и ориентация](ENGINE_SYSTEMS_READINESS.md#s-look), [Здоровье, урон и события попадания](ENGINE_SYSTEMS_READINESS.md#s-damage), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime), [Cvar, CFG и привязки настроек](ENGINE_SYSTEMS_READINESS.md#s-config), [Реестры ресурсов, precache и configstrings](ENGINE_SYSTEMS_READINESS.md#s-resources), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game).

**Сверка зависимостей.** Сверены 82 системы, 201 зависимость без циклов и 167 путей исходников. Исправлена остановка E0719 у укрытия 139. В Pathfinder две проверки Lite без god дошли до цели 3. После высадки бойцы ищут линию огня и стреляют. У стрелка в окне проверены 40 поз до контакта пули с бойцом другой команды.

Критерии и оценки не изменились.

## 0717 · [E0719](native-game-runtime/evidence/iteration-0717/README.md)

После высадки бойцы расходятся, меняют противника и сохраняют точку в строю при движении к укрытию. В прогоне 440 появился стрелок у окна. В двух запусках Lite без god проверены установка маяка и начало цели 3. Сокращено время подготовки предметов. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [Группы и координация NPC](ENGINE_SYSTEMS_READINESS.md#s-squad), [PathNodes · граф, видимость и связи](ENGINE_SYSTEMS_READINESS.md#s-nodes), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [NPC · атака, стрельба и укрытия](ENGINE_SYSTEMS_READINESS.md#s-npc-combat), [Выбор противника и оценка угроз](ENGINE_SYSTEMS_READINESS.md#s-threat), [Восприятие · глаза, сектор и видимость](ENGINE_SYSTEMS_READINESS.md#s-vision), [ENGINE · point sight и кеш видимости](ENGINE_SYSTEMS_READINESS.md#s-sight-query), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [DObj · скелет, кости и теги](ENGINE_SYSTEMS_READINESS.md#s-dobj), [Взгляд, поворот корпуса и ориентация](ENGINE_SYSTEMS_READINESS.md#s-look), [Здоровье, урон и события попадания](ENGINE_SYSTEMS_READINESS.md#s-damage), [Смерть, удаление и повторная выдача Actor](ENGINE_SYSTEMS_READINESS.md#s-retire), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime), [Инвентарь, боезапас и предметы](ENGINE_SYSTEMS_READINESS.md#s-inventory), [Cvar, CFG и привязки настроек](ENGINE_SYSTEMS_READINESS.md#s-config), [Реестры ресурсов, precache и configstrings](ENGINE_SYSTEMS_READINESS.md#s-resources), [Владелец программы карты, session и INIT](ENGINE_SYSTEMS_READINESS.md#s-bootstrap), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game).

**Сверка зависимостей.** Сверены 82 системы, 201 зависимость без циклов и 167 путей исходников. В двух прогонах Lite проверены действия до цели 3 без бессмертия. В диагностическом запуске 440 подтверждены движение при контакте и одновременное обновление строя и укрытия. Следующий отказ связан с видимостью выбранного противника у окна.

Критерии и оценки не изменились.

## 0716 · [E0718](native-game-runtime/evidence/iteration-0716/README.md)

После маяка у трёх новых противников подтверждены разные цели и движение к укрытиям. Обновлены выбор цели до и после INIT, расчёт пути, остановка при встречном движении и чтение позы перед гибелью. Два запуска Lite прошли до активации цели 3 со стрельбой и с гранатой. Полное прохождение не подтверждено. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [Группы и координация NPC](ENGINE_SYSTEMS_READINESS.md#s-squad), [PathNodes · граф, видимость и связи](ENGINE_SYSTEMS_READINESS.md#s-nodes), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [NPC · атака, стрельба и укрытия](ENGINE_SYSTEMS_READINESS.md#s-npc-combat), [Выбор противника и оценка угроз](ENGINE_SYSTEMS_READINESS.md#s-threat), [Восприятие · глаза, сектор и видимость](ENGINE_SYSTEMS_READINESS.md#s-vision), [ENGINE · point sight и кеш видимости](ENGINE_SYSTEMS_READINESS.md#s-sight-query), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [DObj · скелет, кости и теги](ENGINE_SYSTEMS_READINESS.md#s-dobj), [Взгляд, поворот корпуса и ориентация](ENGINE_SYSTEMS_READINESS.md#s-look), [Здоровье, урон и события попадания](ENGINE_SYSTEMS_READINESS.md#s-damage), [Смерть, удаление и повторная выдача Actor](ENGINE_SYSTEMS_READINESS.md#s-retire), [FX, частицы и привязанные эффекты](ENGINE_SYSTEMS_READINESS.md#s-fx), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game).

**Сверка зависимостей.** Сверены 82 системы, 201 зависимость без циклов и 167 путей исходников. Проверены два запуска Lite до цели 3 и движение трёх противников в диагностическом проходе. Отдельно учтён прерванный 423. Взаимные контакты, дверь и сохранения остаются незавершёнными.

Критерии и оценки не изменились.

## 0715 · [E0717](native-game-runtime/evidence/iteration-0715/README.md)

После включения маяка четверо десантников получили разные цели рядом с игроком. Двое обошли друг друга. Первый противник проверил четырёх союзников. Вторая точка появления вызвала проверку видимости до INIT. Вышел архив E0717 Lite. Оценки сохранены.

Затронуты в технической работе — [Группы и координация NPC](ENGINE_SYSTEMS_READINESS.md#s-squad), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [PathNodes · граф, видимость и связи](ENGINE_SYSTEMS_READINESS.md#s-nodes), [Восприятие · глаза, сектор и видимость](ENGINE_SYSTEMS_READINESS.md#s-vision), [ENGINE · point sight и кеш видимости](ENGINE_SYSTEMS_READINESS.md#s-sight-query), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [Триггеры, области и активация](ENGINE_SYSTEMS_READINESS.md#s-trigger), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime), [Транспорт · VehicleNode, движение и события](ENGINE_SYSTEMS_READINESS.md#s-vehicles), [FX, частицы и привязанные эффекты](ENGINE_SYSTEMS_READINESS.md#s-fx), [Крепления, модели оружия и связи по тегам](ENGINE_SYSTEMS_READINESS.md#s-attachments), [DObj · скелет, кости и теги](ENGINE_SYSTEMS_READINESS.md#s-dobj), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [Смерть, удаление и повторная выдача Actor](ENGINE_SYSTEMS_READINESS.md#s-retire).

**Сверка зависимостей.** Сверены 82 системы, 201 зависимость без циклов и 167 путей исходников. Пройдены две проверки с одной версией комплекта Lite. Сверены четыре бинарных файла. Достигнута проверка выбора цели второго противника после маяка. Переход на следующую карту не проверен.

Критерии и оценки не изменились.

## 0714 · [E0716](native-game-runtime/evidence/iteration-0714/README.md)

После взрыва завершена передача тела часового. В Pathfinder две командные зоны сработали по касанию. Боец отсоединился с активной анимацией. Следующая остановка на setgoalentity игрока в строке 1009. Оценки сохранены.

Затронуты в технической работе — [Триггеры, области и активация](ENGINE_SYSTEMS_READINESS.md#s-trigger), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [CM и SV · формы, маски и трассировка](ENGINE_SYSTEMS_READINESS.md#s-collision), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime), [Связи сущностей · linkto, unlink и обход дочерних объектов](ENGINE_SYSTEMS_READINESS.md#s-entity-link), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [Крепления, модели оружия и связи по тегам](ENGINE_SYSTEMS_READINESS.md#s-attachments), [Смерть, удаление и повторная выдача Actor](ENGINE_SYSTEMS_READINESS.md#s-retire), [NPC · атака, стрельба и укрытия](ENGINE_SYSTEMS_READINESS.md#s-npc-combat), [Взгляд, поворот корпуса и ориентация](ENGINE_SYSTEMS_READINESS.md#s-look), [Здоровье, урон и события попадания](ENGINE_SYSTEMS_READINESS.md#s-damage), [Гранаты, полёт, прогноз и подбор](ENGINE_SYSTEMS_READINESS.md#s-grenades).

**Сверка зависимостей.** Сверены 82 системы, 201 зависимость без циклов и 167 путей исходников. В семи запусках Pathfinder проверены модули 86/61, передача тела и командные зоны. В 375 пройден вызов unlink на строке 972, выбор позиции союзника на строке 1009 пока блокирует кадр.

Критерии и оценки не изменились.

## 0713 · [E0715](native-game-runtime/evidence/iteration-0713/README.md)

В Pathfinder два прохода Lite до маяка начались с разных атак на часового. Исправлены бросок гранаты, урон от взрыва и переход от бега к гибели. В 365 после установки маяка первый десантник снизился до высоты 107,4. Оценки сохранены.

Затронуты в технической работе — [Гранаты, полёт, прогноз и подбор](ENGINE_SYSTEMS_READINESS.md#s-grenades), [Здоровье, урон и события попадания](ENGINE_SYSTEMS_READINESS.md#s-damage), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [Оружие · определения, режимы и выбор](ENGINE_SYSTEMS_READINESS.md#s-weapon), [Баллистика, bullet trace и попадания](ENGINE_SYSTEMS_READINESS.md#s-ballistics), [Транспорт · VehicleNode, движение и события](ENGINE_SYSTEMS_READINESS.md#s-vehicles), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [CM и SV · формы, маски и трассировка](ENGINE_SYSTEMS_READINESS.md#s-collision), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime).

**Сверка зависимостей.** Сверены 82 системы, 201 зависимость без циклов и 167 путей исходников. В 26 запусках Pathfinder проверены GAME 86 и CGAME 61. Модули в 366m и 367m совпали с архивом Lite. В 365 подтверждена остановка до точной проверки касания командной зоны. Завершение высадки, передача тела после взрыва и восстановление VM остаются открытыми.

Критерии и оценки не изменились.

## 0712 · [E0714](native-game-runtime/evidence/iteration-0712/README.md)

Проверены мимика после ранения, учёт переданных тел и чтение положения оружия при смене боевого потока. В 339 игрок прошёл бункер и установил маяк. Опубликован E0714 Lite для Windows x86. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Здоровье, урон и события попадания](ENGINE_SYSTEMS_READINESS.md#s-damage), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime).

**Сверка зависимостей.** Сверены 82 системы, 201 зависимость без циклов и 167 путей исходников. На шести прямых запусках Pathfinder проверены GAME 86 и CGAME 61. Четыре бинарных файла Lite совпали с запуском 340m. Подтверждены реакция на ранение и бой у бункера. Точное совпадение тактов исходных отказов не доказано. В 339 осталась остановка на получателе потока после маяка. Сохранение VM и прохождение всей миссии остаются открытыми.

Критерии и оценки не изменились.

## 0711 · [E0713](native-game-runtime/evidence/iteration-0711/README.md)

Самолёт получил animdone. После установки маяка и начала десантирования сценарий создал бойца с углами точки появления. Следующая остановка на запуске потока у нового получателя. Оценки сохранены.

Затронуты в технической работе — [Транспорт · VehicleNode, движение и события](ENGINE_SYSTEMS_READINESS.md#s-vehicles), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime).

Критерии и оценки не изменились.

## 0710 · [E0712](native-game-runtime/evidence/iteration-0710/README.md)

Проверены смерть и ранение часового с возвратом к бою, проезд грузовиков и установка маяка. После вызова автосохранения остановка на анимации самолёта. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Триггеры, области и активация](ENGINE_SYSTEMS_READINESS.md#s-trigger), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [Транспорт · VehicleNode, движение и события](ENGINE_SYSTEMS_READINESS.md#s-vehicles), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime).

**Сверка зависимостей.** Сверены 82 системы, 201 зависимость без циклов и 167 путей исходников. На 20 прямых запусках Pathfinder проверены GAME 86 и CGAME 61, две версии ENGINE и CGAME, одна UI. Все четыре файла 322m совпадают с ZIP. Проверены контакт транспорта с зоной, время жизни script_origin и возврат из реакции на ранение. Анимация машины, сериализация VM и прохождение всей миссии остаются открытыми.

Критерии и оценки не изменились.

## 0709 · [E0711](native-game-runtime/evidence/iteration-0709/README.md)

Убраны остановки при удалении водителя и грузовика, смене хвата и замене цели в движении. Проверены раннее попадание в голову, переход к бункеру и стрельба из укрытий. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Триггеры, области и активация](ENGINE_SYSTEMS_READINESS.md#s-trigger), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0708 · [E0710](native-game-runtime/evidence/iteration-0708/README.md)

Разобраны пять запусков у дерева. Проверены раннее попадание в голову, четыре удара и обмен оружия. На отдельной сборке машина с водителем дошла до конца пути. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Триггеры, области и активация](ENGINE_SYSTEMS_READINESS.md#s-trigger), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0707 · [E0709](native-game-runtime/evidence/iteration-0707/README.md)

После боя в бункере сработали start_wave и цепочка 100. Игрок дошёл до маяка и вызвал trigger_use. В fast_truck отсутствует объект транспорта. Проверка связей навигации ускорена. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Триггеры, области и активация](ENGINE_SYSTEMS_READINESS.md#s-trigger), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0706 · [E0708](native-game-runtime/evidence/iteration-0706/README.md)

Контроллер принимает команды лица и перехода на бег в фазе сценарных событий. Устранены неверная форма запроса видимости и отказ чтения команды погибшего актёра. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Триггеры, области и активация](ENGINE_SYSTEMS_READINESS.md#s-trigger), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0705 · [E0707](native-game-runtime/evidence/iteration-0705/README.md)

Пули игрока активируют объём у стола. Подтверждены смена шахматной анимации на fight, выход охранника в бой и поражение игрока гранатой. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Триггеры, области и активация](ENGINE_SYSTEMS_READINESS.md#s-trigger), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0704 · [E0706](native-game-runtime/evidence/iteration-0704/README.md)

В прямом запуске Pathfinder игрок убил часового и обоих охранников, пережил взрыв, взял аптечку и активировал start_wave. Оригинальный enemy_waves не нашёл trigger_friendlychain по script_chain. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [Звук · S_RegisterSound, алиасы и декодирование](ENGINE_SYSTEMS_READINESS.md#s-sound).

Критерии и оценки не изменились.

## 0703 · [E0705](native-game-runtime/evidence/iteration-0703/README.md)

В бункере сценарный охранник погиб за шахматами. Второй остался в бою и в route192 тоже получил смертельное попадание. Разбор его анимации прерван в phase6. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0702 · [E0704](native-game-runtime/evidence/iteration-0702/README.md)

Pathfinder. После подбора снаряжения игрок смертельно ранил 537 до выхода из сценки. Следующий кадр отклонил смену состояния. Интегрированы обход соседа и проверка союзника. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0701 · [E0703](native-game-runtime/evidence/iteration-0701/README.md)

В бункере на Pathfinder оба часовых открыли огонь. Выстрел 537 прошёл проверку модели 536 во время обработки GSC. Остаётся обход соседа. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0700 · [E0702](native-game-runtime/evidence/iteration-0700/README.md)

Оба часовых в бункере вышли из сцены с шахматами и выбрали игрока целью. GAME применяет сохранённые координаты без назначения фиктивного узла. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

**Сверка зависимостей.** Проверены 82 системы, 201 зависимость без циклов и 167 путей исходников. Девять прямых запусков Pathfinder используют GAME 86 и CGAME 61. Модули GAME и CGAME в ручной и наблюдаемой сборках совпали. В ENGINE для проверки ручной сборки отключены автоматические снимки. Передача позиции GSC, выбор пути и проверка контактов не подтверждают полное прохождение.

Критерии и оценки не изменились.

## 0699 · [E0701](native-game-runtime/evidence/iteration-0699/README.md)

Видна модель после смертельного попадания. Игрок подобрал вещмешок и вошёл в бункер. Оба часовых начали реагировать, один сменил позу, второй остановился при выходе из сценарной анимации. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0698 · [E0700](native-game-runtime/evidence/iteration-0698/README.md)

В Pathfinder боец начал animscripts/death, изменил коллизию и вышел из команды. Игрок дошёл до диалога часовых. Проверена остановка из-за независимой мимики. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0697 · [E0699](native-game-runtime/evidence/iteration-0697/README.md)

В Pathfinder подтверждены попадания по скелету, урон по зонам и продолжение GSC после смертельного попадания. Переход контроллера к состоянию 6 остаётся открытым. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0696 · [E0698](native-game-runtime/evidence/iteration-0696/README.md)

Боец 178 дошёл до укрытия 153, возобновил стрельбу и смертельно ранил игрока. Проверен переход к команде открытия экрана смерти. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0695 · [E0697](native-game-runtime/evidence/iteration-0695/README.md)

В Pathfinder боец 178 выбрал укрытие 153, дважды подтвердил выбор и дошёл до остановки. Добавлена передача узла в GSC. В последующих прогонах повторный вход в эту ветвь на карте ещё не получен. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0694 · [E0696](native-game-runtime/evidence/iteration-0694/README.md)

На Pathfinder противник прошёл прерывание перезарядки, продолжил бой и выбрал бросок гранаты. На 63 350 мс проверка игрового мира отклонила гранату. Переход в укрытие проверен отдельно. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0693 · [E0695](native-game-runtime/evidence/iteration-0693/README.md)

На Pathfinder противник дошёл до запасного поиска, сменил позицию и снова получил линию огня. При выборе пригодного укрытия во время interruptPoint остаётся отказ. Прохождение дальше не подтверждено. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0692 · [E0694](native-game-runtime/evidence/iteration-0692/README.md)

Противник в Pathfinder выбрал боковое смещение при перекрытой линии огня. Через 650 мс линия огня открылась. Поиск пути к укрытию из GSC прошёл проверку на восьми запросах. Занятие укрытия ещё не подтверждено. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0691 · [E0693](native-game-runtime/evidence/iteration-0691/README.md)

В Pathfinder противник выбирает направление после остановки, продолжает путь по GSC и перестраивает маршрут у стены. В одном прогоне зафиксированы 52 выстрела и четыре попадания. Смертельный урон ещё останавливает игру. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [Звук · S_RegisterSound, алиасы и декодирование](ENGINE_SYSTEMS_READINESS.md#s-sound).

Критерии и оценки не изменились.

## 0690 · [E0692](native-game-runtime/evidence/iteration-0690/README.md)

В ранней встрече Pathfinder противник ложится, поворачивает, встаёт на колено и повторяет выстрелы. Возврат из прерванного перехода дошёл до действия 202. Поиск цели и поворот после остановки ещё открыты. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [Клиентская поза и синхронизация анимации](ENGINE_SYSTEMS_READINESS.md#s-pose-client), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [Звук · S_RegisterSound, алиасы и декодирование](ENGINE_SYSTEMS_READINESS.md#s-sound).

**Сверка зависимостей.** Проверены 82 системы, 201 зависимость без циклов и 167 уникальных путей исходников. Проверены единый профиль позы GAME, CGAME и ENGINE, состояние уведомлений на смене позы и передача пути реплики через разборщик команд. Прямой запуск Pathfinder с профилем 86/61 не подтверждает полную цепочку кампании.

Критерии и оценки не изменились.

## 0689 · [E0691](native-game-runtime/evidence/iteration-0689/README.md)

В Pathfinder подтверждены выстрел из kar98k, нелетальное попадание в игрока, продолжение трассы и работа отдельного потока lookAtTarget. Встреча ещё не завершена. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0688 · [E0690](native-game-runtime/evidence/iteration-0688/README.md)

Противник сохраняет выбранного игрока во время смены цели GSC, следует к узлу при краткой потере видимости и рассчитывает выстрел из оружия на ходу. На Pathfinder луч достиг игрока. В этом проходе повреждение и событие выстрела ещё не переданы. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0687 · [E0689](native-game-runtime/evidence/iteration-0687/README.md)

Противник на Pathfinder применил шесть весов прицела к текущему XAnim, перешёл из боевой стойки на бег и получил от ShootRunningVolley команду shoot с целью-игроком. Выстрел пока не выполнен. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0686 · [E0688](native-game-runtime/evidence/iteration-0686/README.md)

На Pathfinder противник прошёл проверку линии огня, сменил стойку и повернулся к игроку. После SetAnimKnob получена команда SetAimAnims с шестью узлами. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0685 · [E0687](native-game-runtime/evidence/iteration-0685/README.md)

После обнаружения игрока состояние 4 передало управление состоянию 2. Сохранены потоки, запущенные до возврата combat::main. Проверка выстрела дошла до запроса tag_flash. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0684 · [E0686](native-game-runtime/evidence/iteration-0684/README.md)

Противник завершил первую пробежку, принял следующий setgoalnode и выбрал видимого игрока. Реакция после обнаружения ещё открыта. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0683 · [E0685](native-game-runtime/evidence/iteration-0683/README.md)

После поворота NPC прошёл путь из семи точек, сменил бег на шаг и физически достиг узла. Завершение пути ещё открыто. Оценки сохранены.

Затронуты в технической работе — [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0682 · [E0684](native-game-runtime/evidence/iteration-0682/README.md)

GAME сохранила активный MAIN при повторном setgoalnode. На 190 тактах бега среднее GAME снизилось с 375,05 до 174,82 мс. Оценки сохранены.

Затронуты в технической работе — [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0681 · [E0683](native-game-runtime/evidence/iteration-0681/README.md)

GAME 86 принимает команды действующего потока бега после wait, читает GetEye между шагами анимации и передаёт последующие позы в CGAME. В 34700 мс новое назначение № 3 потеряло связь с графом. Оценки сохранены.

Затронуты в технической работе — [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0680 · [E0682](native-game-runtime/evidence/iteration-0680/README.md)

Для GAME 86 исправлены время и источник GetEye. В Pathfinder обычный run::main получил позу головы, применил четыре направления и зарегистрировал переход. Следующий вызов после wait остановлен в 24950 мс. Оценки сохранены.

Затронуты в технической работе — [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

**Сверка зависимостей.** Проверено 82 системы, 201 связь без циклов, 167 доступных исходных путей. Зависимости scripted от VM, XAnim, DObj, узлов, Sentient и уведомлений подтверждены переходом к бегу. Выбор ABI 86/61 требует набора campaign. Проверки этой пары не переносятся на Training 77/59.

Критерии и оценки не изменились.

## 0679 · [E0681](native-game-runtime/evidence/iteration-0679/README.md)

GAME 86 и CGAME 61 собираются с --campaign. В Pathfinder отрисовщик принял тело и оружие. После поворота актёр построил путь и вошёл в штатный run::main. Оценки сохранены.

Затронуты в технической работе — [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0678 · [E0680](native-game-runtime/evidence/iteration-0678/README.md)

В сборке 86/61 клиент принял позу 178, сервер сменил клипы 914, 913, 912. После возврата в 4 остановка в 24800 мс. Оценки сохранены.

Затронуты в технической работе — [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0677 · [E0679](native-game-runtime/evidence/iteration-0677/README.md)

Проверка поставщика анимации Actor в Session для карт без турельного профиля. Оценки сохранены.

Затронуты в технической работе — [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0676 · [E0678](native-game-runtime/evidence/iteration-0676/README.md)

Добавлены 20 клипов в каталог передачи поз. Активация тела 178 не подтверждена. Оценки сохранены.

Затронуты в технической работе — [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Серверные snapshots и передача состояния](ENGINE_SYSTEMS_READINESS.md#s-snapshot), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0675 · [E0677](native-game-runtime/evidence/iteration-0675/README.md)

Чтение origin использует опубликованный граф карты без зависимости от учебных целей. Проверены координаты шахмат и отсутствие позы актёра 178. Оценки сохранены.

Затронуты в технической работе — [PathNodes · граф, видимость и связи](ENGINE_SYSTEMS_READINESS.md#s-nodes), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Серверные snapshots и передача состояния](ENGINE_SYSTEMS_READINESS.md#s-snapshot).

Критерии и оценки не изменились.

## 0674 · [E0676](native-game-runtime/evidence/iteration-0674/README.md)

В GAME выделена публикация строк XAnim. На отдельной сборке 85/61 получена сумка и открыта цель 2 Pathfinder. Оценки сохранены.

Затронуты в технической работе — [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [Диалоги, голос и sounddone](ENGINE_SYSTEMS_READINESS.md#s-dialogue).

Критерии и оценки не изменились.

## 0673 · [E0675](native-game-runtime/evidence/iteration-0673/README.md)

GAME готовит лицевой перезапуск на проверенном дереве. Клипы 1615 и 1616 дали end в компоненте, часы на карте не продвинулись до времени запроса. Оценки сохранены.

Затронуты в технической работе — [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [Диалоги, голос и sounddone](ENGINE_SYSTEMS_READINESS.md#s-dialogue).

Критерии и оценки не изменились.

## 0672 · [E0674](native-game-runtime/evidence/iteration-0672/README.md)

Подключено смешанное равенство R239 в профиле Actor без турелей. На 85/61 пройдены назначение цели 1 и завершение первой реплики до отказа лицевой команды. Оценки сохранены.

Затронуты в технической работе — [GSC · значения, ссылки и массивы](ENGINE_SYSTEMS_READINESS.md#s-values), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Диалоги, голос и sounddone](ENGINE_SYSTEMS_READINESS.md#s-dialogue), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [Цели миссии и сценарное продвижение](ENGINE_SYSTEMS_READINESS.md#s-objectives), [Триггеры, области и активация](ENGINE_SYSTEMS_READINESS.md#s-trigger), [Windows, клавиатура, мышь и usercmd](ENGINE_SYSTEMS_READINESS.md#s-input), [Сохранение, загрузка и автосохранение](ENGINE_SYSTEMS_READINESS.md#s-save).

Критерии и оценки не изменились.

## 0671 · [E0673](native-game-runtime/evidence/iteration-0671/README.md)

Общий допуск повторного push 2/9 проверен в GAME. В профиле 85/61 подтверждены оба INIT и дальнейшее движение до PlayFaceThread. Оценки сохранены.

Затронуты в технической работе — [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [Диалоги, голос и sounddone](ENGINE_SYSTEMS_READINESS.md#s-dialogue), [Windows, клавиатура, мышь и usercmd](ENGINE_SYSTEMS_READINESS.md#s-input).

Критерии и оценки не изменились.

## 0670 · [E0672](native-game-runtime/evidence/iteration-0670/README.md)

R204 допускает штатное снятие связи триггера при удалении. На отдельной паре 85/61 в Pathfinder подтверждены поворот и движение до повторного animscripted. Оценки сохранены.

Затронуты в технической работе — [Триггеры, области и активация](ENGINE_SYSTEMS_READINESS.md#s-trigger), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [Игрок · состояние и управление](ENGINE_SYSTEMS_READINESS.md#s-player), [Windows, клавиатура, мышь и usercmd](ENGINE_SYSTEMS_READINESS.md#s-input), [PMove · физика игрока, стойки и лестницы](ENGINE_SYSTEMS_READINESS.md#s-pmove), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [Взгляд, поворот корпуса и ориентация](ENGINE_SYSTEMS_READINESS.md#s-look), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [Сохранение, загрузка и автосохранение](ENGINE_SYSTEMS_READINESS.md#s-save).

**Сверка зависимостей.** Проверены 82 системы, 201 зависимость без циклов и 167 уникальных путей исходников. Сохранены связи trigger с GAME, коллизиями, событиями и инвентарём. Игровые проверки 85/61 не переносятся на 77/59. Дерево src учитывает также уже зафиксированные изменения E0673 и E0674, их результаты оформлены отдельно.

Критерии и оценки не изменились.

## 0669 · [E0671](native-game-runtime/evidence/iteration-0669/README.md)

В GAME принята очистка D04 с проверкой M75. В отдельной паре 85/61 пройдены Training, все 20 реплик us_intro и посадка в Pathfinder. Движение после посадки, полная проверка микшера, сохранения и прохождение миссии открыты. Показатели сохранены.

Затронуты в технической работе — [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [Выбор противника и оценка угроз](ENGINE_SYSTEMS_READINESS.md#s-threat), [Восприятие · глаза, сектор и видимость](ENGINE_SYSTEMS_READINESS.md#s-vision), [Смерть, удаление и повторная выдача Actor](ENGINE_SYSTEMS_READINESS.md#s-retire), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [Windows, клавиатура, мышь и usercmd](ENGINE_SYSTEMS_READINESS.md#s-input), [Диалоги, голос и sounddone](ENGINE_SYSTEMS_READINESS.md#s-dialogue), [Переходы между миссиями и старт карты](ENGINE_SYSTEMS_READINESS.md#s-transition), [Кампания · состояние между уровнями и главы](ENGINE_SYSTEMS_READINESS.md#s-campaign-life), [Связанный игрок, транспорт и история взгляда](ENGINE_SYSTEMS_READINESS.md#s-player-link), [Цели миссии и сценарное продвижение](ENGINE_SYSTEMS_READINESS.md#s-objectives), [Сохранение, загрузка и автосохранение](ENGINE_SYSTEMS_READINESS.md#s-save), [FX, частицы и привязанные эффекты](ENGINE_SYSTEMS_READINESS.md#s-fx).

Критерии и оценки не изменились.

## 0668 · [E0670](native-game-runtime/evidence/iteration-0668/README.md)

Частная очистка 99 принята на проверенных исходниках GAME. В двух режимах совпали регистрации и пакеты до приёмника. Установлены границы валидности каталога. Поведение VM, нагрузка всей игры и оставшиеся исследования не подтверждены.

Затронуты в технической работе — [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [Notetrack · регистрация, доставка и продолжение](ENGINE_SYSTEMS_READINESS.md#s-notes), [Диалоги, голос и sounddone](ENGINE_SYSTEMS_READINESS.md#s-dialogue), [Смерть, удаление и повторная выдача Actor](ENGINE_SYSTEMS_READINESS.md#s-retire), [Реестры ресурсов, precache и configstrings](ENGINE_SYSTEMS_READINESS.md#s-resources).

Критерии и оценки не изменились.

## 0667 · [E0669](native-game-runtime/evidence/iteration-0667/README.md)

В отдельной GAME X86 достигнуты 11 целей Training и 20 завершений брифинга без повторного ввода. Расходятся команды, охват жестов и владельцы. M83 не принял интервал 9950 мс. По A94 дата серверной записи не установлена. Путь до Pathfinder GSC и парное равенство не подтверждены. Сборка поставки и оценки без изменений.

Затронуты в технической работе — [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [Notetrack · регистрация, доставка и продолжение](ENGINE_SYSTEMS_READINESS.md#s-notes), [Взгляд, поворот корпуса и ориентация](ENGINE_SYSTEMS_READINESS.md#s-look), [Стойки NPC, root motion и переход в prone](ENGINE_SYSTEMS_READINESS.md#s-prone), [Смерть, удаление и повторная выдача Actor](ENGINE_SYSTEMS_READINESS.md#s-retire), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [Windows, клавиатура, мышь и usercmd](ENGINE_SYSTEMS_READINESS.md#s-input), [Переходы между миссиями и старт карты](ENGINE_SYSTEMS_READINESS.md#s-transition), [Цели миссии и сценарное продвижение](ENGINE_SYSTEMS_READINESS.md#s-objectives), [Гранаты, полёт, прогноз и подбор](ENGINE_SYSTEMS_READINESS.md#s-grenades), [Диалоги, голос и sounddone](ENGINE_SYSTEMS_READINESS.md#s-dialogue), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [Оружие · определения, режимы и выбор](ENGINE_SYSTEMS_READINESS.md#s-weapon), [Инвентарь, боезапас и предметы](ENGINE_SYSTEMS_READINESS.md#s-inventory), [Интерактивные объекты и trigger_use](ENGINE_SYSTEMS_READINESS.md#s-use), [Триггеры, области и активация](ENGINE_SYSTEMS_READINESS.md#s-trigger), [Кампания · состояние между уровнями и главы](ENGINE_SYSTEMS_READINESS.md#s-campaign-life), [Сохранение, загрузка и автосохранение](ENGINE_SYSTEMS_READINESS.md#s-save), [Серверные snapshots и передача состояния](ENGINE_SYSTEMS_READINESS.md#s-snapshot).

Критерии и оценки не изменились.

## 0666 · [E0668](native-game-runtime/evidence/iteration-0666/README.md)

Отдельная GAME X86. Подтверждены один затронутый потребитель, 59 повторно использованных объектов и ABI 77/59. Десять пакетов независимой документальной проверки связаны с 23 системами. Готовность и статусы систем не повышены.

Затронуты в технической работе — [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [Notetrack · регистрация, доставка и продолжение](ENGINE_SYSTEMS_READINESS.md#s-notes), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [CM и SV · формы, маски и трассировка](ENGINE_SYSTEMS_READINESS.md#s-collision), [Реестры ресурсов, precache и configstrings](ENGINE_SYSTEMS_READINESS.md#s-resources), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Восприятие · глаза, сектор и видимость](ENGINE_SYSTEMS_READINESS.md#s-vision), [Смерть, удаление и повторная выдача Actor](ENGINE_SYSTEMS_READINESS.md#s-retire), [GSC · разбор, компиляция и связывание](ENGINE_SYSTEMS_READINESS.md#s-compiler), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [Владелец программы карты, session и INIT](ENGINE_SYSTEMS_READINESS.md#s-bootstrap), [DObj · скелет, кости и теги](ENGINE_SYSTEMS_READINESS.md#s-dobj), [Клиентская поза и синхронизация анимации](ENGINE_SYSTEMS_READINESS.md#s-pose-client), [Взгляд, поворот корпуса и ориентация](ENGINE_SYSTEMS_READINESS.md#s-look), [Инвентарь, боезапас и предметы](ENGINE_SYSTEMS_READINESS.md#s-inventory), [Триггеры, области и активация](ENGINE_SYSTEMS_READINESS.md#s-trigger), [Переходы между миссиями и старт карты](ENGINE_SYSTEMS_READINESS.md#s-transition), [Связи сущностей · linkto, unlink и обход дочерних объектов](ENGINE_SYSTEMS_READINESS.md#s-entity-link), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime).

**Сверка зависимостей.** Игра и инструментальные проверки разделены. Выводы об индивидуальных вызовах не следуют из внешнего совпадения. Зависимости и непринятые случаи остаются открытыми.

Критерии и оценки не изменились.

## 0665 · [E0667](native-game-runtime/evidence/iteration-0665/README.md)

Один завершённый процесс с обычным GAME и ограниченной CGAME. Все 11 целей, 1549 команд до смены мира и 20 пробуждений брифинга. Повторов на следующих картах не зарегистрировано. Pathfinder без старта GSC, история прямых контактов и состояние кнопок ENGINE не подтверждены. Оценки сохранены.

Затронуты в технической работе — [Windows, клавиатура, мышь и usercmd](ENGINE_SYSTEMS_READINESS.md#s-input), [Переходы между миссиями и старт карты](ENGINE_SYSTEMS_READINESS.md#s-transition), [Цели миссии и сценарное продвижение](ENGINE_SYSTEMS_READINESS.md#s-objectives), [Гранаты, полёт, прогноз и подбор](ENGINE_SYSTEMS_READINESS.md#s-grenades), [Диалоги, голос и sounddone](ENGINE_SYSTEMS_READINESS.md#s-dialogue), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [Смерть, удаление и повторная выдача Actor](ENGINE_SYSTEMS_READINESS.md#s-retire), [Стойки NPC, root motion и переход в prone](ENGINE_SYSTEMS_READINESS.md#s-prone), [Кампания · состояние между уровнями и главы](ENGINE_SYSTEMS_READINESS.md#s-campaign-life), [Сохранение, загрузка и автосохранение](ENGINE_SYSTEMS_READINESS.md#s-save), [Серверные snapshots и передача состояния](ENGINE_SYSTEMS_READINESS.md#s-snapshot).

**Сверка зависимостей.** Прежняя интеграция E0666 и основная пара 77/59 сохранены. Устранено повторное чтение в испытательном контроллере на проверенном маршруте. Охват последующих миссий, сериализации и производительности не расширен.

Критерии и оценки не изменились.

## 0664 · [E0666](native-game-runtime/evidence/iteration-0664/README.md)

В обычной GAME заменены три чтения Session. До смены карты завершены 11 целей. Для удаления Actor впервые оценены V1 и V2 по поколению, транзакции и продолжению после освобождения, V теперь 50 при прежнем N/A. Для гранат добавлен V2 за прослеженную цепь от подбора и бросков до срабатывания и подтверждённой смены цели, V вырос с 20 до 50. Смерть во всех вариантах, другой боевой контекст и восстановление не проверены. Перенос старой очереди в брифинг и туман вместо входа GSC на Pathfinder ограничивают зачёт. P и итог без измерения не назначены.

Затронуты в технической работе — [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [Серверный кадр и планировщик GAME](ENGINE_SYSTEMS_READINESS.md#s-server), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [Стойки NPC, root motion и переход в prone](ENGINE_SYSTEMS_READINESS.md#s-prone), [Windows, клавиатура, мышь и usercmd](ENGINE_SYSTEMS_READINESS.md#s-input), [Цели миссии и сценарное продвижение](ENGINE_SYSTEMS_READINESS.md#s-objectives), [Смерть, удаление и повторная выдача Actor](ENGINE_SYSTEMS_READINESS.md#s-retire), [Звук · S_RegisterSound, алиасы и декодирование](ENGINE_SYSTEMS_READINESS.md#s-sound), [Микшер, пространственные каналы и вывод](ENGINE_SYSTEMS_READINESS.md#s-mixer), [Диалоги, голос и sounddone](ENGINE_SYSTEMS_READINESS.md#s-dialogue), [Интерактивные объекты и trigger_use](ENGINE_SYSTEMS_READINESS.md#s-use), [Оружие · определения, режимы и выбор](ENGINE_SYSTEMS_READINESS.md#s-weapon), [Инвентарь, боезапас и предметы](ENGINE_SYSTEMS_READINESS.md#s-inventory), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime), [Сохранение, загрузка и автосохранение](ENGINE_SYSTEMS_READINESS.md#s-save), [Гранаты, полёт, прогноз и подбор](ENGINE_SYSTEMS_READINESS.md#s-grenades), [Триггеры, области и активация](ENGINE_SYSTEMS_READINESS.md#s-trigger), [Переходы между миссиями и старт карты](ENGINE_SYSTEMS_READINESS.md#s-transition), [Владелец программы карты, session и INIT](ENGINE_SYSTEMS_READINESS.md#s-bootstrap), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [UI · меню, сложность и запуск миссии](ENGINE_SYSTEMS_READINESS.md#s-ui).

**Смерть, удаление и повторная выдача Actor**
- `scores` `{"F": 20, "A": 25, "I": 20, "V": null, "P": null}` → `{"F": 20, "A": 25, "I": 20, "V": 50, "P": null}`
- `gates` `{"F": "+---", "A": "+---", "I": "+---", "V": "????", "P": "????"}` → `{"F": "+---", "A": "+---", "I": "+---", "V": "++--", "P": "????"}`

**Гранаты, полёт, прогноз и подбор**
- `scores` `{"F": 50, "A": 50, "I": 20, "V": 20, "P": null}` → `{"F": 50, "A": 50, "I": 20, "V": 50, "P": null}`
- `gates` `{"F": "++--", "A": "++--", "I": "+---", "V": "+---", "P": "????"}` → `{"F": "++--", "A": "++--", "I": "+---", "V": "++--", "P": "????"}`

## 0663 · [E0665](native-game-runtime/evidence/iteration-0663/README.md)

E0665. Для семи владельцев в прямом Training закрыты интервалы раннего SOURCE и 2116 тиков GAME. Несовпадение максимумов окна и тика проверено по времени потока и QPC. Измерены 11 клиентских подач у шести владельцев. У 141 отсутствует конец 63350. Сопоставлены 26 стартов вышки и 26 медленных завершающих фаз в трёх записях, совпали 25. Привязка времени к одной команде, обычная приёмка и выигрыш остаются открытыми.

Затронуты в технической работе — [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [Серверные snapshots и передача состояния](ENGINE_SYSTEMS_READINESS.md#s-snapshot), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [CGAME · интерполяция и prediction](ENGINE_SYSTEMS_READINESS.md#s-interpolate), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [DObj · скелет, кости и теги](ENGINE_SYSTEMS_READINESS.md#s-dobj), [Notetrack · регистрация, доставка и продолжение](ENGINE_SYSTEMS_READINESS.md#s-notes), [Стойки NPC, root motion и переход в prone](ENGINE_SYSTEMS_READINESS.md#s-prone), [Клиентская поза и синхронизация анимации](ENGINE_SYSTEMS_READINESS.md#s-pose-client), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [Триггеры, области и активация](ENGINE_SYSTEMS_READINESS.md#s-trigger), [Взгляд, поворот корпуса и ориентация](ENGINE_SYSTEMS_READINESS.md#s-look).

Критерии и оценки не изменились.

## 0662 · [E0664](native-game-runtime/evidence/iteration-0662/README.md)

Pathfinder при 20 Гц. Две команды и один Pmove до визита Actor 178, четыре обращения к миру без контакта с Actor. Четыре тождественных истечения остановили проверку до чтения контактов. Следующий кадр Actor не измерен. Прямой запуск завершился прежним отказом.

Затронуты в технической работе — [PMove · физика игрока, стойки и лестницы](ENGINE_SYSTEMS_READINESS.md#s-pmove), [CM и SV · формы, маски и трассировка](ENGINE_SYSTEMS_READINESS.md#s-collision), [Игрок · состояние и управление](ENGINE_SYSTEMS_READINESS.md#s-player), [Связи сущностей · linkto, unlink и обход дочерних объектов](ENGINE_SYSTEMS_READINESS.md#s-entity-link), [Триггеры, области и активация](ENGINE_SYSTEMS_READINESS.md#s-trigger), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Восприятие · глаза, сектор и видимость](ENGINE_SYSTEMS_READINESS.md#s-vision), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [DObj · скелет, кости и теги](ENGINE_SYSTEMS_READINESS.md#s-dobj), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [Циклический звук, окружение и музыка](ENGINE_SYSTEMS_READINESS.md#s-loops), [Серверные snapshots и передача состояния](ENGINE_SYSTEMS_READINESS.md#s-snapshot), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0661 · [E0663](native-game-runtime/evidence/iteration-0661/README.md)

В обычной GAME введено чтение подтверждённого освобождения исходного владельца. На Training приняты обе выдачи, перезарядка и цель 5. Отдельно проверены поведение раннего курсора и условия реплик. Остаются другие владельцы, сохранения и окончание Training на этом дереве. Баллы сохранены.

Затронуты в технической работе — [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [Серверный кадр и планировщик GAME](ENGINE_SYSTEMS_READINESS.md#s-server), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [Стойки NPC, root motion и переход в prone](ENGINE_SYSTEMS_READINESS.md#s-prone), [Windows, клавиатура, мышь и usercmd](ENGINE_SYSTEMS_READINESS.md#s-input), [Цели миссии и сценарное продвижение](ENGINE_SYSTEMS_READINESS.md#s-objectives), [Смерть, удаление и повторная выдача Actor](ENGINE_SYSTEMS_READINESS.md#s-retire), [Звук · S_RegisterSound, алиасы и декодирование](ENGINE_SYSTEMS_READINESS.md#s-sound), [Микшер, пространственные каналы и вывод](ENGINE_SYSTEMS_READINESS.md#s-mixer), [Диалоги, голос и sounddone](ENGINE_SYSTEMS_READINESS.md#s-dialogue), [Интерактивные объекты и trigger_use](ENGINE_SYSTEMS_READINESS.md#s-use), [Оружие · определения, режимы и выбор](ENGINE_SYSTEMS_READINESS.md#s-weapon), [Инвентарь, боезапас и предметы](ENGINE_SYSTEMS_READINESS.md#s-inventory), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime), [Сохранение, загрузка и автосохранение](ENGINE_SYSTEMS_READINESS.md#s-save).

Критерии и оценки не изменились.

## 0660 · [E0662](native-game-runtime/evidence/iteration-0660/README.md)

В обычной GAME исправлен допуск ранней команды анимации. Прошли 28 вызовов, движение курсантов и полоса игрока до получения первого карабина. Сохраняется остановка в фазе 6. Отдельно установлены порядок записи весов и граница вывода о перезапуске клипов. Пройден пересмотр зависимостей без изменения баллов.

Затронуты в технической работе — [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [Серверный кадр и планировщик GAME](ENGINE_SYSTEMS_READINESS.md#s-server), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [DObj · скелет, кости и теги](ENGINE_SYSTEMS_READINESS.md#s-dobj), [Notetrack · регистрация, доставка и продолжение](ENGINE_SYSTEMS_READINESS.md#s-notes), [Стойки NPC, root motion и переход в prone](ENGINE_SYSTEMS_READINESS.md#s-prone), [Windows, клавиатура, мышь и usercmd](ENGINE_SYSTEMS_READINESS.md#s-input), [Цели миссии и сценарное продвижение](ENGINE_SYSTEMS_READINESS.md#s-objectives), [Смерть, удаление и повторная выдача Actor](ENGINE_SYSTEMS_READINESS.md#s-retire), [Клиентская поза и синхронизация анимации](ENGINE_SYSTEMS_READINESS.md#s-pose-client), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [Интерактивные объекты и trigger_use](ENGINE_SYSTEMS_READINESS.md#s-use), [Оружие · определения, режимы и выбор](ENGINE_SYSTEMS_READINESS.md#s-weapon), [Инвентарь, боезапас и предметы](ENGINE_SYSTEMS_READINESS.md#s-inventory).

**Сверка зависимостей.** Сверены 82 системы, 10 групп, две цели и 20 строк NPC. По 183 источникам проверены ссылки, зависимые критерии, веса и границы переносимости. В графе движка добавлены связи от позы клиента к интерполяции, от prone к нативным командам и планировщику. В NPC добавлена связь от локомоции к VM. Дуги движка 198→201, NPC 58→59. Оба графа без циклов. Явно учтены разные фазы MAIN из E0659 и E0649, стоимость SOURCE по E0660 и измерения ядра E0661. Баллы сохранены. Для P нет принятого бюджета ни у одной системы.

**Стойки NPC, root motion и переход в prone**
- `dependencies` `["motion", "xanim", "dobj"]` → `["motion", "xanim", "dobj", "natives", "scheduler"]`

**Клиентская поза и синхронизация анимации**
- `dependencies` `["cgame", "snapshot", "dobj"]` → `["cgame", "snapshot", "dobj", "interpolate"]`

## 0659 · [E0661](native-game-runtime/evidence/iteration-0659/README.md)

Обычная GAME использует частный путь SetWeight. Сверены входы, штатный тест, три группы компиляции, два владельца и 24 пары затрат ядра. Первое UPDATE_PRONE в двух сеансах прервано проверкой метки времени до применения веса. Бюджет тика и полный проход не подтверждены. Баллы сохранены.

Затронуты в технической работе — [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [Серверный кадр и планировщик GAME](ENGINE_SYSTEMS_READINESS.md#s-server), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [DObj · скелет, кости и теги](ENGINE_SYSTEMS_READINESS.md#s-dobj), [Notetrack · регистрация, доставка и продолжение](ENGINE_SYSTEMS_READINESS.md#s-notes), [Стойки NPC, root motion и переход в prone](ENGINE_SYSTEMS_READINESS.md#s-prone), [Windows, клавиатура, мышь и usercmd](ENGINE_SYSTEMS_READINESS.md#s-input), [Цели миссии и сценарное продвижение](ENGINE_SYSTEMS_READINESS.md#s-objectives).

Критерии и оценки не изменились.

## 0658 · [E0660](native-game-runtime/evidence/iteration-0658/README.md)

Две проверки Training. У 21 пары переходов совпали относительные времена, фазы и веса. На один внутренний SetWeight подтверждено 132 992 и 64 байта копирования. Клиенту доступны 21 и 19 начальных поз. Состав и порядок вызовов различны. Плата за ранние задачи измерена отдельно от сканирования. Доказательств ускорения в тех же условиях и совпадения экрана нет, баллы сохранены.

Затронуты в технической работе — [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [Серверный кадр и планировщик GAME](ENGINE_SYSTEMS_READINESS.md#s-server), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [DObj · скелет, кости и теги](ENGINE_SYSTEMS_READINESS.md#s-dobj), [Notetrack · регистрация, доставка и продолжение](ENGINE_SYSTEMS_READINESS.md#s-notes), [Стойки NPC, root motion и переход в prone](ENGINE_SYSTEMS_READINESS.md#s-prone), [Клиентская поза и синхронизация анимации](ENGINE_SYSTEMS_READINESS.md#s-pose-client), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [Серверные snapshots и передача состояния](ENGINE_SYSTEMS_READINESS.md#s-snapshot), [CGAME · интерполяция и prediction](ENGINE_SYSTEMS_READINESS.md#s-interpolate), [Windows, клавиатура, мышь и usercmd](ENGINE_SYSTEMS_READINESS.md#s-input), [Цели миссии и сценарное продвижение](ENGINE_SYSTEMS_READINESS.md#s-objectives), [Рендеринг · сцена и геометрия мира](ENGINE_SYSTEMS_READINESS.md#s-render).

Критерии и оценки не изменились.

## 0657 · [E0659](native-game-runtime/evidence/iteration-0657/README.md)

В прямом Pathfinder E0659 проверен результат чтения головы и сектора при INIT до первого завершённого такта, с иным положением игрока, чем в E0655. Это второй контекст жизненного цикла для V зрения. Для оригинальной команды, поворота и производительности подтверждения пока нет.

Затронуты в технической работе — [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [Серверный кадр и планировщик GAME](ENGINE_SYSTEMS_READINESS.md#s-server), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Восприятие · глаза, сектор и видимость](ENGINE_SYSTEMS_READINESS.md#s-vision), [Выбор противника и оценка угроз](ENGINE_SYSTEMS_READINESS.md#s-threat), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [Взгляд, поворот корпуса и ориентация](ENGINE_SYSTEMS_READINESS.md#s-look), [DObj · скелет, кости и теги](ENGINE_SYSTEMS_READINESS.md#s-dobj), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [Владелец программы карты, session и INIT](ENGINE_SYSTEMS_READINESS.md#s-bootstrap), [Связи сущностей · linkto, unlink и обход дочерних объектов](ENGINE_SYSTEMS_READINESS.md#s-entity-link), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [Циклический звук, окружение и музыка](ENGINE_SYSTEMS_READINESS.md#s-loops).

**Восприятие · глаза, сектор и видимость**
- `scores` `{"F": 50, "A": 50, "I": 20, "V": 50, "P": null}` → `{"F": 50, "A": 50, "I": 20, "V": 75, "P": null}`
- `gates` `{"F": "++--", "A": "++--", "I": "+---", "V": "++--", "P": "????"}` → `{"F": "++--", "A": "++--", "I": "+---", "V": "+++-", "P": "????"}`

## 0656 · [E0658](native-game-runtime/evidence/iteration-0656/README.md)

По записям Training у семи актёров прослежены появление каждой из 21 начальной фазы, парные роли 273, нарастающие фазы и подача поз. V позы клиента и интерполяции впервые получает проверяемую оценку 50 за один участок. Для второй карты и повторного запуска эквивалентной записи нет. 32 стадии наблюдались с дополнительным выводом. Быстродействие в штатной среде и видимость не оценивались.

Затронуты в технической работе — [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [Серверный кадр и планировщик GAME](ENGINE_SYSTEMS_READINESS.md#s-server), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [DObj · скелет, кости и теги](ENGINE_SYSTEMS_READINESS.md#s-dobj), [Notetrack · регистрация, доставка и продолжение](ENGINE_SYSTEMS_READINESS.md#s-notes), [Стойки NPC, root motion и переход в prone](ENGINE_SYSTEMS_READINESS.md#s-prone), [Клиентская поза и синхронизация анимации](ENGINE_SYSTEMS_READINESS.md#s-pose-client), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [Серверные snapshots и передача состояния](ENGINE_SYSTEMS_READINESS.md#s-snapshot), [CGAME · интерполяция и prediction](ENGINE_SYSTEMS_READINESS.md#s-interpolate), [Windows, клавиатура, мышь и usercmd](ENGINE_SYSTEMS_READINESS.md#s-input), [Цели миссии и сценарное продвижение](ENGINE_SYSTEMS_READINESS.md#s-objectives), [Рендеринг · сцена и геометрия мира](ENGINE_SYSTEMS_READINESS.md#s-render).

**CGAME · интерполяция и prediction**
- `scores` `{"F": 20, "A": 25, "I": null, "V": null, "P": null}` → `{"F": 20, "A": 25, "I": null, "V": 50, "P": null}`
- `gates` `{"F": "+---", "A": "+---", "I": "+???", "V": "+???", "P": "????"}` → `{"F": "+---", "A": "+---", "I": "+???", "V": "++--", "P": "????"}`

**Клиентская поза и синхронизация анимации**
- `scores` `{"F": 20, "A": 25, "I": 20, "V": null, "P": null}` → `{"F": 20, "A": 25, "I": 20, "V": 50, "P": null}`
- `gates` `{"F": "+---", "A": "+---", "I": "+---", "V": "+???", "P": "????"}` → `{"F": "+---", "A": "+---", "I": "+---", "V": "++--", "P": "????"}`

## 0655 · [E0657](native-game-runtime/evidence/iteration-0655/README.md)

В Training по 17 последовательных публикаций 273 после 30 публикаций 229 у каждого из семи курсантов. Связаны серверный вызов, пробуждение в VM, обе фазы стоп и выход в снимок. V стоек 20 → 50 за прослеженную серверную цепочку. Переполнение A28C оставляет отображение открытым. Результат не устанавливает ускорение.

Затронуты в технической работе — [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [Серверный кадр и планировщик GAME](ENGINE_SYSTEMS_READINESS.md#s-server), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [DObj · скелет, кости и теги](ENGINE_SYSTEMS_READINESS.md#s-dobj), [Notetrack · регистрация, доставка и продолжение](ENGINE_SYSTEMS_READINESS.md#s-notes), [Стойки NPC, root motion и переход в prone](ENGINE_SYSTEMS_READINESS.md#s-prone), [Клиентская поза и синхронизация анимации](ENGINE_SYSTEMS_READINESS.md#s-pose-client), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [Серверные snapshots и передача состояния](ENGINE_SYSTEMS_READINESS.md#s-snapshot), [CGAME · интерполяция и prediction](ENGINE_SYSTEMS_READINESS.md#s-interpolate), [Windows, клавиатура, мышь и usercmd](ENGINE_SYSTEMS_READINESS.md#s-input), [Цели миссии и сценарное продвижение](ENGINE_SYSTEMS_READINESS.md#s-objectives).

**Стойки NPC, root motion и переход в prone**
- `scores` `{"F": 20, "A": 25, "I": 20, "V": 20, "P": null}` → `{"F": 20, "A": 25, "I": 20, "V": 50, "P": null}`
- `gates` `{"F": "+---", "A": "+---", "I": "+---", "V": "+---", "P": "????"}` → `{"F": "+---", "A": "+---", "I": "+---", "V": "++--", "P": "????"}`

## 0654 · [E0656](native-game-runtime/evidence/iteration-0654/README.md)

При INIT в 1150 мс есть настоящий проход Entity с истёкшим сроком, но обработчик 2 не вызван. На 1200 мс игрок уже в другой точке. В V настроек отмечен первый результат за зарегистрированные и прочитанные значения в игре. Для полного балла недостаточно данных о записи и повторных входах, V остаётся N/A. Движение связано с кэшами гравитации и листвы. Оценки Think и производительности сохранены.

Затронуты в технической работе — [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [Игрок · состояние и управление](ENGINE_SYSTEMS_READINESS.md#s-player), [Восприятие · глаза, сектор и видимость](ENGINE_SYSTEMS_READINESS.md#s-vision), [Cvar, CFG и привязки настроек](ENGINE_SYSTEMS_READINESS.md#s-config), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [Взгляд, поворот корпуса и ориентация](ENGINE_SYSTEMS_READINESS.md#s-look), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [DObj · скелет, кости и теги](ENGINE_SYSTEMS_READINESS.md#s-dobj), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [Циклический звук, окружение и музыка](ENGINE_SYSTEMS_READINESS.md#s-loops), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [Серверный кадр и планировщик GAME](ENGINE_SYSTEMS_READINESS.md#s-server).

**Cvar, CFG и привязки настроек**
- `gates` `{"F": "++--", "A": "+---", "I": "+???", "V": "????", "P": "????"}` → `{"F": "++--", "A": "+---", "I": "+???", "V": "+???", "P": "????"}`

**Передвижение и физика NPC**
- `dependencies` `["state", "route", "collision", "surface", "sentient", "player"]` → `["state", "route", "collision", "surface", "sentient", "player", "config"]`

## 0653 · [E0655](native-game-runtime/evidence/iteration-0653/README.md)

V DObj вырос с 50 до 75 (+25 п.п.). После смены состава у 536 и 537 в E0631 тот же контракт положения головы подтверждён на размещённом 178 при первой загрузке шести моделей до активных листьев. Сектор исключил луч, состояние не публиковалось. Для Think добавлены связи с конфигурацией g_ai и поколением сущности. Реальный вызов, голос внутри чистого микшера, смена карты и стоимость остаются открыты.

Затронуты в технической работе — [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Cvar, CFG и привязки настроек](ENGINE_SYSTEMS_READINESS.md#s-config), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Восприятие · глаза, сектор и видимость](ENGINE_SYSTEMS_READINESS.md#s-vision), [ENGINE · point sight и кеш видимости](ENGINE_SYSTEMS_READINESS.md#s-sight-query), [Выбор противника и оценка угроз](ENGINE_SYSTEMS_READINESS.md#s-threat), [DObj · скелет, кости и теги](ENGINE_SYSTEMS_READINESS.md#s-dobj), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [Циклический звук, окружение и музыка](ENGINE_SYSTEMS_READINESS.md#s-loops), [Микшер, пространственные каналы и вывод](ENGINE_SYSTEMS_READINESS.md#s-mixer), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [Серверный кадр и планировщик GAME](ENGINE_SYSTEMS_READINESS.md#s-server).

**NPC AI · Think и порядок обработки**
- `dependencies` `["actor", "server", "scheduler"]` → `["actor", "server", "scheduler", "config", "entity-lifetime"]`

**DObj · скелет, кости и теги**
- `scores` `{"F": 50, "A": 50, "I": 20, "V": 50, "P": null}` → `{"F": 50, "A": 50, "I": 20, "V": 75, "P": null}`
- `gates` `{"F": "++--", "A": "++--", "I": "+---", "V": "++--", "P": "????"}` → `{"F": "++--", "A": "++--", "I": "+---", "V": "+++-", "P": "????"}`

## 0652 · [E0654](native-game-runtime/evidence/iteration-0652/README.md)

При актуальном кадре карты и завершённой жизни игрока подтверждено чтение BIP01 HEAD с холодной загрузкой скелета до первого клипа. Оба режима совпали на 128 случаях. Локальный результат не записывается в Actor. Для прав на Think, полной композиции, интеграции и затрат группы нужны другие данные. Добавлена непосредственная зависимость зрения от игрока.

Затронуты в технической работе — [Восприятие · глаза, сектор и видимость](ENGINE_SYSTEMS_READINESS.md#s-vision), [ENGINE · point sight и кеш видимости](ENGINE_SYSTEMS_READINESS.md#s-sight-query), [Выбор противника и оценка угроз](ENGINE_SYSTEMS_READINESS.md#s-threat), [DObj · скелет, кости и теги](ENGINE_SYSTEMS_READINESS.md#s-dobj), [XModel · загрузка и состав моделей](ENGINE_SYSTEMS_READINESS.md#s-xmodel), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [Игрок · состояние и управление](ENGINE_SYSTEMS_READINESS.md#s-player), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think).

**Восприятие · глаза, сектор и видимость**
- `dependencies` `["sentient", "sight-query", "dobj"]` → `["sentient", "sight-query", "dobj", "player"]`

## 0651 · [E0653](native-game-runtime/evidence/iteration-0651/README.md)

На первом кадре Pathfinder подтверждён запрос данных глаза без подходящей опубликованной модели. При возврате 4 измерены позиции тех же четырёх участников. Ранее неудавшаяся остановка голоса 178 прошла после 132 обновлений и 127 повторных пересечений в микшере. Случай относится к тому же игровому участку в отдельной сборке. Полнота, второй контекст, штатная интеграция и производительность не подтверждены.

Затронуты в технической работе — [Восприятие · глаза, сектор и видимость](ENGINE_SYSTEMS_READINESS.md#s-vision), [DObj · скелет, кости и теги](ENGINE_SYSTEMS_READINESS.md#s-dobj), [Выбор противника и оценка угроз](ENGINE_SYSTEMS_READINESS.md#s-threat), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route), [Игрок · состояние и управление](ENGINE_SYSTEMS_READINESS.md#s-player), [Циклический звук, окружение и музыка](ENGINE_SYSTEMS_READINESS.md#s-loops), [Микшер, пространственные каналы и вывод](ENGINE_SYSTEMS_READINESS.md#s-mixer), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [Серверный кадр и планировщик GAME](ENGINE_SYSTEMS_READINESS.md#s-server).

Критерии и оценки не изменились.

## 0650 · [E0652](native-game-runtime/evidence/iteration-0650/README.md)

В E0652 исходный обход и отдельный C-компонент совпали до первого ближнего взаимодействия или конечного ответа 53500. Установлены прямые зависимости от восприятия, Sentient и игрока. Нет переноса обработки всех пар, действительного владения, штатной интеграции, игрового или производительного подтверждения. Баллы сохранены.

Затронуты в технической работе — [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [Игрок · состояние и управление](ENGINE_SYSTEMS_READINESS.md#s-player), [Выбор противника и оценка угроз](ENGINE_SYSTEMS_READINESS.md#s-threat), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route), [Восприятие · глаза, сектор и видимость](ENGINE_SYSTEMS_READINESS.md#s-vision).

**Сверка зависимостей.** Проверены 82 системы, 10 групп, две цели и 20 записей NPC. Добавлены зависимости state от threat и motion от sentient и player. В NPC добавлены ai-state от perception и locomotion от actor-sentient. Связей в движке 191→194, в NPC 56→58. Сверены исходные доказательства, внешние критические зависимости, веса и оценки. Оборванных ссылок и циклов нет. Следующий плановый пересмотр на /0660.

**NPC AI · стек состояний и контроллеры**
- `dependencies` `["think", "sentient", "route"]` → `["think", "sentient", "route", "threat"]`

**Передвижение и физика NPC**
- `dependencies` `["state", "route", "collision", "surface"]` → `["state", "route", "collision", "surface", "sentient", "player"]`

## 0649 · [E0651](native-game-runtime/evidence/iteration-0649/README.md)

В закрытом компоненте реализованы дальность и запрос после классификации непустого пути. Полного переноса 53500, 53330, выбора владельца и интеграции с GAME пока нет. Для повышения ступеней F и A нужны остальные ветви и подтверждённый поставщик. I, V и P без изменений.

Затронуты в технической работе — [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient).

Критерии и оценки не изменились.

## 0648 · [E0650](native-game-runtime/evidence/iteration-0648/README.md)

В исходном GAME с контролируемым миром получены совпадающий с E0649 путь и различимые условия выбора gait. Результат классификатора зависит от окружения, времени и начальных полей пути. Неизменившийся кандидат ещё не выполняет передачу от UPDATE к обычному MAIN, оснований повышать F, A, I, V или P нет.

Затронуты в технической работе — [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient).

Критерии и оценки не изменились.

## 0647 · [E0649](native-game-runtime/evidence/iteration-0647/README.md)

Обычные команды на опубликованном графе подтверждены в том же участке. Отдельная проба без выдачи пути и разграничение звуковых событий уточняют блокеры. Нового игрового контекста и пройденного критерия нет.

Затронуты в технической работе — [PathNodes · граф, видимость и связи](ENGINE_SYSTEMS_READINESS.md#s-nodes), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [Циклический звук, окружение и музыка](ENGINE_SYSTEMS_READINESS.md#s-loops), [Микшер, пространственные каналы и вывод](ENGINE_SYSTEMS_READINESS.md#s-mixer), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [Notetrack · регистрация, доставка и продолжение](ENGINE_SYSTEMS_READINESS.md#s-notes), [Серверный кадр и планировщик GAME](ENGINE_SYSTEMS_READINESS.md#s-server), [CGAME · кадр и построение сцены](ENGINE_SYSTEMS_READINESS.md#s-cgame), [Звук · S_RegisterSound, алиасы и декодирование](ENGINE_SYSTEMS_READINESS.md#s-sound), [ENGINE · point sight и кеш видимости](ENGINE_SYSTEMS_READINESS.md#s-sight-query), [CM и SV · формы, маски и трассировка](ENGINE_SYSTEMS_READINESS.md#s-collision).

Критерии и оценки не изменились.

## 0646 · [E0648](native-game-runtime/evidence/iteration-0646/README.md)

На границе поля origin и метода setgoalnode проверены порядок разрешения физической записи, применение позиции, сброс и последующее назначение угла. Обе VM проверены до возврата в GSC, через повтор и до соседнего UPDATE. По второму критерию архитектуры встроенных методов A вырос с 25 до 50 (+25 п.п.). Добавлены прямые зависимости natives от nodes и sentient. Остальные операции, интеграция в штатную сборку и поведение размещённой цели на карте требуют отдельных доказательств.

Затронуты в технической работе — [PathNodes · граф, видимость и связи](ENGINE_SYSTEMS_READINESS.md#s-nodes), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

**GSC · встроенные методы и поля объектов**
- `scores` `{"F": 50, "A": 25, "I": 20, "V": 50, "P": null}` → `{"F": 50, "A": 50, "I": 20, "V": 50, "P": null}`
- `gates` `{"F": "++--", "A": "+---", "I": "+---", "V": "++--", "P": "????"}` → `{"F": "++--", "A": "++--", "I": "+---", "V": "++--", "P": "????"}`
- `dependencies` `["vm", "game"]` → `["vm", "game", "nodes", "sentient"]`

## 0645 · [E0647](native-game-runtime/evidence/iteration-0645/README.md)

На реальном Pathfinder две команды GSC изменили координаты и признак близости Sentient до возврата в сценарий. Последнее изменение дошло до следующего тика и выхода из 9. Это второй критерий V для записи цели. Другой контекст и полный охват неизвестны, V остаётся N/A. Положение узлов после размещения не проверено. Условный поиск на графе карты и ждущий MAIN уточняют препятствия без баллов за путь, обычный выбор или штатную интеграцию.

Затронуты в технической работе — [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [PathNodes · граф, видимость и связи](ENGINE_SYSTEMS_READINESS.md#s-nodes), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [Notetrack · регистрация, доставка и продолжение](ENGINE_SYSTEMS_READINESS.md#s-notes), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

**Sentient · состояние, команды и память**
- `gates` `{"F": "++--", "A": "++--", "I": "+---", "V": "+???", "P": "????"}` → `{"F": "++--", "A": "++--", "I": "+---", "V": "++??", "P": "????"}`

## 0644 · [E0646](native-game-runtime/evidence/iteration-0644/README.md)

В E0645 установлено, что обычное назначение меняет цель Sentient до следующей команды. E0646 воспроизвёл на обеих VM этот порядок, сохранение ячеек при повторе и сброс угла, включая два назначения из одного ожидания. На указанной границе закрыт второй критерий архитектуры Sentient. A вырос с 25 до 50 (+25 п.п.). У scripted учтено прямое чтение Sentient. Штатная интеграция, проверка карты и измерение производительности остаются открытыми.

Затронуты в технической работе — [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [PathNodes · граф, видимость и связи](ENGINE_SYSTEMS_READINESS.md#s-nodes), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [Notetrack · регистрация, доставка и продолжение](ENGINE_SYSTEMS_READINESS.md#s-notes), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

**Sentient · состояние, команды и память**
- `scores` `{"F": 50, "A": 25, "I": 20, "V": null, "P": null}` → `{"F": 50, "A": 50, "I": 20, "V": null, "P": null}`
- `gates` `{"F": "++--", "A": "+---", "I": "+---", "V": "+???", "P": "????"}` → `{"F": "++--", "A": "++--", "I": "+---", "V": "+???", "P": "????"}`

**Сценарная анимация · animscripted и MAIN**
- `dependencies` `["state", "xanim", "vm", "notes", "dobj", "nodes"]` → `["state", "xanim", "vm", "notes", "dobj", "nodes", "sentient"]`

## 0643 · [E0645](native-game-runtime/evidence/iteration-0643/README.md)

В контролируемом GAME после результата 1 при POP9 тот же внешний Think вошёл в 4. Подтверждена прямая зависимость state от route. Найдено расхождение времени обновления rawGoal в E0643. Фактический маршрут 178, принятый MAIN и исполнение новой задачи в игре не подтверждены. Прежние баллы относятся к уже проверенным участкам. Новых оснований для изменения оценок нет.

Затронуты в технической работе — [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [Sentient · состояние, команды и память](ENGINE_SYSTEMS_READINESS.md#s-sentient), [PathNodes · граф, видимость и связи](ENGINE_SYSTEMS_READINESS.md#s-nodes), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm).

**NPC AI · стек состояний и контроллеры**
- `dependencies` `["think", "sentient"]` → `["think", "sentient", "route"]`

## 0642 · [E0644](native-game-runtime/evidence/iteration-0642/README.md)

В Pathfinder прослежены две команды одной задачи, завершение записи, сохранение MAIN и возврат в состояние 4. Следующий вызов остановлен до префикса. Дальняя цель осталась без пути. Это новый участок того же перехода, повторное подтверждение полного контракта в другом контексте ещё требуется. Оценки не изменились.

Затронуты в технической работе — [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [Notetrack · регистрация, доставка и продолжение](ENGINE_SYSTEMS_READINESS.md#s-notes), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [PathNodes · граф, видимость и связи](ENGINE_SYSTEMS_READINESS.md#s-nodes), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think).

Критерии и оценки не изменились.

## 0641 · [E0643](native-game-runtime/evidence/iteration-0641/README.md)

Текущая сценарная запись проходит с назначенным узлом до RESUME4 на двух VM. Две единицы GAME, без изменения ABI. Новая зависимость scripted от реестра nodes. Соседние состояния, интеграция в живой карте и производительность не подтверждены. Оценки сохранены.

Затронуты в технической работе — [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [PathNodes · граф, видимость и связи](ENGINE_SYSTEMS_READINESS.md#s-nodes), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [Notetrack · регистрация, доставка и продолжение](ENGINE_SYSTEMS_READINESS.md#s-notes).

**Сценарная анимация · animscripted и MAIN**
- `dependencies` `["state", "xanim", "vm", "notes", "dobj"]` → `["state", "xanim", "vm", "notes", "dobj", "nodes"]`

## 0640 · [E0642](native-game-runtime/evidence/iteration-0640/README.md)

В Pathfinder первичное выделение права выбора остановлено после назначения двух узлов из-за требования пустой цели. Уточнены зависимости и блокеры. Наблюдение не доказывает полноценный переход, движение, штатную интеграцию или производительность. Оценки сохранены.

Затронуты в технической работе — [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [Notetrack · регистрация, доставка и продолжение](ENGINE_SYSTEMS_READINESS.md#s-notes), [Циклический звук, окружение и музыка](ENGINE_SYSTEMS_READINESS.md#s-loops), [PathNodes · граф, видимость и связи](ENGINE_SYSTEMS_READINESS.md#s-nodes), [Навигация · поиск пути и цель](ENGINE_SYSTEMS_READINESS.md#s-route), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [DObj · скелет, кости и теги](ENGINE_SYSTEMS_READINESS.md#s-dobj), [Кампания · состояние между уровнями и главы](ENGINE_SYSTEMS_READINESS.md#s-campaign-life).

**Сверка зависимостей.** Сверены 82 системы, 10 групп, две цели и 20 записей NPC. В граф сценарной анимации включены notetrack и DObj для регистрации, модели и передачи записи. Для циклов подтверждены отдельные зависимости от серверной отправки и CGAME. Число связей выросло с 182 до 186, в NPC их 56. Нет циклов и оборванных ссылок. Проверены внешние критические зависимости и повторно вычислены показатели. Следующая плановая сверка на 0650.

**Сценарная анимация · animscripted и MAIN**
- `dependencies` `["state", "xanim", "vm"]` → `["state", "xanim", "vm", "notes", "dobj"]`

**Циклический звук, окружение и музыка**
- `dependencies` `["mixer"]` → `["mixer", "server", "cgame"]`

## 0639 · [E0641](native-game-runtime/evidence/iteration-0639/README.md)

На исходном Pathfinder сопоставлены обычное удаление с повторным выделением 536 и удаление связанного предмета 547 после death и unlink. Для жизненного цикла gentity_t этим закрыт третий игровой критерий, V вырос с 50 до 75 (+25 п.п.). Остальные системы не получили новых зачтённых критериев. Штатная интеграция и производительность не подтверждены.

Затронуты в технической работе — [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime), [Связи сущностей · linkto, unlink и обход дочерних объектов](ENGINE_SYSTEMS_READINESS.md#s-entity-link), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [GSC · значения, ссылки и массивы](ENGINE_SYSTEMS_READINESS.md#s-values), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Notetrack · регистрация, доставка и продолжение](ENGINE_SYSTEMS_READINESS.md#s-notes), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Циклический звук, окружение и музыка](ENGINE_SYSTEMS_READINESS.md#s-loops), [Физические материалы · C1Surface14, surfacetype, groundType и wheelSurface](ENGINE_SYSTEMS_READINESS.md#s-surface), [Кампания · состояние между уровнями и главы](ENGINE_SYSTEMS_READINESS.md#s-campaign-life).

**Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM**
- `scores` `{"F": 50, "A": 50, "I": 20, "V": 50, "P": null}` → `{"F": 50, "A": 50, "I": 20, "V": 75, "P": null}`
- `gates` `{"F": "++--", "A": "++--", "I": "+---", "V": "++--", "P": "????"}` → `{"F": "++--", "A": "++--", "I": "+---", "V": "+++-", "P": "????"}`

## 0638 · [E0640](native-game-runtime/evidence/iteration-0638/README.md)

Проверено отсоединение предмета в отдельной сборке. Общий критерий освобождения всех типов, штатная интеграция, фактическое продолжение Pathfinder и время кадра остаются открыты. Оценки сохранены.

Затронуты в технической работе — [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime), [Связи сущностей · linkto, unlink и обход дочерних объектов](ENGINE_SYSTEMS_READINESS.md#s-entity-link), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [GSC · значения, ссылки и массивы](ENGINE_SYSTEMS_READINESS.md#s-values), [GAME · сущности и жизненный цикл уровня](ENGINE_SYSTEMS_READINESS.md#s-game), [GAME, CGAME, UI · ABI и syscalls](ENGINE_SYSTEMS_READINESS.md#s-abi).

Критерии и оценки не изменились.

## 0637 · [E0639](native-game-runtime/evidence/iteration-0637/README.md)

В Pathfinder по событию step прочитано нулевое слово, VM получила undefined. Подтверждён первый критерий V для физических материалов. Отправка step_run_dirt сама по себе не доказывает контакт именно с грунтом. Полный путь от геометрии до шага пока не прослежен. После следующего события отказал delete. Жизненный цикл сущности выделен по E0257, E0336 и E0413. Другие оценки сохранены.

Затронуты в технической работе — [Физические материалы · C1Surface14, surfacetype, groundType и wheelSurface](ENGINE_SYSTEMS_READINESS.md#s-surface), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Notetrack · регистрация, доставка и продолжение](ENGINE_SYSTEMS_READINESS.md#s-notes), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [Звук · S_RegisterSound, алиасы и декодирование](ENGINE_SYSTEMS_READINESS.md#s-sound), [Циклический звук, окружение и музыка](ENGINE_SYSTEMS_READINESS.md#s-loops), [Микшер, пространственные каналы и вывод](ENGINE_SYSTEMS_READINESS.md#s-mixer), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [Инвентарь, боезапас и предметы](ENGINE_SYSTEMS_READINESS.md#s-inventory), [Связи сущностей · linkto, unlink и обход дочерних объектов](ENGINE_SYSTEMS_READINESS.md#s-entity-link), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime), [Переходы между миссиями и старт карты](ENGINE_SYSTEMS_READINESS.md#s-transition), [Игрок · состояние и управление](ENGINE_SYSTEMS_READINESS.md#s-player), [Триггеры, области и активация](ENGINE_SYSTEMS_READINESS.md#s-trigger), [Смерть, удаление и повторная выдача Actor](ENGINE_SYSTEMS_READINESS.md#s-retire).

**Смерть, удаление и повторная выдача Actor**
- `dependencies` `["actor", "events"]` → `["actor", "events", "entity-lifetime"]`

**Инвентарь, боезапас и предметы**
- `dependencies` `["weapon", "game", "entity-link"]` → `["weapon", "game", "entity-link", "entity-lifetime"]`

**Связи сущностей · linkto, unlink и обход дочерних объектов**
- `dependencies` `["game", "dobj", "scheduler"]` → `["game", "dobj", "scheduler", "entity-lifetime"]`

**Физические материалы · C1Surface14, surfacetype, groundType и wheelSurface**
- `scores` `{"F": 50, "A": 50, "I": 20, "V": null, "P": null}` → `{"F": 50, "A": 50, "I": 20, "V": 20, "P": null}`
- `gates` `{"F": "++--", "A": "++--", "I": "+---", "V": "????", "P": "????"}` → `{"F": "++--", "A": "++--", "I": "+---", "V": "+---", "P": "????"}`

**Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM**
- `added` `{"F": 50, "A": 50, "I": 20, "V": 50, "P": null}`

## 0636 · [E0638](native-game-runtime/evidence/iteration-0636/README.md)

Добавлен учёт физических материалов по отдельным контрактам актёра, колеса и трассы. В E0638 результат чтения совпал с оригиналом, обе VM продолжили исполнение после step. Проверка с заданным ответом трассы не даёт нового V. У прежних систем оценки сохранены.

Затронуты в технической работе — [Физические материалы · C1Surface14, surfacetype, groundType и wheelSurface](ENGINE_SYSTEMS_READINESS.md#s-surface), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [Передвижение и физика NPC](ENGINE_SYSTEMS_READINESS.md#s-motion), [NPC · прогноз движения и проверка препятствий](ENGINE_SYSTEMS_READINESS.md#s-prediction), [Notetrack · регистрация, доставка и продолжение](ENGINE_SYSTEMS_READINESS.md#s-notes), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [GSC · значения, ссылки и массивы](ENGINE_SYSTEMS_READINESS.md#s-values), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [CM и SV · формы, маски и трассировка](ENGINE_SYSTEMS_READINESS.md#s-collision), [Транспорт · VehicleNode, движение и события](ENGINE_SYSTEMS_READINESS.md#s-vehicles), [Баллистика, bullet trace и попадания](ENGINE_SYSTEMS_READINESS.md#s-ballistics).

**Передвижение и физика NPC**
- `dependencies` `["state", "route", "collision"]` → `["state", "route", "collision", "surface"]`

**Баллистика, bullet trace и попадания**
- `dependencies` `["weapon", "collision", "dobj"]` → `["weapon", "collision", "dobj", "surface"]`

**Транспорт · VehicleNode, движение и события**
- `dependencies` `["game", "events", "attachments"]` → `["game", "events", "attachments", "surface"]`

**Физические материалы · C1Surface14, surfacetype, groundType и wheelSurface**
- `added` `{"F": 50, "A": 50, "I": 20, "V": null, "P": null}`

## 0635 · [E0637](native-game-runtime/evidence/iteration-0635/README.md)

Pathfinder прошёл прежний отказ в 8400 мс. Связь 547 с родителем 405, его включение в область актёра и действие соседнего триггера дошли до проверяемого результата на карте. Выполнен второй критерий V для связей и предметов. Остальные оценки сохранены. Остановка команды звука вернула 0, после завершения кадра CGAME снял свою запись. Отдельная звуковая дорожка не проверена. Первая новая ошибка относится к groundType при событии step.

Затронуты в технической работе — [Связи сущностей · linkto, unlink и обход дочерних объектов](ENGINE_SYSTEMS_READINESS.md#s-entity-link), [Инвентарь, боезапас и предметы](ENGINE_SYSTEMS_READINESS.md#s-inventory), [Триггеры, области и активация](ENGINE_SYSTEMS_READINESS.md#s-trigger), [CM и SV · формы, маски и трассировка](ENGINE_SYSTEMS_READINESS.md#s-collision), [Связанный игрок, транспорт и история взгляда](ENGINE_SYSTEMS_READINESS.md#s-player-link), [Игрок · состояние и управление](ENGINE_SYSTEMS_READINESS.md#s-player), [Переходы между миссиями и старт карты](ENGINE_SYSTEMS_READINESS.md#s-transition), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [Notetrack · регистрация, доставка и продолжение](ENGINE_SYSTEMS_READINESS.md#s-notes), [GSC · встроенные методы и поля объектов](ENGINE_SYSTEMS_READINESS.md#s-natives), [Циклический звук, окружение и музыка](ENGINE_SYSTEMS_READINESS.md#s-loops), [Микшер, пространственные каналы и вывод](ENGINE_SYSTEMS_READINESS.md#s-mixer).

**Инвентарь, боезапас и предметы**
- `scores` `{"F": 50, "A": 25, "I": 20, "V": 20, "P": null}` → `{"F": 50, "A": 25, "I": 20, "V": 50, "P": null}`
- `gates` `{"F": "++--", "A": "+---", "I": "+---", "V": "+---", "P": "????"}` → `{"F": "++--", "A": "+---", "I": "+---", "V": "++--", "P": "????"}`

**Связи сущностей · linkto, unlink и обход дочерних объектов**
- `scores` `{"F": 50, "A": 50, "I": 20, "V": 20, "P": null}` → `{"F": 50, "A": 50, "I": 20, "V": 50, "P": null}`
- `gates` `{"F": "++--", "A": "++--", "I": "+---", "V": "+---", "P": "????"}` → `{"F": "++--", "A": "++--", "I": "+---", "V": "++--", "P": "????"}`

## 0634 · [E0636](native-game-runtime/evidence/iteration-0634/README.md)

Проверена обработка немедленного сценарного предмета в области актёра. Прежняя версия отказывает до запроса. Новый кандидат сохраняет полную выборку и доставку соседнему триггеру. Критерии ранее учтённых систем не изменились. Отдельно учтены связи родителя и дочерних сущностей, для которых есть действующий частичный путь, сравнение с оригиналом и вход linkto в игре. Изменён состав игровых механик, добавлен вес 2 без повторного подсчёта позы игрока и состава модели.

Затронуты в технической работе — [Инвентарь, боезапас и предметы](ENGINE_SYSTEMS_READINESS.md#s-inventory), [Связи сущностей · linkto, unlink и обход дочерних объектов](ENGINE_SYSTEMS_READINESS.md#s-entity-link), [Триггеры, области и активация](ENGINE_SYSTEMS_READINESS.md#s-trigger), [CM и SV · формы, маски и трассировка](ENGINE_SYSTEMS_READINESS.md#s-collision), [Actor · создание, привязка и INIT](ENGINE_SYSTEMS_READINESS.md#s-actor), [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Связанный игрок, транспорт и история взгляда](ENGINE_SYSTEMS_READINESS.md#s-player-link).

**Связанный игрок, транспорт и история взгляда**
- `dependencies` `["player", "attachments"]` → `["player", "attachments", "entity-link"]`

**Инвентарь, боезапас и предметы**
- `dependencies` `["weapon", "game"]` → `["weapon", "game", "entity-link"]`

**Триггеры, области и активация**
- `dependencies` `["game", "collision", "events"]` → `["game", "collision", "events", "inventory"]`

**Связи сущностей · linkto, unlink и обход дочерних объектов**
- `added` `{"F": 50, "A": 50, "I": 20, "V": 20, "P": null}`

## 0633 · [E0635](native-game-runtime/evidence/iteration-0633/README.md)

Один запуск исходного Pathfinder подтвердил 12 смен 9→9 у двух актёров с новыми MAIN и сохранением задач на следующем тике. Это закрывает второй критерий V для контроллера и сценарной анимации. Две доставки end при 5350 мс дали одно пробуждение. После Start отказ контактов при 8400 мс оставил приземление открытым. Диагностический запуск не меняет интеграцию и не измеряет быстродействие.

Затронуты в технической работе — [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [Notetrack · регистрация, доставка и продолжение](ENGINE_SYSTEMS_READINESS.md#s-notes), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [GSC · notify, waittill, endon и полезная нагрузка](ENGINE_SYSTEMS_READINESS.md#s-events), [Переходы между миссиями и старт карты](ENGINE_SYSTEMS_READINESS.md#s-transition), [Связанный игрок, транспорт и история взгляда](ENGINE_SYSTEMS_READINESS.md#s-player-link), [Триггеры, области и активация](ENGINE_SYSTEMS_READINESS.md#s-trigger), [Инвентарь, боезапас и предметы](ENGINE_SYSTEMS_READINESS.md#s-inventory).

**NPC AI · стек состояний и контроллеры**
- `scores` `{"F": 50, "A": 50, "I": 20, "V": 20, "P": null}` → `{"F": 50, "A": 50, "I": 20, "V": 50, "P": null}`
- `gates` `{"F": "++--", "A": "++--", "I": "+---", "V": "+---", "P": "????"}` → `{"F": "++--", "A": "++--", "I": "+---", "V": "++--", "P": "????"}`

**Сценарная анимация · animscripted и MAIN**
- `scores` `{"F": 50, "A": 50, "I": 20, "V": 20, "P": null}` → `{"F": 50, "A": 50, "I": 20, "V": 50, "P": null}`
- `gates` `{"F": "++--", "A": "++--", "I": "+---", "V": "+---", "P": "????"}` → `{"F": "++--", "A": "++--", "I": "+---", "V": "++--", "P": "????"}`

## 0632 · [E0634](native-game-runtime/evidence/iteration-0632/README.md)

Начальный срез. Стенд подтвердил замену MAIN и следующий тик в 64 случаях на сборку. Интеграции в src, нового прогона карты и сопоставимого замера нет. E0598 подтверждает естественный старт. В отдельном запуске E0607 подтверждено приземление. В E0631 появилась остановка до Start. Архивные результаты не перенесены на последний кандидат.

Затронуты в технической работе — [NPC AI · стек состояний и контроллеры](ENGINE_SYSTEMS_READINESS.md#s-state), [NPC AI · Think и порядок обработки](ENGINE_SYSTEMS_READINESS.md#s-think), [GSC VM · задачи и кадры вызова](ENGINE_SYSTEMS_READINESS.md#s-vm), [GSC · R237, ожидания и продолжение кадра](ENGINE_SYSTEMS_READINESS.md#s-scheduler), [Сценарная анимация · animscripted и MAIN](ENGINE_SYSTEMS_READINESS.md#s-scripted), [Notetrack · регистрация, доставка и продолжение](ENGINE_SYSTEMS_READINESS.md#s-notes), [XAnim · банк, дерево и часы](ENGINE_SYSTEMS_READINESS.md#s-xanim).

**Сверка зависимостей.** Первичная сверка исходного дерева, 20 строк NPC, ABI и зависимостей между группами. Расширить инвентаризацию при новых данных. Следующая плановая сверка на 0640.

Первая оценка. Все изменения относительно прежней оценки равны N/A.
