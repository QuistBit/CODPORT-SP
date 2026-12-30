# Готовность систем Call of Duty SP

Windows x86 · [E0734](native-game-runtime/evidence/iteration-0732/README.md) · итерация 0732 · 82 подсистем. Инвентаризация продолжается.

[Структурированные данные](ENGINE_SYSTEMS_READINESS.json) · [История](ENGINE_SYSTEMS_READINESS_HISTORY.md) · [Проверка расчёта](../deferred-research/readiness.py)

В проверке E0734 на Windows GSC запустился без аргументов у EXE на 950 мс. Отдельно проверено приземление при сервере -1966357119. В GAME восстановлен возврат из сценарной анимации в бой. Оценки сохранены.

RESEARCH 4 · PARTIAL 31 · CANDIDATE 46 · BLOCKED 1

## Цели проекта

|Цель|Готовность|Результат|Что осталось|
|---|---:|---|---|
|Играбельная версия|N/A|Открыто|Естественная цепочка до Pathfinder подтверждена в E0598. В E0641 и E0642 прямой вход прошёл удаление предмета и дошёл до отказа выбора после назначения цели. Требуются штатное движение, продолжение кампании и восстановление из сохранений.|
|Полное архитектурное соответствие оригиналу|N/A|Открыто|Нет полного покрытия оригинала. Не закрыты владение снимками, оставшиеся донорские пути и затраты NPC.|

Для играбельной версии учитываются игровые системы без группы вывода RTCW. Для полного соответствия включены все подсистемы. Это отдельные границы приёмки. Один успешный маршрут не закрывает ни одну из них.

**Играбельная версия**. Штатная согласованная сборка, устойчивый ввод, прохождение кампании с сохранением и загрузкой, игровые сроки и стабильное потребление памяти.

**Полное архитектурное соответствие оригиналу**. Полный перечень оригинальных механизмов, соответствие данных, порядка и владения, штатная интеграция, отсутствие подмен RTCW и приёмка по всем пяти осям.

## По направлениям

|Направление|Систем|F|A|I|V|P|Общая готовность|Нет данных по осям¹|
|---|---:|---:|---:|---:|---:|---:|---:|---|
|[Серверная часть](#group-server)|12|N/A|N/A|N/A|N/A|N/A|N/A|F 1 · A 1 · I 3 · V 3 · P 12|
|[Клиентская часть](#group-client)|13|N/A|N/A|N/A|N/A|N/A|N/A|F 1 · A 1 · I 5 · V 3 · P 13|
|[NPC AI](#group-ai)|14|N/A|N/A|N/A|N/A|N/A|N/A|F 1 · A 2 · I 3 · V 5 · P 14|
|[Скриптовая система](#group-scripts)|7|50%|25%|N/A|N/A|N/A|N/A|I 1 · V 1 · P 7|
|[Анимационная система](#group-animation)|9|20%|25%|20%|N/A|N/A|N/A|V 1 · P 9|
|[Графика и ресурсы](#group-graphics)|5|N/A|N/A|N/A|N/A|N/A|N/A|F 3 · A 3 · I 4 · V 3 · P 5|
|[Игровые механики](#group-gameplay)|15|20%|25%|20%|N/A|N/A|N/A|V 3 · P 15|
|[Восстановление кампании](#group-campaign)|4|20%|25%|N/A|0%|N/A|N/A|P 4|
|[Архитектурная самостоятельность от RTCW](#group-legacy)|3|N/A|N/A|N/A|N/A|N/A|N/A|F 2 · A 2 · I 2 · V 3 · P 3|
|Windows x86 SP в целом|82|N/A|N/A|N/A|N/A|N/A|N/A|F 8 · A 9 · I 18 · V 22 · P 82|

¹ Указано число подсистем без оценки по каждой оси. Внешние критические зависимости проверяются отдельно. Полные списки находятся в `groups.*.coverage` в JSON.

## Как читать сводку

F — функциональная полнота, A — архитектурное соответствие, I — интеграция в штатную сборку, V — проверка в игре, P — производительность. Оценки описывают прохождение явных критериев для указанной области. Они не измеряют процент строк кода или долю успешных тестов.

Общая готовность = 0,30 × F + 0,25 × A + 0,20 × I + 0,15 × V + 0,10 × P. Нужны все пять показателей. Изменение общей оценки относительно предыдущей технической итерации в п.п. При отсутствии любой из двух оценок изменение равно N/A.

Только уникальные конечные системы. Веса значимости 3/2/1. Показатель группы — взвешенная сумма по полному составу, ограниченная минимумом критических зависимостей по той же оси. Нет пересчёта по известному подмножеству. Windows учитывает каждую конечную систему один раз. Внешние зависимости применяют ограничение без добавления веса.

Веса систем и критериев — правила этой первой инвентаризации, а не измерения движка. 1 — Ограниченный самостоятельный вариант представления или сопровождения. 2 — Основной игровой путь или ресурс. 3 — Критическая цепочка запуска, корректности или владения.

В карточках позиции соответствуют порядку критериев ниже. `+` Пройдено по указанным материалам. `-` Зафиксирован конкретный разрыв или не пройден обязательный охват. Баллы за критерий не начисляются. `?` Недостаточно данных. Весь показатель равен N/A.

Баллы начисляются за выполненные критерии без перенормировки. Частичная реализация в отдельной сборке может влиять на F и A. I относится только к дереву исходников `f28b540898ce3d9d497a2e440aca2f080739fd16`. V сохраняет область конкретных запусков и не переносится автоматически с прежнего комплекта на новый. Для P требуются сопоставимые измерения по [бюджету тика](ORIGINAL_SP_TICK_BUDGET.md). Шаг симуляции 50 мс не равен времени работы CPU.

Достоверность относится к указанным наблюдениям и границам. HIGH — Прямой опыт и прослеживаемые входы на обозначенной границе. MEDIUM — Подтверждена часть пути или наблюдение зависит от другой сборки. LOW — Имеются только исходная привязка, ограниченное наблюдение или неполный аудит.

### F · Функциональная полнота

1. **20 %** Исполняется базовая операция для указанного механизма.
2. **30 %** Реализована его обычная последовательность от входных данных до наблюдаемого результата.
3. **25 %** Реализованы перечисленные в охвате варианты, прерывания и повторный вход.
4. **25 %** Функции во всём исходном объёме учтены, включая смежные вызовы и редкие ветви. Нет заменителей или известных отказов.

### A · Соответствие архитектуре оригинала

1. **25 %** В реализации подтверждены смысл, размерности и представление ключевых данных на указанной границе.
2. **25 %** Подтверждён порядок операций и уведомлений относительно оригинала на этой границе.
3. **25 %** Сверены владение, отмена и повторная выдача во всём контуре подсистемы.
4. **25 %** Сверены межмодульные связи и все остальные пути во всём исходном объёме. Нет отклонений.

### I · Интеграция в штатную сборку

1. **20 %** В активном src есть исполняемый механизм CoD SP, используемый штатным вызывающим кодом.
2. **30 %** Обычный путь этой реализации полностью присутствует в активном src без отдельного патча или наблюдателя.
3. **25 %** Проверена штатная сборка именно этого активного пути с согласованными потребителями.
4. **25 %** Все варианты включены по умолчанию, замещённый путь выведен из обращения, сверены зависимости сборки.

### V · Проверка в игре

1. **20 %** На настоящем игровом процессе подтверждён характерный результат подсистемы на исходных данных.
2. **30 %** Прослежено штатное взаимодействие с зависимостями до результата хотя бы на одном игровом участке.
3. **25 %** Тот же контракт подтверждён в другом контексте карты или жизненного цикла с сопоставимым наблюдением.
4. **25 %** Пройдены все требуемые игровые варианты, включая повторы, восстановление и смену карты. У подсистемы нет активных регрессий.

### P · Готовность по производительности

1. **30 %** Сопоставимые измерения CPU у оригинала и порта на равном игровом участке подтверждают установленный бюджет работы.
2. **30 %** Подтверждена стабильность интервалов, включая хвосты, паузы и сохранение порядка GAME при 20 Гц.
3. **20 %** Проверены пиковая и устойчивая память, повторные загрузки и освобождение на сопоставимом участке.
4. **20 %** Подтверждена воспроизводимость по остальным нагрузкам на целевой платформе без упрощения поведения.

## Сводная таблица

Название ведёт к карточке с критериями и материалами. В столбце изменения указаны процентные пункты.

<a id="group-server"></a>

### Серверная часть

|Система|F|A|I|V|P|Общая готовность|Изменение|Статус|
|---|---:|---:|---:|---:|---:|---:|---:|---|
|[ENGINE · запуск Windows x86 и цикл приложения](#s-engine)|50%|25%|20%|50%|N/A|N/A|N/A|PARTIAL|
|[GAME, CGAME, UI · ABI и syscalls](#s-abi)|50%|50%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[Серверный кадр и планировщик GAME](#s-server)|50%|50%|20%|50%|N/A|N/A|N/A|PARTIAL|
|[GAME · сущности и жизненный цикл уровня](#s-game)|50%|25%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[BSP v59 и загрузка мира](#s-bsp)|50%|25%|20%|50%|N/A|N/A|N/A|PARTIAL|
|[CM и SV · формы, маски и трассировка](#s-collision)|50%|50%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[ENGINE · point sight и кеш видимости](#s-sight-query)|50%|50%|0%|50%|N/A|N/A|N/A|CANDIDATE|
|[Серверные snapshots и передача состояния](#s-snapshot)|50%|25%|20%|50%|N/A|N/A|N/A|PARTIAL|
|[Cvar, CFG и привязки настроек](#s-config)|50%|25%|N/A|N/A|N/A|N/A|N/A|PARTIAL|
|[Файловая система, PK3 и потоки](#s-fs)|50%|50%|N/A|50%|N/A|N/A|N/A|PARTIAL|
|[Память · Hunk, Zone и временные объекты](#s-memory)|N/A|N/A|N/A|N/A|N/A|N/A|N/A|PARTIAL|
|[Реестры ресурсов, precache и configstrings](#s-resources)|50%|25%|20%|N/A|N/A|N/A|N/A|PARTIAL|

Критические зависимости — [ENGINE · запуск Windows x86 и цикл приложения](#s-engine), [GAME, CGAME, UI · ABI и syscalls](#s-abi), [Серверный кадр и планировщик GAME](#s-server), [GAME · сущности и жизненный цикл уровня](#s-game), [BSP v59 и загрузка мира](#s-bsp), [CM и SV · формы, маски и трассировка](#s-collision), [Серверные snapshots и передача состояния](#s-snapshot), [Файловая система, PK3 и потоки](#s-fs), [Память · Hunk, Zone и временные объекты](#s-memory), [Реестры ресурсов, precache и configstrings](#s-resources).

<a id="group-client"></a>

### Клиентская часть

|Система|F|A|I|V|P|Общая готовность|Изменение|Статус|
|---|---:|---:|---:|---:|---:|---:|---:|---|
|[Клиент ENGINE · подключение и смена состояния](#s-client)|50%|25%|20%|50%|N/A|N/A|N/A|PARTIAL|
|[CGAME · кадр и построение сцены](#s-cgame)|50%|25%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[CGAME · интерполяция и prediction](#s-interpolate)|20%|25%|N/A|50%|N/A|N/A|N/A|PARTIAL|
|[Windows, клавиатура, мышь и usercmd](#s-input)|50%|25%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[Камера, прицеливание и оружие от первого лица](#s-camera)|20%|25%|N/A|N/A|N/A|N/A|N/A|PARTIAL|
|[UI · меню, сложность и запуск миссии](#s-ui)|50%|25%|N/A|50%|N/A|N/A|N/A|PARTIAL|
|[Цели, компас, подсказки и HUD](#s-hud)|50%|25%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[StringEd, язык и локализованные строки](#s-localization)|20%|25%|N/A|N/A|N/A|N/A|N/A|PARTIAL|
|[Видео, титры и видеовставки](#s-cinematic)|N/A|N/A|N/A|N/A|N/A|N/A|N/A|RESEARCH|
|[Звук · S_RegisterSound, алиасы и декодирование](#s-sound)|50%|25%|20%|50%|N/A|N/A|N/A|PARTIAL|
|[Микшер, пространственные каналы и вывод](#s-mixer)|50%|25%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[Циклический звук, окружение и музыка](#s-loops)|50%|25%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[Диалоги, голос и sounddone](#s-dialogue)|50%|50%|20%|50%|N/A|N/A|N/A|CANDIDATE|

Критические зависимости — [Клиент ENGINE · подключение и смена состояния](#s-client), [CGAME · кадр и построение сцены](#s-cgame), [Windows, клавиатура, мышь и usercmd](#s-input), [UI · меню, сложность и запуск миссии](#s-ui), [Серверные snapshots и передача состояния](#s-snapshot), [GAME, CGAME, UI · ABI и syscalls](#s-abi), [Звук · S_RegisterSound, алиасы и декодирование](#s-sound).

<a id="group-ai"></a>

### NPC AI

|Система|F|A|I|V|P|Общая готовность|Изменение|Статус|
|---|---:|---:|---:|---:|---:|---:|---:|---|
|[Actor · создание, привязка и INIT](#s-actor)|50%|50%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[Sentient · состояние, команды и память](#s-sentient)|50%|50%|20%|N/A|N/A|N/A|N/A|CANDIDATE|
|[NPC AI · Think и порядок обработки](#s-think)|20%|25%|20%|20%|N/A|N/A|N/A|CANDIDATE|
|[NPC AI · стек состояний и контроллеры](#s-state)|50%|50%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[Восприятие · глаза, сектор и видимость](#s-vision)|50%|50%|20%|75%|N/A|N/A|N/A|CANDIDATE|
|[Восприятие · слух и источники шума](#s-hearing)|N/A|N/A|N/A|N/A|N/A|N/A|N/A|RESEARCH|
|[Выбор противника и оценка угроз](#s-threat)|50%|50%|0%|50%|N/A|N/A|N/A|CANDIDATE|
|[Группы и координация NPC](#s-squad)|20%|25%|20%|N/A|N/A|N/A|N/A|CANDIDATE|
|[PathNodes · граф, видимость и связи](#s-nodes)|50%|50%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[Навигация · поиск пути и цель](#s-route)|20%|25%|20%|20%|N/A|N/A|N/A|PARTIAL|
|[Передвижение и физика NPC](#s-motion)|50%|25%|20%|50%|N/A|N/A|N/A|PARTIAL|
|[NPC · прогноз движения и проверка препятствий](#s-prediction)|20%|25%|N/A|N/A|N/A|N/A|N/A|CANDIDATE|
|[NPC · атака, стрельба и укрытия](#s-npc-combat)|20%|N/A|N/A|N/A|N/A|N/A|N/A|PARTIAL|
|[Смерть, удаление и повторная выдача Actor](#s-retire)|20%|25%|20%|50%|N/A|N/A|N/A|CANDIDATE|

Критические зависимости — [Actor · создание, привязка и INIT](#s-actor), [Sentient · состояние, команды и память](#s-sentient), [NPC AI · Think и порядок обработки](#s-think), [NPC AI · стек состояний и контроллеры](#s-state), [Восприятие · глаза, сектор и видимость](#s-vision), [Выбор противника и оценка угроз](#s-threat), [PathNodes · граф, видимость и связи](#s-nodes), [Навигация · поиск пути и цель](#s-route), [Передвижение и физика NPC](#s-motion), [NPC · атака, стрельба и укрытия](#s-npc-combat), [GSC VM · задачи и кадры вызова](#s-vm), [XAnim · банк, дерево и часы](#s-xanim).

<a id="group-scripts"></a>

### Скриптовая система

|Система|F|A|I|V|P|Общая готовность|Изменение|Статус|
|---|---:|---:|---:|---:|---:|---:|---:|---|
|[GSC · разбор, компиляция и связывание](#s-compiler)|50%|25%|20%|50%|N/A|N/A|N/A|PARTIAL|
|[GSC · значения, ссылки и массивы](#s-values)|50%|25%|N/A|N/A|N/A|N/A|N/A|PARTIAL|
|[GSC VM · задачи и кадры вызова](#s-vm)|50%|50%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[GSC · R237, ожидания и продолжение кадра](#s-scheduler)|50%|50%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[GSC · notify, waittill, endon и полезная нагрузка](#s-events)|50%|50%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[GSC · встроенные методы и поля объектов](#s-natives)|50%|50%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[Владелец программы карты, session и INIT](#s-bootstrap)|50%|50%|20%|50%|N/A|N/A|N/A|CANDIDATE|

Критические зависимости — [GSC · разбор, компиляция и связывание](#s-compiler), [GSC · значения, ссылки и массивы](#s-values), [GSC VM · задачи и кадры вызова](#s-vm), [GSC · R237, ожидания и продолжение кадра](#s-scheduler), [GSC · notify, waittill, endon и полезная нагрузка](#s-events), [GSC · встроенные методы и поля объектов](#s-natives), [Владелец программы карты, session и INIT](#s-bootstrap), [GAME · сущности и жизненный цикл уровня](#s-game).

<a id="group-animation"></a>

### Анимационная система

|Система|F|A|I|V|P|Общая готовность|Изменение|Статус|
|---|---:|---:|---:|---:|---:|---:|---:|---|
|[XAnim · банк, дерево и часы](#s-xanim)|50%|50%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[XModel · загрузка и состав моделей](#s-xmodel)|50%|25%|20%|50%|N/A|N/A|N/A|PARTIAL|
|[DObj · скелет, кости и теги](#s-dobj)|50%|50%|20%|75%|N/A|N/A|N/A|CANDIDATE|
|[Сценарная анимация · animscripted и MAIN](#s-scripted)|50%|50%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[Notetrack · регистрация, доставка и продолжение](#s-notes)|50%|50%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[Стойки NPC, root motion и переход в prone](#s-prone)|20%|25%|20%|50%|N/A|N/A|N/A|PARTIAL|
|[Клиентская поза и синхронизация анимации](#s-pose-client)|20%|25%|20%|50%|N/A|N/A|N/A|PARTIAL|
|[Крепления, модели оружия и связи по тегам](#s-attachments)|50%|50%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[Взгляд, поворот корпуса и ориентация](#s-look)|20%|25%|20%|N/A|N/A|N/A|N/A|CANDIDATE|

Критические зависимости — [XAnim · банк, дерево и часы](#s-xanim), [XModel · загрузка и состав моделей](#s-xmodel), [DObj · скелет, кости и теги](#s-dobj), [Сценарная анимация · animscripted и MAIN](#s-scripted), [Notetrack · регистрация, доставка и продолжение](#s-notes), [Клиентская поза и синхронизация анимации](#s-pose-client), [GSC · notify, waittill, endon и полезная нагрузка](#s-events).

<a id="group-graphics"></a>

### Графика и ресурсы

|Система|F|A|I|V|P|Общая готовность|Изменение|Статус|
|---|---:|---:|---:|---:|---:|---:|---:|---|
|[Рендеринг · сцена и геометрия мира](#s-render)|50%|25%|N/A|50%|N/A|N/A|N/A|PARTIAL|
|[Материалы, шейдеры, текстуры и вода](#s-materials)|N/A|N/A|N/A|N/A|N/A|N/A|N/A|PARTIAL|
|[Освещение, тени и туман](#s-lighting)|N/A|N/A|N/A|N/A|N/A|N/A|N/A|PARTIAL|
|[LOD и выбор видимых моделей](#s-lod)|N/A|N/A|N/A|N/A|N/A|N/A|N/A|PARTIAL|
|[FX, частицы и привязанные эффекты](#s-fx)|20%|25%|20%|20%|N/A|N/A|N/A|PARTIAL|

Критические зависимости — [Рендеринг · сцена и геометрия мира](#s-render), [Материалы, шейдеры, текстуры и вода](#s-materials), [Освещение, тени и туман](#s-lighting), [BSP v59 и загрузка мира](#s-bsp), [Реестры ресурсов, precache и configstrings](#s-resources), [XModel · загрузка и состав моделей](#s-xmodel).

<a id="group-gameplay"></a>

### Игровые механики

|Система|F|A|I|V|P|Общая готовность|Изменение|Статус|
|---|---:|---:|---:|---:|---:|---:|---:|---|
|[Игрок · состояние и управление](#s-player)|50%|25%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[PMove · физика игрока, стойки и лестницы](#s-pmove)|50%|25%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[Связанный игрок, транспорт и история взгляда](#s-player-link)|50%|50%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[Оружие · определения, режимы и выбор](#s-weapon)|50%|25%|20%|50%|N/A|N/A|N/A|PARTIAL|
|[Инвентарь, боезапас и предметы](#s-inventory)|50%|25%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[Баллистика, bullet trace и попадания](#s-ballistics)|20%|25%|20%|N/A|N/A|N/A|N/A|CANDIDATE|
|[Гранаты, полёт, прогноз и подбор](#s-grenades)|50%|50%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[Здоровье, урон и события попадания](#s-damage)|20%|25%|20%|N/A|N/A|N/A|N/A|CANDIDATE|
|[Триггеры, области и активация](#s-trigger)|50%|50%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[Интерактивные объекты и trigger_use](#s-use)|20%|25%|20%|N/A|N/A|N/A|N/A|CANDIDATE|
|[Стационарное оружие и турели](#s-turret)|50%|25%|20%|20%|N/A|N/A|N/A|PARTIAL|
|[Транспорт · VehicleNode, движение и события](#s-vehicles)|50%|25%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[Связи сущностей · linkto, unlink и обход дочерних объектов](#s-entity-link)|50%|50%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[Физические материалы · C1Surface14, surfacetype, groundType и wheelSurface](#s-surface)|50%|50%|20%|20%|N/A|N/A|N/A|CANDIDATE|
|[Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](#s-entity-lifetime)|50%|50%|20%|75%|N/A|N/A|N/A|CANDIDATE|

Критические зависимости — [Игрок · состояние и управление](#s-player), [PMove · физика игрока, стойки и лестницы](#s-pmove), [Оружие · определения, режимы и выбор](#s-weapon), [Здоровье, урон и события попадания](#s-damage), [Триггеры, области и активация](#s-trigger), [CM и SV · формы, маски и трассировка](#s-collision), [GSC VM · задачи и кадры вызова](#s-vm).

<a id="group-campaign"></a>

### Восстановление кампании

|Система|F|A|I|V|P|Общая готовность|Изменение|Статус|
|---|---:|---:|---:|---:|---:|---:|---:|---|
|[Цели миссии и сценарное продвижение](#s-objectives)|50%|25%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[Переходы между миссиями и старт карты](#s-transition)|50%|25%|20%|50%|N/A|N/A|N/A|CANDIDATE|
|[Кампания · состояние между уровнями и главы](#s-campaign-life)|20%|25%|20%|20%|N/A|N/A|N/A|PARTIAL|
|[Сохранение, загрузка и автосохранение](#s-save)|20%|25%|20%|0%|N/A|N/A|N/A|BLOCKED|

Критические зависимости — [Цели миссии и сценарное продвижение](#s-objectives), [Переходы между миссиями и старт карты](#s-transition), [Кампания · состояние между уровнями и главы](#s-campaign-life), [Сохранение, загрузка и автосохранение](#s-save), [Владелец программы карты, session и INIT](#s-bootstrap), [UI · меню, сложность и запуск миссии](#s-ui), [Игрок · состояние и управление](#s-player).

<a id="group-legacy"></a>

### Архитектурная самостоятельность от RTCW

|Система|F|A|I|V|P|Общая готовность|Изменение|Статус|
|---|---:|---:|---:|---:|---:|---:|---:|---|
|[RTCW · AI_Cast, AAS и Botlib](#s-legacy-ai)|20%|25%|20%|N/A|N/A|N/A|N/A|PARTIAL|
|[RTCW · структуры, игровые скрипты и сущности](#s-legacy-game)|N/A|N/A|N/A|N/A|N/A|N/A|N/A|RESEARCH|
|[RTCW · клиент, передача данных и совместимость](#s-legacy-client)|N/A|N/A|N/A|N/A|N/A|N/A|N/A|RESEARCH|

Критические зависимости — [RTCW · AI_Cast, AAS и Botlib](#s-legacy-ai), [RTCW · структуры, игровые скрипты и сущности](#s-legacy-game), [RTCW · клиент, передача данных и совместимость](#s-legacy-client), [NPC AI · стек состояний и контроллеры](#s-state), [Серверные snapshots и передача состояния](#s-snapshot).

## Карточки систем

Ссылки на исходники показывают точки проверки в активном дереве. Детали кандидатов находятся в материалах опытов. Для каждой позиции `gates` используются материалы из `basis` соответствующей оси JSON. Метка `src` относится к указанным в карточке файлам. Первичный срез задаёт дату первой оценки, не дату создания подсистемы.

<a id="s-engine"></a>

### ENGINE · запуск Windows x86 и цикл приложения

[Серверная часть](#group-server) · PARTIAL · HIGH · вес 3 · оценка 0632 · сверка 0732

F `++--` A `+---` I `+---` V `++--` P `????`

- **Подтверждено.** WolfSP запускает отдельную SP-сессию и удерживает процесс при смене карт. E0734. В проверке E0734 на Windows GSC запустился без аргументов у EXE на 950 мс. Отдельно проверено приземление при сервере -1966357119. В GAME восстановлен возврат из сценарной анимации в бой.
- **Остаётся.** Проверить перезапуск, восстановление после ошибки и все варианты завершения.
- **Ограничение.** Приёмка нескольких модулей пока зависит от согласованного комплекта.
- **Зависимости.** [GAME, CGAME, UI · ABI и syscalls](#s-abi), [Файловая система, PK3 и потоки](#s-fs), [Cvar, CFG и привязки настроек](#s-config)
- **Исходники.** [win_main.c](../../src/win32/win_main.c) · [common.c](../../src/qcommon/common.c)
- **Материалы.** [exe](native-game-runtime/EXECUTABLE_STATUS.md) · [E0607](native-game-runtime/evidence/iteration-0605/README.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md) · [E0725](native-game-runtime/evidence/iteration-0723/README.md) · [E0726](native-game-runtime/evidence/iteration-0724/README.md) · [E0733](native-game-runtime/evidence/iteration-0731/README.md) · [E0734](native-game-runtime/evidence/iteration-0732/README.md)

<a id="s-abi"></a>

### GAME, CGAME, UI · ABI и syscalls

[Серверная часть](#group-server) · CANDIDATE · HIGH · вес 3 · оценка 0632 · сверка 0713

F `++--` A `++--` I `+---` V `++--` P `????`

- **Подтверждено.** Проверены запросы GAME 86 и CGAME 61, размеры состояний и отказы смешанных пар. В E0631 работала согласованная пара. Обычная GAME 77 и CGAME 59 проверены на загрузку, размеры 1544/40 и отказ четырёх ошибочных размеров. Для изменённой GAME 77 и двух пар клиентов 59 сверены размеры 1544/40, экспорт и отказ четырёх несовместимых размеров.
- **Остаётся.** Свести остальные вызовы, ширину данных, пересоздание VM и версии заголовков.
- **Ограничение.** Диагностическая и действующая пары имеют разные версии и требуют независимой проверки совместимости.
- **Зависимости.** Внешняя граница платформы или базовой службы.
- **Исходники.** [q_shared.h](../../src/game/q_shared.h) · [sv_game.c](../../src/server/sv_game.c) · [cl_cgame.c](../../src/client/cl_cgame.c)
- **Материалы.** [abi](native-game-runtime/MODULE_ABI_STATUS.md) · [E0626](native-game-runtime/evidence/iteration-0624/README.md) · [E0631](native-game-runtime/evidence/iteration-0629/README.md) · [E0640](native-game-runtime/evidence/iteration-0638/README.md) · [E0641](native-game-runtime/evidence/iteration-0639/README.md) · [E0642](native-game-runtime/evidence/iteration-0640/README.md) · [E0646](native-game-runtime/evidence/iteration-0644/README.md) · [E0647](native-game-runtime/evidence/iteration-0645/README.md) · [E0648](native-game-runtime/evidence/iteration-0646/README.md) · [E0657](native-game-runtime/evidence/iteration-0655/README.md) · [E0658](native-game-runtime/evidence/iteration-0656/README.md) · [E0659](native-game-runtime/evidence/iteration-0657/README.md) · [E0660](native-game-runtime/evidence/iteration-0658/README.md) · [E0661](native-game-runtime/evidence/iteration-0659/README.md) · [E0662](native-game-runtime/evidence/iteration-0660/README.md) · [E0663](native-game-runtime/evidence/iteration-0661/README.md) · [E0664](native-game-runtime/evidence/iteration-0662/README.md) · [E0665](native-game-runtime/evidence/iteration-0663/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [E0668](native-game-runtime/evidence/iteration-0666/README.md) · [E0669](native-game-runtime/evidence/iteration-0667/README.md) · [E0670](native-game-runtime/evidence/iteration-0668/README.md) · [E0671](native-game-runtime/evidence/iteration-0669/README.md) · [E0672](native-game-runtime/evidence/iteration-0670/README.md) · [E0673](native-game-runtime/evidence/iteration-0671/README.md) · [E0674](native-game-runtime/evidence/iteration-0672/README.md) · [E0675](native-game-runtime/evidence/iteration-0673/README.md) · [E0676](native-game-runtime/evidence/iteration-0674/README.md) · [E0678](native-game-runtime/evidence/iteration-0676/README.md) · [E0679](native-game-runtime/evidence/iteration-0677/README.md) · [E0680](native-game-runtime/evidence/iteration-0678/README.md) · [E0681](native-game-runtime/evidence/iteration-0679/README.md) · [E0682](native-game-runtime/evidence/iteration-0680/README.md) · [E0683](native-game-runtime/evidence/iteration-0681/README.md) · [E0684](native-game-runtime/evidence/iteration-0682/README.md) · [E0685](native-game-runtime/evidence/iteration-0683/README.md) · [E0686](native-game-runtime/evidence/iteration-0684/README.md) · [E0687](native-game-runtime/evidence/iteration-0685/README.md) · [E0688](native-game-runtime/evidence/iteration-0686/README.md) · [E0689](native-game-runtime/evidence/iteration-0687/README.md) · [E0690](native-game-runtime/evidence/iteration-0688/README.md) · [E0691](native-game-runtime/evidence/iteration-0689/README.md) · [E0692](native-game-runtime/evidence/iteration-0690/README.md) · [E0693](native-game-runtime/evidence/iteration-0691/README.md) · [E0694](native-game-runtime/evidence/iteration-0692/README.md) · [E0695](native-game-runtime/evidence/iteration-0693/README.md) · [E0696](native-game-runtime/evidence/iteration-0694/README.md) · [E0697](native-game-runtime/evidence/iteration-0695/README.md) · [E0698](native-game-runtime/evidence/iteration-0696/README.md) · [E0699](native-game-runtime/evidence/iteration-0697/README.md) · [E0700](native-game-runtime/evidence/iteration-0698/README.md) · [E0701](native-game-runtime/evidence/iteration-0699/README.md) · [E0702](native-game-runtime/evidence/iteration-0700/README.md) · [E0703](native-game-runtime/evidence/iteration-0701/README.md) · [E0704](native-game-runtime/evidence/iteration-0702/README.md) · [E0705](native-game-runtime/evidence/iteration-0703/README.md) · [E0706](native-game-runtime/evidence/iteration-0704/README.md) · [E0707](native-game-runtime/evidence/iteration-0705/README.md) · [E0708](native-game-runtime/evidence/iteration-0706/README.md) · [E0709](native-game-runtime/evidence/iteration-0707/README.md) · [E0710](native-game-runtime/evidence/iteration-0708/README.md) · [E0711](native-game-runtime/evidence/iteration-0709/README.md) · [E0712](native-game-runtime/evidence/iteration-0710/README.md) · [E0713](native-game-runtime/evidence/iteration-0711/README.md) · [E0714](native-game-runtime/evidence/iteration-0712/README.md) · [E0715](native-game-runtime/evidence/iteration-0713/README.md)

<a id="s-server"></a>

### Серверный кадр и планировщик GAME

[Серверная часть](#group-server) · PARTIAL · HIGH · вес 3 · оценка 0632 · сверка 0732

F `++--` A `++--` I `+---` V `++--` P `????`

- **Подтверждено.** Симуляция идёт с шагом 50 мс. Фазы кадра сохраняют незавершённый шаг до продолжения.
- **Остаётся.** Свести источники времени, все Think и порядок возобновления на смене ролей.
- **Ограничение.** Специализированные часы и стоимость длинных кадров требуют совместной трассы.
- **Зависимости.** [ENGINE · запуск Windows x86 и цикл приложения](#s-engine), [GAME, CGAME, UI · ABI и syscalls](#s-abi)
- **Исходники.** [sv_main.c](../../src/server/sv_main.c) · [sv_cod1_frame_work.inc](../../src/server/sv_cod1_frame_work.inc) · [g_main.c](../../src/game/g_main.c)
- **Материалы.** [budget](ORIGINAL_SP_TICK_BUDGET.md) · [tick](OPT_R43A_SERVER_OWNERSHIP_DESIGN.md) · [E0314](native-game-runtime/evidence/iteration-0312/README.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0631](native-game-runtime/evidence/iteration-0629/README.md) · [E0649](native-game-runtime/evidence/iteration-0647/README.md) · [E0653](native-game-runtime/evidence/iteration-0651/README.md) · [E0655](native-game-runtime/evidence/iteration-0653/README.md) · [E0656](native-game-runtime/evidence/iteration-0654/README.md) · [E0657](native-game-runtime/evidence/iteration-0655/README.md) · [E0658](native-game-runtime/evidence/iteration-0656/README.md) · [E0659](native-game-runtime/evidence/iteration-0657/README.md) · [E0660](native-game-runtime/evidence/iteration-0658/README.md) · [E0661](native-game-runtime/evidence/iteration-0659/README.md) · [E0662](native-game-runtime/evidence/iteration-0660/README.md) · [E0663](native-game-runtime/evidence/iteration-0661/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [E0722](native-game-runtime/evidence/iteration-0720/README.md) · [E0723](native-game-runtime/evidence/iteration-0721/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md) · [E0725](native-game-runtime/evidence/iteration-0723/README.md) · [E0726](native-game-runtime/evidence/iteration-0724/README.md) · [E0733](native-game-runtime/evidence/iteration-0731/README.md) · [E0734](native-game-runtime/evidence/iteration-0732/README.md)

<a id="s-game"></a>

### GAME · сущности и жизненный цикл уровня

[Серверная часть](#group-server) · CANDIDATE · HIGH · вес 3 · оценка 0632 · сверка 0732

F `++--` A `+---` I `+---` V `++--` P `????`

- **Подтверждено.** Подтверждена загрузка, подготовка сущностей и запуск карт. На Pathfinder прочитаны 4479 записей после worldspawn. Действующая сборка GAME 77 включает частный путь SetWeight и прошла 28 UPDATE_PRONE, полосу и обе выдачи карабина и цель 5 с исходным освобождением инструктора. В E0666 обычная GAME 77 с узким чтением времени завершила 11 целей Training при 20 Гц.
- **Остаётся.** Завершить все конструкторы, удаление и повторную выдачу, проверить рестарт.
- **Ограничение.** Не все исходные классы получили полноценный конструктор. Для текущей GAME предстоит продолжение после активации цели 6.
- **Зависимости.** [Серверный кадр и планировщик GAME](#s-server), [BSP v59 и загрузка мира](#s-bsp)
- **Исходники.** [g_main.c](../../src/game/g_main.c) · [g_spawn.c](../../src/game/g_spawn.c)
- **Материалы.** [campaign](native-game-runtime/CAMPAIGN_STATUS.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0605](native-game-runtime/evidence/iteration-0603/README.md) · [E0631](native-game-runtime/evidence/iteration-0629/README.md) · [E0640](native-game-runtime/evidence/iteration-0638/README.md) · [E0641](native-game-runtime/evidence/iteration-0639/README.md) · [E0642](native-game-runtime/evidence/iteration-0640/README.md) · [E0646](native-game-runtime/evidence/iteration-0644/README.md) · [E0647](native-game-runtime/evidence/iteration-0645/README.md) · [E0648](native-game-runtime/evidence/iteration-0646/README.md) · [E0655](native-game-runtime/evidence/iteration-0653/README.md) · [E0656](native-game-runtime/evidence/iteration-0654/README.md) · [E0657](native-game-runtime/evidence/iteration-0655/README.md) · [E0658](native-game-runtime/evidence/iteration-0656/README.md) · [E0659](native-game-runtime/evidence/iteration-0657/README.md) · [E0660](native-game-runtime/evidence/iteration-0658/README.md) · [E0661](native-game-runtime/evidence/iteration-0659/README.md) · [E0662](native-game-runtime/evidence/iteration-0660/README.md) · [E0663](native-game-runtime/evidence/iteration-0661/README.md) · [E0665](native-game-runtime/evidence/iteration-0663/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [E0668](native-game-runtime/evidence/iteration-0666/README.md) · [E0669](native-game-runtime/evidence/iteration-0667/README.md) · [E0670](native-game-runtime/evidence/iteration-0668/README.md) · [E0671](native-game-runtime/evidence/iteration-0669/README.md) · [E0672](native-game-runtime/evidence/iteration-0670/README.md) · [E0673](native-game-runtime/evidence/iteration-0671/README.md) · [E0674](native-game-runtime/evidence/iteration-0672/README.md) · [E0675](native-game-runtime/evidence/iteration-0673/README.md) · [E0676](native-game-runtime/evidence/iteration-0674/README.md) · [E0677](native-game-runtime/evidence/iteration-0675/README.md) · [E0678](native-game-runtime/evidence/iteration-0676/README.md) · [E0679](native-game-runtime/evidence/iteration-0677/README.md) · [E0680](native-game-runtime/evidence/iteration-0678/README.md) · [E0681](native-game-runtime/evidence/iteration-0679/README.md) · [E0682](native-game-runtime/evidence/iteration-0680/README.md) · [E0683](native-game-runtime/evidence/iteration-0681/README.md) · [E0684](native-game-runtime/evidence/iteration-0682/README.md) · [E0685](native-game-runtime/evidence/iteration-0683/README.md) · [E0686](native-game-runtime/evidence/iteration-0684/README.md) · [E0687](native-game-runtime/evidence/iteration-0685/README.md) · [E0688](native-game-runtime/evidence/iteration-0686/README.md) · [E0689](native-game-runtime/evidence/iteration-0687/README.md) · [E0690](native-game-runtime/evidence/iteration-0688/README.md) · [E0691](native-game-runtime/evidence/iteration-0689/README.md) · [E0692](native-game-runtime/evidence/iteration-0690/README.md) · [E0693](native-game-runtime/evidence/iteration-0691/README.md) · [E0694](native-game-runtime/evidence/iteration-0692/README.md) · [E0695](native-game-runtime/evidence/iteration-0693/README.md) · [E0696](native-game-runtime/evidence/iteration-0694/README.md) · [E0697](native-game-runtime/evidence/iteration-0695/README.md) · [E0698](native-game-runtime/evidence/iteration-0696/README.md) · [E0699](native-game-runtime/evidence/iteration-0697/README.md) · [E0700](native-game-runtime/evidence/iteration-0698/README.md) · [E0701](native-game-runtime/evidence/iteration-0699/README.md) · [E0702](native-game-runtime/evidence/iteration-0700/README.md) · [E0703](native-game-runtime/evidence/iteration-0701/README.md) · [E0704](native-game-runtime/evidence/iteration-0702/README.md) · [E0705](native-game-runtime/evidence/iteration-0703/README.md) · [E0706](native-game-runtime/evidence/iteration-0704/README.md) · [E0707](native-game-runtime/evidence/iteration-0705/README.md) · [E0708](native-game-runtime/evidence/iteration-0706/README.md) · [E0709](native-game-runtime/evidence/iteration-0707/README.md) · [E0710](native-game-runtime/evidence/iteration-0708/README.md) · [E0711](native-game-runtime/evidence/iteration-0709/README.md) · [E0712](native-game-runtime/evidence/iteration-0710/README.md) · [E0713](native-game-runtime/evidence/iteration-0711/README.md) · [E0714](native-game-runtime/evidence/iteration-0712/README.md) · [E0715](native-game-runtime/evidence/iteration-0713/README.md) · [E0716](native-game-runtime/evidence/iteration-0714/README.md) · [E0717](native-game-runtime/evidence/iteration-0715/README.md) · [E0718](native-game-runtime/evidence/iteration-0716/README.md) · [E0719](native-game-runtime/evidence/iteration-0717/README.md) · [E0720](native-game-runtime/evidence/iteration-0718/README.md) · [E0722](native-game-runtime/evidence/iteration-0720/README.md) · [E0723](native-game-runtime/evidence/iteration-0721/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md) · [E0725](native-game-runtime/evidence/iteration-0723/README.md) · [E0726](native-game-runtime/evidence/iteration-0724/README.md) · [E0727](native-game-runtime/evidence/iteration-0725/README.md) · [E0728](native-game-runtime/evidence/iteration-0726/README.md) · [E0729](native-game-runtime/evidence/iteration-0727/README.md) · [E0730](native-game-runtime/evidence/iteration-0728/README.md) · [E0731](native-game-runtime/evidence/iteration-0729/README.md) · [E0732](native-game-runtime/evidence/iteration-0730/README.md) · [E0733](native-game-runtime/evidence/iteration-0731/README.md) · [E0734](native-game-runtime/evidence/iteration-0732/README.md)

<a id="s-bsp"></a>

### BSP v59 и загрузка мира

[Серверная часть](#group-server) · PARTIAL · HIGH · вес 3 · оценка 0632 · сверка 0632

F `++--` A `+---` I `+---` V `++--` P `????`

- **Подтверждено.** Прочитаны геометрия, entity lump и inline-модели. Привязан мир Pathfinder.
- **Остаётся.** Сверить полный состав таблиц и приёмку всех карт при повторной загрузке.
- **Ограничение.** Готовность всех потребителей данных мира ещё не проверена.
- **Зависимости.** [Файловая система, PK3 и потоки](#s-fs), [Память · Hunk, Zone и временные объекты](#s-memory)
- **Исходники.** [cod1_bsp.c](../../src/qcommon/cod1_bsp.c) · [g_spawn.c](../../src/game/g_spawn.c)
- **Материалы.** [campaignLane](OPT_R47E_CAMPAIGN_LANE.md) · [E0545](native-game-runtime/evidence/iteration-0543/README.md) · [E0629](native-game-runtime/evidence/iteration-0627/README.md) · [E0631](native-game-runtime/evidence/iteration-0629/README.md)

<a id="s-collision"></a>

### CM и SV · формы, маски и трассировка

[Серверная часть](#group-server) · CANDIDATE · HIGH · вес 3 · оценка 0632 · сверка 0724

F `++--` A `++--` I `+---` V `++--` P `????`

- **Подтверждено.** Подтверждены отдельные объёмные запросы и контакт капсулы с trigger_damage на настоящем мире.
- **Остаётся.** Сверить остальные формы, сочетания масок, порядок кандидатов и динамику.
- **Ограничение.** Частный случай с одной положительной формой покрывает часть контактов.
- **Зависимости.** [BSP v59 и загрузка мира](#s-bsp)
- **Исходники.** [cod1_collision.c](../../src/qcommon/cod1_collision.c) · [sv_world.c](../../src/server/sv_world.c)
- **Материалы.** [E0346](native-game-runtime/evidence/iteration-0344/README.md) · [E0348](native-game-runtime/evidence/iteration-0346/README.md) · [E0629](native-game-runtime/evidence/iteration-0627/README.md) · [E0630](native-game-runtime/evidence/iteration-0628/README.md) · [E0631](native-game-runtime/evidence/iteration-0629/README.md) · [E0636](native-game-runtime/evidence/iteration-0634/README.md) · [E0637](native-game-runtime/evidence/iteration-0635/README.md) · [E0638](native-game-runtime/evidence/iteration-0636/README.md) · [E0649](native-game-runtime/evidence/iteration-0647/README.md) · [E0664](native-game-runtime/evidence/iteration-0662/README.md) · [DR.E0630](../deferred-research/cases/E0630/HANDOFF.md) · [E0715](native-game-runtime/evidence/iteration-0713/README.md) · [E0716](native-game-runtime/evidence/iteration-0714/README.md) · [E0723](native-game-runtime/evidence/iteration-0721/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md) · [E0725](native-game-runtime/evidence/iteration-0723/README.md) · [E0726](native-game-runtime/evidence/iteration-0724/README.md)

<a id="s-sight-query"></a>

### ENGINE · point sight и кеш видимости

[Серверная часть](#group-server) · CANDIDATE · HIGH · вес 2 · оценка 0632 · сверка 0722

F `++--` A `++--` I `----` V `++--` P `????`

- **Подтверждено.** Сохранён числовой результат, включая код мира и попадание в сущность. В игре получено и повторно использовано 3845.
- **Остаётся.** Проверить остальных потребителей и сочетания подвижных моделей.
- **Ограничение.** Новая парная служба GAME и ENGINE остаётся в сборочном кандидате.
- **Зависимости.** [CM и SV · формы, маски и трассировка](#s-collision), [GAME, CGAME, UI · ABI и syscalls](#s-abi)
- **Исходники.** [sv_cod1_spatial.inc](../../src/server/sv_cod1_spatial.inc) · [cm_cod1_path_sight.inc](../../src/qcommon/cm_cod1_path_sight.inc)
- **Материалы.** [E0624](native-game-runtime/evidence/iteration-0622/README.md) · [E0625](native-game-runtime/evidence/iteration-0623/README.md) · [E0626](native-game-runtime/evidence/iteration-0624/README.md) · [E0631](native-game-runtime/evidence/iteration-0629/README.md) · [E0649](native-game-runtime/evidence/iteration-0647/README.md) · [E0654](native-game-runtime/evidence/iteration-0652/README.md) · [E0655](native-game-runtime/evidence/iteration-0653/README.md) · [E0717](native-game-runtime/evidence/iteration-0715/README.md) · [E0718](native-game-runtime/evidence/iteration-0716/README.md) · [E0719](native-game-runtime/evidence/iteration-0717/README.md) · [E0720](native-game-runtime/evidence/iteration-0718/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md)

<a id="s-snapshot"></a>

### Серверные snapshots и передача состояния

[Серверная часть](#group-server) · PARTIAL · MEDIUM · вес 3 · оценка 0632 · сверка 0722

F `++--` A `+---` I `+---` V `++--` P `????`

- **Подтверждено.** Снимки доходят до CGAME, видны цель и отвязка игрока. Схема источника сущностей сверена отдельно.
- **Остаётся.** Восстановить полное чтение индексов из GAME, видимость и повторную выдачу.
- **Ограничение.** В порте остаются потребители delta и кольцевого буфера.
- **Зависимости.** [GAME · сущности и жизненный цикл уровня](#s-game), [GAME, CGAME, UI · ABI и syscalls](#s-abi)
- **Исходники.** [sv_snapshot.c](../../src/server/sv_snapshot.c) · [msg.c](../../src/qcommon/msg.c)
- **Материалы.** [E0154](native-game-runtime/evidence/iteration-0152/README.md) · [E0159](native-game-runtime/evidence/iteration-0157/README.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0607](native-game-runtime/evidence/iteration-0605/README.md) · [E0657](native-game-runtime/evidence/iteration-0655/README.md) · [E0658](native-game-runtime/evidence/iteration-0656/README.md) · [E0660](native-game-runtime/evidence/iteration-0658/README.md) · [E0664](native-game-runtime/evidence/iteration-0662/README.md) · [E0665](native-game-runtime/evidence/iteration-0663/README.md) · [E0667](native-game-runtime/evidence/iteration-0665/README.md) · [E0669](native-game-runtime/evidence/iteration-0667/README.md) · [E0677](native-game-runtime/evidence/iteration-0675/README.md) · [E0678](native-game-runtime/evidence/iteration-0676/README.md) · [E0722](native-game-runtime/evidence/iteration-0720/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md)

<a id="s-config"></a>

### Cvar, CFG и привязки настроек

[Серверная часть](#group-server) · PARTIAL · MEDIUM · вес 2 · оценка 0654 · сверка 0723

F `++--` A `+---` I `+???` V `+???` P `????`

- **Подтверждено.** Реализованы разбор настроек, переменные и часть пользовательских привязок. В отдельной GAME при 1150 мс сверены текущие значения g_ai, g_gravity и пяти bg_foliagesnd с таблицей исходной игры.
- **Остаётся.** Подтвердить флаги, порядок записи и чтения, смену профиля и сброс.
- **Ограничение.** Сохраняются различия локалей и отдельный патч клавиатуры.
- **Зависимости.** [Файловая система, PK3 и потоки](#s-fs)
- **Исходники.** [cvar.c](../../src/qcommon/cvar.c) · [cmd.c](../../src/qcommon/cmd.c) · [cl_cod1_keybinding.inc](../../src/client/cl_cod1_keybinding.inc)
- **Материалы.** [cfg](native-game-runtime/CONFIG_STATUS.md) · [cvar](native-game-runtime/CVAR_STATUS.md) · [E0219](native-game-runtime/evidence/iteration-0217/README.md) · [E0220](native-game-runtime/evidence/iteration-0218/README.md) · [E0655](native-game-runtime/evidence/iteration-0653/README.md) · [E0656](native-game-runtime/evidence/iteration-0654/README.md) · [E0719](native-game-runtime/evidence/iteration-0717/README.md) · [E0720](native-game-runtime/evidence/iteration-0718/README.md) · [E0725](native-game-runtime/evidence/iteration-0723/README.md)

<a id="s-fs"></a>

### Файловая система, PK3 и потоки

[Серверная часть](#group-server) · PARTIAL · HIGH · вес 3 · оценка 0632 · сверка 0632

F `++--` A `++--` I `+???` V `++--` P `????`

- **Подтверждено.** Архивы читаются в игре. Проверены повторное открытие и контроль CRC при закрытии потока.
- **Остаётся.** Завершить сопоставление локализованных источников и поведение при смене языка.
- **Ограничение.** Известно расхождение при выборе архива чужой локали.
- **Зависимости.** Внешняя граница платформы или базовой службы.
- **Исходники.** [files.c](../../src/qcommon/files.c) · [unzip.c](../../src/qcommon/unzip.c)
- **Материалы.** [fs](native-game-runtime/FILESYSTEM_STATUS.md) · [E0220](native-game-runtime/evidence/iteration-0218/README.md) · [E0237](native-game-runtime/evidence/iteration-0235/README.md) · [E0239](native-game-runtime/evidence/iteration-0237/README.md) · [E0607](native-game-runtime/evidence/iteration-0605/README.md)

<a id="s-memory"></a>

### Память · Hunk, Zone и временные объекты

[Серверная часть](#group-server) · PARTIAL · MEDIUM · вес 3 · оценка 0632 · сверка 0632

F `+???` A `????` I `+???` V `????` P `????`

- **Подтверждено.** Есть учёт Hunk и отдельные проверки арен и заполненного пула деревьев.
- **Остаётся.** Свести владение всеми аренами, границы сброса, пики и повторное использование.
- **Ограничение.** Нет единого баланса выделений оригинала и порта на полном уровне.
- **Зависимости.** Внешняя граница платформы или базовой службы.
- **Исходники.** [common.c](../../src/qcommon/common.c) · [cod1_hunk_profile36.h](../../src/qcommon/cod1_hunk_profile36.h)
- **Материалы.** [hunk](OPT_R36_HUNK.md) · [E0206](native-game-runtime/evidence/iteration-0204/README.md) · [E0478](native-game-runtime/evidence/iteration-0476/README.md)

<a id="s-resources"></a>

### Реестры ресурсов, precache и configstrings

[Серверная часть](#group-server) · PARTIAL · MEDIUM · вес 3 · оценка 0632 · сверка 0720

F `++--` A `+---` I `+---` V `+???` P `????`

- **Подтверждено.** Используются каталоги ресурсов, регистрации моделей и подготовка предметов.
- **Остаётся.** Сверить общие адресные пространства, границы уровня, ссылки и повторное открытие.
- **Ограничение.** Остаются отдельные владельцы у VM, сервера и графики.
- **Зависимости.** [Файловая система, PK3 и потоки](#s-fs), [Память · Hunk, Zone и временные объекты](#s-memory)
- **Исходники.** [cod1_model_configstring_r50.h](../../src/qcommon/cod1_model_configstring_r50.h) · [g_cod1_item_precache_host.inc](../../src/game/gsc_host/g_cod1_item_precache_host.inc)
- **Материалы.** [cs](OPT_R50A_MODEL_CONFIGSTRING.md) · [E0072](native-game-runtime/evidence/iteration-0070/README.md) · [E0205](native-game-runtime/evidence/iteration-0203/README.md) · [E0602](native-game-runtime/evidence/iteration-0600/README.md) · [DR.E0515](../deferred-research/cases/E0515/HANDOFF.md) · [E0670](native-game-runtime/evidence/iteration-0668/README.md) · [E0719](native-game-runtime/evidence/iteration-0717/README.md) · [E0720](native-game-runtime/evidence/iteration-0718/README.md) · [E0722](native-game-runtime/evidence/iteration-0720/README.md)

<a id="s-client"></a>

### Клиент ENGINE · подключение и смена состояния

[Клиентская часть](#group-client) · PARTIAL · MEDIUM · вес 3 · оценка 0632 · сверка 0732

F `++--` A `+---` I `+---` V `++--` P `????`

- **Подтверждено.** В одном локальном процессе клиент сменил уровни и получил новые снимки.
- **Остаётся.** Сверить надёжные команды, повторное подключение, паузу и первый снимок после загрузки.
- **Ограничение.** Нет полной матрицы переходов клиента.
- **Зависимости.** [ENGINE · запуск Windows x86 и цикл приложения](#s-engine), [Серверные snapshots и передача состояния](#s-snapshot)
- **Исходники.** [cl_main.c](../../src/client/cl_main.c) · [cl_parse.c](../../src/client/cl_parse.c)
- **Материалы.** [client](native-game-runtime/CLIENT_STATUS.md) · [view](CLIENT_ARCHITECTURE_AUDIT.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0607](native-game-runtime/evidence/iteration-0605/README.md) · [E0722](native-game-runtime/evidence/iteration-0720/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md) · [E0725](native-game-runtime/evidence/iteration-0723/README.md) · [E0728](native-game-runtime/evidence/iteration-0726/README.md) · [E0733](native-game-runtime/evidence/iteration-0731/README.md) · [E0734](native-game-runtime/evidence/iteration-0732/README.md)

<a id="s-cgame"></a>

### CGAME · кадр и построение сцены

[Клиентская часть](#group-client) · CANDIDATE · MEDIUM · вес 3 · оценка 0632 · сверка 0731

F `++--` A `+---` I `+---` V `++--` P `????`

- **Подтверждено.** Подтверждена серия кадров после отрисовки, в том числе состояние цели и тумана. Проверенный частный наблюдатель E0667 прекратил читать команды Training по признаку карты в компонентной модели. В игровом сеансе все 487 пар нажатий и отпусканий завершены, после победы нет записей маршрута.
- **Остаётся.** Проверить все режимы камеры, событий, сцены и синхронизации карт.
- **Ограничение.** Измерение состояния после отрисовки не даёт сравнения изображений.
- **Зависимости.** [Клиент ENGINE · подключение и смена состояния](#s-client), [GAME, CGAME, UI · ABI и syscalls](#s-abi)
- **Исходники.** [cg_main.c](../../src/cgame/cg_main.c) · [cg_view.c](../../src/cgame/cg_view.c)
- **Материалы.** [view](CLIENT_ARCHITECTURE_AUDIT.md) · [client](native-game-runtime/CLIENT_STATUS.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0607](native-game-runtime/evidence/iteration-0605/README.md) · [E0649](native-game-runtime/evidence/iteration-0647/README.md) · [E0653](native-game-runtime/evidence/iteration-0651/README.md) · [E0655](native-game-runtime/evidence/iteration-0653/README.md) · [E0656](native-game-runtime/evidence/iteration-0654/README.md) · [E0657](native-game-runtime/evidence/iteration-0655/README.md) · [E0658](native-game-runtime/evidence/iteration-0656/README.md) · [E0659](native-game-runtime/evidence/iteration-0657/README.md) · [E0660](native-game-runtime/evidence/iteration-0658/README.md) · [E0664](native-game-runtime/evidence/iteration-0662/README.md) · [E0665](native-game-runtime/evidence/iteration-0663/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [E0667](native-game-runtime/evidence/iteration-0665/README.md) · [E0669](native-game-runtime/evidence/iteration-0667/README.md) · [E0671](native-game-runtime/evidence/iteration-0669/README.md) · [E0672](native-game-runtime/evidence/iteration-0670/README.md) · [E0678](native-game-runtime/evidence/iteration-0676/README.md) · [E0680](native-game-runtime/evidence/iteration-0678/README.md) · [E0681](native-game-runtime/evidence/iteration-0679/README.md) · [E0682](native-game-runtime/evidence/iteration-0680/README.md) · [E0683](native-game-runtime/evidence/iteration-0681/README.md) · [E0684](native-game-runtime/evidence/iteration-0682/README.md) · [E0685](native-game-runtime/evidence/iteration-0683/README.md) · [E0686](native-game-runtime/evidence/iteration-0684/README.md) · [E0687](native-game-runtime/evidence/iteration-0685/README.md) · [E0688](native-game-runtime/evidence/iteration-0686/README.md) · [E0689](native-game-runtime/evidence/iteration-0687/README.md) · [E0690](native-game-runtime/evidence/iteration-0688/README.md) · [E0691](native-game-runtime/evidence/iteration-0689/README.md) · [E0692](native-game-runtime/evidence/iteration-0690/README.md) · [E0693](native-game-runtime/evidence/iteration-0691/README.md) · [E0694](native-game-runtime/evidence/iteration-0692/README.md) · [E0695](native-game-runtime/evidence/iteration-0693/README.md) · [E0696](native-game-runtime/evidence/iteration-0694/README.md) · [E0697](native-game-runtime/evidence/iteration-0695/README.md) · [E0698](native-game-runtime/evidence/iteration-0696/README.md) · [E0699](native-game-runtime/evidence/iteration-0697/README.md) · [E0700](native-game-runtime/evidence/iteration-0698/README.md) · [E0701](native-game-runtime/evidence/iteration-0699/README.md) · [E0702](native-game-runtime/evidence/iteration-0700/README.md) · [E0703](native-game-runtime/evidence/iteration-0701/README.md) · [E0704](native-game-runtime/evidence/iteration-0702/README.md) · [E0705](native-game-runtime/evidence/iteration-0703/README.md) · [E0706](native-game-runtime/evidence/iteration-0704/README.md) · [E0707](native-game-runtime/evidence/iteration-0705/README.md) · [E0708](native-game-runtime/evidence/iteration-0706/README.md) · [E0709](native-game-runtime/evidence/iteration-0707/README.md) · [E0710](native-game-runtime/evidence/iteration-0708/README.md) · [E0711](native-game-runtime/evidence/iteration-0709/README.md) · [E0712](native-game-runtime/evidence/iteration-0710/README.md) · [E0713](native-game-runtime/evidence/iteration-0711/README.md) · [E0714](native-game-runtime/evidence/iteration-0712/README.md) · [E0717](native-game-runtime/evidence/iteration-0715/README.md) · [E0722](native-game-runtime/evidence/iteration-0720/README.md) · [E0725](native-game-runtime/evidence/iteration-0723/README.md) · [E0728](native-game-runtime/evidence/iteration-0726/README.md) · [E0730](native-game-runtime/evidence/iteration-0728/README.md) · [E0733](native-game-runtime/evidence/iteration-0731/README.md)

<a id="s-interpolate"></a>

### CGAME · интерполяция и prediction

[Клиентская часть](#group-client) · PARTIAL · MEDIUM · вес 2 · оценка 0656 · сверка 0663

F `+---` A `+---` I `+???` V `++--` P `????`

- **Подтверждено.** Помимо движения игрока проверены соседние роли интерполяции опубликованных поз семи актёров в Training. За 200 кадров сверена 501 подача. Доступны 163 проверки согласованности границ с часами клиента.
- **Остаётся.** Проверить пропуск сетевых снимков, разрывы времени, смену владельца и карты, загрузку, восстановление и все стойки.
- **Ограничение.** Известны роли в смежных кадрах. Для двух промежуточных одиночных подач остаются границы времени, неизвестны точная доля и наличие следующего снимка. Нужна проверка видимого результата.
- **Зависимости.** [Серверные snapshots и передача состояния](#s-snapshot), [Клиент ENGINE · подключение и смена состояния](#s-client)
- **Исходники.** [cg_snapshot.c](../../src/cgame/cg_snapshot.c) · [cg_predict.c](../../src/cgame/cg_predict.c)
- **Материалы.** [client](native-game-runtime/CLIENT_STATUS.md) · [view](CLIENT_ARCHITECTURE_AUDIT.md) · [E0154](native-game-runtime/evidence/iteration-0152/README.md) · [E0607](native-game-runtime/evidence/iteration-0605/README.md) · [E0657](native-game-runtime/evidence/iteration-0655/README.md) · [E0658](native-game-runtime/evidence/iteration-0656/README.md) · [E0660](native-game-runtime/evidence/iteration-0658/README.md) · [E0665](native-game-runtime/evidence/iteration-0663/README.md)

<a id="s-input"></a>

### Windows, клавиатура, мышь и usercmd

[Клиентская часть](#group-client) · CANDIDATE · HIGH · вес 3 · оценка 0632 · сверка 0732

F `++--` A `+---` I `+---` V `++--` P `????`

- **Подтверждено.** Меню, штатная кнопка и управление Training работают в наблюдавшемся прохождении. Запрос привязки требует живого владельца клиента. В E0666 к 1358 прочитанным записям Training добавлены Tab и Enter в окне победы. Испытательный контроллер CGAME повторно прочитал 143 записи на следующей карте. Ограничитель E0667 сопоставляет полное имя карты. Все 1549 команд Training получили ответ, повторов на двух следующих картах не обнаружено. При новом экземпляре нейтральность всех кнопок ENGINE не измерена.
- **Остаётся.** Сверить скан-коды, паузу, блокировки, раскладки и все переназначения.
- **Ограничение.** Без согласованного патча клиента не связывается новый запрос CL_Cod1KeyBindingStartupQuery.
- **Зависимости.** [Cvar, CFG и привязки настроек](#s-config), [Клиент ENGINE · подключение и смена состояния](#s-client)
- **Исходники.** [win_input.c](../../src/win32/win_input.c) · [cl_input.c](../../src/client/cl_input.c) · [cl_cod1_keybinding.inc](../../src/client/cl_cod1_keybinding.inc)
- **Материалы.** [E0058](native-game-runtime/evidence/iteration-0056/README.md) · [E0583](native-game-runtime/evidence/iteration-0581/README.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0605](native-game-runtime/evidence/iteration-0603/README.md) · [E0657](native-game-runtime/evidence/iteration-0655/README.md) · [E0658](native-game-runtime/evidence/iteration-0656/README.md) · [E0660](native-game-runtime/evidence/iteration-0658/README.md) · [E0661](native-game-runtime/evidence/iteration-0659/README.md) · [E0662](native-game-runtime/evidence/iteration-0660/README.md) · [E0663](native-game-runtime/evidence/iteration-0661/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [E0667](native-game-runtime/evidence/iteration-0665/README.md) · [E0669](native-game-runtime/evidence/iteration-0667/README.md) · [E0671](native-game-runtime/evidence/iteration-0669/README.md) · [E0672](native-game-runtime/evidence/iteration-0670/README.md) · [E0673](native-game-runtime/evidence/iteration-0671/README.md) · [E0674](native-game-runtime/evidence/iteration-0672/README.md) · [E0725](native-game-runtime/evidence/iteration-0723/README.md) · [E0728](native-game-runtime/evidence/iteration-0726/README.md) · [E0733](native-game-runtime/evidence/iteration-0731/README.md) · [E0734](native-game-runtime/evidence/iteration-0732/README.md)

<a id="s-camera"></a>

### Камера, прицеливание и оружие от первого лица

[Клиентская часть](#group-client) · PARTIAL · MEDIUM · вес 2 · оценка 0632 · сверка 0632

F `+---` A `+---` I `+???` V `+???` P `????`

- **Подтверждено.** Есть расчёт вида, покачивания и положения оружия. Начальная камера наблюдалась в Training.
- **Остаётся.** Сопоставить углы, bob, sway, ADS и переходы стоек на одинаковом вводе.
- **Ограничение.** Нет равной последовательности ввода и положений камеры.
- **Зависимости.** [Windows, клавиатура, мышь и usercmd](#s-input), [CGAME · интерполяция и prediction](#s-interpolate)
- **Исходники.** [cg_view.c](../../src/cgame/cg_view.c) · [cg_cod1_sway.h](../../src/cgame/cg_cod1_sway.h) · [cg_cod1_viewmodel.h](../../src/cgame/cg_cod1_viewmodel.h)
- **Материалы.** [client](native-game-runtime/CLIENT_STATUS.md) · [view](CLIENT_ARCHITECTURE_AUDIT.md) · [E0062](native-game-runtime/evidence/iteration-0060/README.md) · [E0447](native-game-runtime/evidence/iteration-0445/README.md)

<a id="s-ui"></a>

### UI · меню, сложность и запуск миссии

[Клиентская часть](#group-client) · PARTIAL · HIGH · вес 3 · оценка 0632 · сверка 0664

F `++--` A `+---` I `+???` V `++--` P `????`

- **Подтверждено.** Подтверждены вход в Training из меню, дневник и штатные кнопки начала миссии.
- **Остаётся.** Проверить ветви профилей, возврат из паузы, повторное начало и загрузку.
- **Ограничение.** Закрыт только наблюдавшийся маршрут меню.
- **Зависимости.** [Клиент ENGINE · подключение и смена состояния](#s-client), [Windows, клавиатура, мышь и usercmd](#s-input)
- **Исходники.** [ui_main.c](../../src/ui/ui_main.c) · [ui_shared.c](../../src/ui/ui_shared.c) · [ui_cod1_resources.h](../../src/ui/ui_cod1_resources.h)
- **Материалы.** [E0062](native-game-runtime/evidence/iteration-0060/README.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0607](native-game-runtime/evidence/iteration-0605/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md)

<a id="s-hud"></a>

### Цели, компас, подсказки и HUD

[Клиентская часть](#group-client) · CANDIDATE · MEDIUM · вес 2 · оценка 0632 · сверка 0720

F `++--` A `+---` I `+---` V `++--` P `????`

- **Подтверждено.** Видны указатели Training. После отрисовки подтверждены состояние и ключ первой цели Pathfinder.
- **Остаётся.** Проверить приоритеты, время жизни и отрисовку остальных команд HUD и интерактивных подсказок.
- **Ограничение.** На Pathfinder нет сравнения пикселей с оригиналом.
- **Зависимости.** [CGAME · кадр и построение сцены](#s-cgame), [Цели миссии и сценарное продвижение](#s-objectives)
- **Исходники.** [cg_cod1_hud.h](../../src/cgame/cg_cod1_hud.h) · [cg_cod1_objectives.h](../../src/cgame/cg_cod1_objectives.h) · [cg_cod1_compass.h](../../src/cgame/cg_cod1_compass.h)
- **Материалы.** [E0062](native-game-runtime/evidence/iteration-0060/README.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0607](native-game-runtime/evidence/iteration-0605/README.md) · [E0722](native-game-runtime/evidence/iteration-0720/README.md)

<a id="s-localization"></a>

### StringEd, язык и локализованные строки

[Клиентская часть](#group-client) · PARTIAL · MEDIUM · вес 2 · оценка 0632 · сверка 0632

F `+---` A `+---` I `????` V `????` P `????`

- **Подтверждено.** Исследованы язык и хранилище, проверен отдельный каталог StringEd с исходными ресурсами.
- **Остаётся.** Сопоставить весь поиск и приоритет пакетов, меню, шрифты и язык при перезапуске.
- **Ограничение.** Порядок выбора локализованных архивов не закрыт.
- **Зависимости.** [Файловая система, PK3 и потоки](#s-fs), [Cvar, CFG и привязки настроек](#s-config)
- **Исходники.** [files.c](../../src/qcommon/files.c) · [ui_cod1_resources.h](../../src/ui/ui_cod1_resources.h)
- **Материалы.** [E0223](native-game-runtime/evidence/iteration-0221/README.md) · [E0224](native-game-runtime/evidence/iteration-0222/README.md) · [E0225](native-game-runtime/evidence/iteration-0223/README.md) · [E0226](native-game-runtime/evidence/iteration-0224/README.md) · [fs](native-game-runtime/FILESYSTEM_STATUS.md)

<a id="s-cinematic"></a>

### Видео, титры и видеовставки

[Клиентская часть](#group-client) · RESEARCH · LOW · вес 1 · оценка 0632 · сверка 0632

F `????` A `????` I `????` V `????` P `????`

- **Подтверждено.** Найден путь воспроизведения клиента. Брифинг us_intro отдельно подтверждён как сценарное событие.
- **Остаётся.** Определить соответствие видеодекодера, синхронизации, пропуска и смены карты.
- **Ограничение.** Прохождение брифинга не подтверждает видеодекодер.
- **Зависимости.** [Клиент ENGINE · подключение и смена состояния](#s-client), [Файловая система, PK3 и потоки](#s-fs)
- **Исходники.** [cl_cin.c](../../src/client/cl_cin.c)
- **Материалы.** [client](native-game-runtime/CLIENT_STATUS.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md)

<a id="s-actor"></a>

### Actor · создание, привязка и INIT

[NPC AI](#group-ai) · CANDIDATE · HIGH · вес 3 · оценка 0632 · сверка 0732

F `++--` A `++--` I `+---` V `++--` P `????`

- **Подтверждено.** Обработаны размещённые и динамические актёры. Проверены выдача записи и возврат из INIT. E0685. После поворота NPC прошёл путь из семи точек, сменил бег на шаг и физически достиг узла. Завершение пути ещё открыто. E0686. Противник завершил первую пробежку, принял следующий setgoalnode и выбрал видимого игрока. Реакция после обнаружения ещё открыта. E0687. После обнаружения игрока состояние 4 передало управление состоянию 2. Сохранены потоки, запущенные до возврата combat::main. Проверка выстрела дошла до запроса tag_flash. E0688. На Pathfinder противник прошёл проверку линии огня, сменил стойку и повернулся к игроку. После SetAnimKnob получена команда SetAimAnims с шестью узлами. E0689. Противник на Pathfinder применил шесть весов прицела к текущему XAnim, перешёл из боевой стойки на бег и получил от ShootRunningVolley команду shoot с целью-игроком. Выстрел пока не выполнен. E0690. Противник сохраняет выбранного игрока во время смены цели GSC, следует к узлу при краткой потере видимости и рассчитывает выстрел из оружия на ходу. На Pathfinder луч достиг игрока. В этом проходе повреждение и событие выстрела ещё не переданы. E0691. В Pathfinder подтверждены выстрел из kar98k, нелетальное попадание в игрока, продолжение трассы и работа отдельного потока lookAtTarget. Встреча ещё не завершена. E0692. В ранней встрече Pathfinder противник ложится, поворачивает, встаёт на колено и повторяет выстрелы. Возврат из прерванного перехода дошёл до действия 202. Поиск цели и поворот после остановки ещё открыты. E0693. В Pathfinder противник выбирает направление после остановки, продолжает путь по GSC и перестраивает маршрут у стены. В одном прогоне зафиксированы 52 выстрела и четыре попадания. Смертельный урон ещё останавливает игру. E0694. Противник в Pathfinder выбрал боковое смещение при перекрытой линии огня. Через 650 мс линия огня открылась. Поиск пути к укрытию из GSC прошёл проверку на восьми запросах. Занятие укрытия ещё не подтверждено. E0695. На Pathfinder противник дошёл до запасного поиска, сменил позицию и снова получил линию огня. При выборе пригодного укрытия во время interruptPoint остаётся отказ. Прохождение дальше не подтверждено. E0696. На Pathfinder противник прошёл прерывание перезарядки, продолжил бой и выбрал бросок гранаты. На 63 350 мс проверка игрового мира отклонила гранату. Переход в укрытие проверен отдельно. E0697. В Pathfinder боец 178 выбрал укрытие 153, дважды подтвердил выбор и дошёл до остановки. Добавлена передача узла в GSC. В последующих прогонах повторный вход в эту ветвь на карте ещё не получен. E0698. Боец 178 дошёл до укрытия 153, возобновил стрельбу и смертельно ранил игрока. Проверен переход к команде открытия экрана смерти. E0699. В Pathfinder подтверждены попадания по скелету, урон по зонам и продолжение GSC после смертельного попадания. Переход контроллера к состоянию 6 остаётся открытым. E0700. В Pathfinder боец начал animscripts/death, изменил коллизию и вышел из команды. Игрок дошёл до диалога часовых. Проверена остановка из-за независимой мимики. E0701. Видна модель после смертельного попадания. Игрок подобрал вещмешок и вошёл в бункер. Оба часовых начали реагировать, один сменил позу, второй остановился при выходе из сценарной анимации. E0702. Оба часовых в бункере вышли из сцены с шахматами и выбрали игрока целью. GAME применяет сохранённые координаты без назначения фиктивного узла. E0703. В бункере на Pathfinder оба часовых открыли огонь. Выстрел 537 прошёл проверку модели 536 во время обработки GSC. Остаётся обход соседа. E0704. Pathfinder. После подбора снаряжения игрок смертельно ранил 537 до выхода из сценки. Следующий кадр отклонил смену состояния. Интегрированы обход соседа и проверка союзника. E0705. В бункере сценарный охранник погиб за шахматами. Второй остался в бою и в route192 тоже получил смертельное попадание. Разбор его анимации прерван в phase6. E0706. В прямом запуске Pathfinder игрок убил часового и обоих охранников, пережил взрыв, взял аптечку и активировал start_wave. Оригинальный enemy_waves не нашёл trigger_friendlychain по script_chain. E0707. Пули игрока активируют объём у стола. Подтверждены смена шахматной анимации на fight, выход охранника в бой и поражение игрока гранатой. E0708. Контроллер принимает команды лица и перехода на бег в фазе сценарных событий. Устранены неверная форма запроса видимости и отказ чтения команды погибшего актёра. E0709. После боя в бункере сработали start_wave и цепочка 100. Игрок дошёл до маяка и вызвал trigger_use. В fast_truck отсутствует объект транспорта. Проверка связей навигации ускорена. E0710. Разобраны пять запусков у дерева. Проверены раннее попадание в голову, четыре удара и обмен оружия. На отдельной сборке машина с водителем дошла до конца пути. E0711. Убраны остановки при удалении водителя и грузовика, смене хвата и замене цели в движении. Проверены раннее попадание в голову, переход к бункеру и стрельба из укрытий. E0712. Проверены смерть и ранение часового с возвратом к бою, проезд грузовиков и установка маяка. После вызова автосохранения остановка на анимации самолёта. E0714. Проверены мимика после ранения, учёт переданных тел и чтение положения оружия при смене боевого потока. В 339 игрок прошёл бункер и установил маяк. Опубликован E0714 Lite для Windows x86. E0718. После маяка у трёх новых противников подтверждены разные цели и движение к укрытиям. Обновлены выбор цели до и после INIT, расчёт пути, остановка при встречном движении и чтение позы перед гибелью. Два запуска Lite прошли до активации цели 3 со стрельбой и с гранатой. Полное прохождение не подтверждено. E0719. После высадки бойцы расходятся, меняют противника и сохраняют точку в строю при движении к укрытию. В прогоне 440 появился стрелок у окна. В двух запусках Lite без god проверены установка маяка и начало цели 3. Сокращено время подготовки предметов. E0720. Исправлена остановка E0719 у укрытия 139. В Pathfinder две проверки Lite без god дошли до цели 3. После высадки бойцы ищут линию огня и стреляют. У стрелка в окне проверены 40 поз до контакта пули с бойцом другой команды. E0733. E0733. Исправлен отказ getKeyBinding при отрицательном идентификаторе сервера. Проверена загрузка и высадка на Windows с точным номером из журнала DroidDeck. Исправлен обход погибшего бойца.
- **Остаётся.** Обобщить все профили спавнеров, наследование, повторную выдачу и удаление.
- **Ограничение.** Начальная постановка 178 проходит. Следующий выбор с назначенной целью требует штатного завершения сценарной анимации и передачи в Think.
- **Зависимости.** [GAME · сущности и жизненный цикл уровня](#s-game), [Владелец программы карты, session и INIT](#s-bootstrap)
- **Исходники.** [g_cod1_actor_spawn_factory.inc](../../src/game/gsc_host/g_cod1_actor_spawn_factory.inc) · [g_cod1_actor_spawn_allocation.inc](../../src/game/gsc_host/g_cod1_actor_spawn_allocation.inc)
- **Материалы.** [npc](native-npc-ai/NPC_AI_SYSTEM_INVENTORY.json) · [E0564](native-game-runtime/evidence/iteration-0562/README.md) · [E0572](native-game-runtime/evidence/iteration-0570/README.md) · [E0604](native-game-runtime/evidence/iteration-0602/README.md) · [E0631](native-game-runtime/evidence/iteration-0629/README.md) · [E0636](native-game-runtime/evidence/iteration-0634/README.md) · [E0637](native-game-runtime/evidence/iteration-0635/README.md) · [E0638](native-game-runtime/evidence/iteration-0636/README.md) · [E0639](native-game-runtime/evidence/iteration-0637/README.md) · [E0641](native-game-runtime/evidence/iteration-0639/README.md) · [E0642](native-game-runtime/evidence/iteration-0640/README.md) · [E0646](native-game-runtime/evidence/iteration-0644/README.md) · [E0647](native-game-runtime/evidence/iteration-0645/README.md) · [E0648](native-game-runtime/evidence/iteration-0646/README.md) · [E0649](native-game-runtime/evidence/iteration-0647/README.md) · [E0655](native-game-runtime/evidence/iteration-0653/README.md) · [E0656](native-game-runtime/evidence/iteration-0654/README.md) · [E0657](native-game-runtime/evidence/iteration-0655/README.md) · [E0658](native-game-runtime/evidence/iteration-0656/README.md) · [E0659](native-game-runtime/evidence/iteration-0657/README.md) · [E0660](native-game-runtime/evidence/iteration-0658/README.md) · [E0661](native-game-runtime/evidence/iteration-0659/README.md) · [E0662](native-game-runtime/evidence/iteration-0660/README.md) · [E0663](native-game-runtime/evidence/iteration-0661/README.md) · [E0664](native-game-runtime/evidence/iteration-0662/README.md) · [E0665](native-game-runtime/evidence/iteration-0663/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [DR.M50](../deferred-research/cases/M50/HANDOFF.md) · [DR.E0570](../deferred-research/cases/E0570/HANDOFF.md) · [DR.E0630](../deferred-research/cases/E0630/HANDOFF.md) · [E0669](native-game-runtime/evidence/iteration-0667/README.md) · [E0670](native-game-runtime/evidence/iteration-0668/README.md) · [E0671](native-game-runtime/evidence/iteration-0669/README.md) · [E0672](native-game-runtime/evidence/iteration-0670/README.md) · [E0673](native-game-runtime/evidence/iteration-0671/README.md) · [E0674](native-game-runtime/evidence/iteration-0672/README.md) · [E0675](native-game-runtime/evidence/iteration-0673/README.md) · [E0676](native-game-runtime/evidence/iteration-0674/README.md) · [E0677](native-game-runtime/evidence/iteration-0675/README.md) · [E0678](native-game-runtime/evidence/iteration-0676/README.md) · [E0679](native-game-runtime/evidence/iteration-0677/README.md) · [E0680](native-game-runtime/evidence/iteration-0678/README.md) · [E0681](native-game-runtime/evidence/iteration-0679/README.md) · [E0682](native-game-runtime/evidence/iteration-0680/README.md) · [E0683](native-game-runtime/evidence/iteration-0681/README.md) · [E0684](native-game-runtime/evidence/iteration-0682/README.md) · [E0685](native-game-runtime/evidence/iteration-0683/README.md) · [E0686](native-game-runtime/evidence/iteration-0684/README.md) · [E0687](native-game-runtime/evidence/iteration-0685/README.md) · [E0688](native-game-runtime/evidence/iteration-0686/README.md) · [E0689](native-game-runtime/evidence/iteration-0687/README.md) · [E0690](native-game-runtime/evidence/iteration-0688/README.md) · [E0691](native-game-runtime/evidence/iteration-0689/README.md) · [E0692](native-game-runtime/evidence/iteration-0690/README.md) · [E0693](native-game-runtime/evidence/iteration-0691/README.md) · [E0694](native-game-runtime/evidence/iteration-0692/README.md) · [E0695](native-game-runtime/evidence/iteration-0693/README.md) · [E0696](native-game-runtime/evidence/iteration-0694/README.md) · [E0697](native-game-runtime/evidence/iteration-0695/README.md) · [E0698](native-game-runtime/evidence/iteration-0696/README.md) · [E0699](native-game-runtime/evidence/iteration-0697/README.md) · [E0700](native-game-runtime/evidence/iteration-0698/README.md) · [E0701](native-game-runtime/evidence/iteration-0699/README.md) · [E0702](native-game-runtime/evidence/iteration-0700/README.md) · [E0703](native-game-runtime/evidence/iteration-0701/README.md) · [E0704](native-game-runtime/evidence/iteration-0702/README.md) · [E0705](native-game-runtime/evidence/iteration-0703/README.md) · [E0706](native-game-runtime/evidence/iteration-0704/README.md) · [E0707](native-game-runtime/evidence/iteration-0705/README.md) · [E0708](native-game-runtime/evidence/iteration-0706/README.md) · [E0709](native-game-runtime/evidence/iteration-0707/README.md) · [E0710](native-game-runtime/evidence/iteration-0708/README.md) · [E0711](native-game-runtime/evidence/iteration-0709/README.md) · [E0712](native-game-runtime/evidence/iteration-0710/README.md) · [E0713](native-game-runtime/evidence/iteration-0711/README.md) · [E0714](native-game-runtime/evidence/iteration-0712/README.md) · [E0715](native-game-runtime/evidence/iteration-0713/README.md) · [E0716](native-game-runtime/evidence/iteration-0714/README.md) · [E0717](native-game-runtime/evidence/iteration-0715/README.md) · [E0718](native-game-runtime/evidence/iteration-0716/README.md) · [E0719](native-game-runtime/evidence/iteration-0717/README.md) · [E0720](native-game-runtime/evidence/iteration-0718/README.md) · [E0721](native-game-runtime/evidence/iteration-0719/README.md) · [E0722](native-game-runtime/evidence/iteration-0720/README.md) · [E0723](native-game-runtime/evidence/iteration-0721/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md) · [E0725](native-game-runtime/evidence/iteration-0723/README.md) · [E0726](native-game-runtime/evidence/iteration-0724/README.md) · [E0727](native-game-runtime/evidence/iteration-0725/README.md) · [E0728](native-game-runtime/evidence/iteration-0726/README.md) · [E0729](native-game-runtime/evidence/iteration-0727/README.md) · [E0730](native-game-runtime/evidence/iteration-0728/README.md) · [E0731](native-game-runtime/evidence/iteration-0729/README.md) · [E0732](native-game-runtime/evidence/iteration-0730/README.md) · [E0733](native-game-runtime/evidence/iteration-0731/README.md) · [E0734](native-game-runtime/evidence/iteration-0732/README.md)

<a id="s-sentient"></a>

### Sentient · состояние, команды и память

[NPC AI](#group-ai) · CANDIDATE · HIGH · вес 3 · оценка 0645 · сверка 0731

F `++--` A `++--` I `+---` V `++??` P `????`

- **Подтверждено.** Восстановлены отдельные поля команды, радиус цели, ссылки и сроки наблюдения. В E0646 в пустом пути координаты обычного узла и признак близости меняются при самой команде. В E0648 после применения позиции угол обновляется и при повторе в зависимости от признака размещённой записи.
- **Остаётся.** Сверить полный порядок обновления пар и перенос сведений между командами.
- **Ограничение.** При команде 996 на карте записана высота 15,773773 и угол 90°. Другой жизненный цикл, противник и память о нём не проверены.
- **Зависимости.** [Actor · создание, привязка и INIT](#s-actor)
- **Исходники.** [g_cod1_actor_observation.inc](../../src/game/gsc_host/g_cod1_actor_observation.inc) · [g_cod1_actor_goal.inc](../../src/game/gsc_host/g_cod1_actor_goal.inc)
- **Материалы.** [npc](native-npc-ai/NPC_AI_SYSTEM_INVENTORY.json) · [E0561](native-game-runtime/evidence/iteration-0559/README.md) · [E0565](native-game-runtime/evidence/iteration-0563/README.md) · [E0575](native-game-runtime/evidence/iteration-0573/README.md) · [E0627](native-game-runtime/evidence/iteration-0625/README.md) · [E0631](native-game-runtime/evidence/iteration-0629/README.md) · [E0645](native-game-runtime/evidence/iteration-0643/README.md) · [E0646](native-game-runtime/evidence/iteration-0644/README.md) · [E0647](native-game-runtime/evidence/iteration-0645/README.md) · [E0648](native-game-runtime/evidence/iteration-0646/README.md) · [E0649](native-game-runtime/evidence/iteration-0647/README.md) · [E0650](native-game-runtime/evidence/iteration-0648/README.md) · [E0651](native-game-runtime/evidence/iteration-0649/README.md) · [E0652](native-game-runtime/evidence/iteration-0650/README.md) · [E0653](native-game-runtime/evidence/iteration-0651/README.md) · [E0654](native-game-runtime/evidence/iteration-0652/README.md) · [E0655](native-game-runtime/evidence/iteration-0653/README.md) · [E0656](native-game-runtime/evidence/iteration-0654/README.md) · [E0659](native-game-runtime/evidence/iteration-0657/README.md) · [E0664](native-game-runtime/evidence/iteration-0662/README.md) · [E0671](native-game-runtime/evidence/iteration-0669/README.md) · [E0717](native-game-runtime/evidence/iteration-0715/README.md) · [E0718](native-game-runtime/evidence/iteration-0716/README.md) · [E0719](native-game-runtime/evidence/iteration-0717/README.md) · [E0720](native-game-runtime/evidence/iteration-0718/README.md) · [E0723](native-game-runtime/evidence/iteration-0721/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md) · [E0725](native-game-runtime/evidence/iteration-0723/README.md) · [E0726](native-game-runtime/evidence/iteration-0724/README.md) · [E0727](native-game-runtime/evidence/iteration-0725/README.md) · [E0728](native-game-runtime/evidence/iteration-0726/README.md) · [E0729](native-game-runtime/evidence/iteration-0727/README.md) · [E0730](native-game-runtime/evidence/iteration-0728/README.md) · [E0731](native-game-runtime/evidence/iteration-0729/README.md) · [E0732](native-game-runtime/evidence/iteration-0730/README.md) · [E0733](native-game-runtime/evidence/iteration-0731/README.md)

<a id="s-think"></a>

### NPC AI · Think и порядок обработки

[NPC AI](#group-ai) · CANDIDATE · HIGH · вес 3 · оценка 0632 · сверка 0732

F `+---` A `+---` I `+---` V `+---` P `????`

- **Подтверждено.** В E0659 обработчик сущности достигает проверки срока в том же кадре после INIT. В прямом вызове сохранены 17 полей владельца через ScriptRun и та же задача INIT. После проверки записи, движения и связи в обеих точках MAIN у этой сущности отсутствует.
- **Остаётся.** Свести GscTestTurretFrame, общий цикл сущностей, повторный вход и поведение после RESUME4.
- **Ограничение.** Поколение VM равно нулю, старый nextthink равен нулю, срок +1A4 уже наступил. Нужны реальное решение, отдельное право на первоначальную обработку, проверка контактов и завершение после RESUME4.
- **Зависимости.** [Actor · создание, привязка и INIT](#s-actor), [Серверный кадр и планировщик GAME](#s-server), [GSC · R237, ожидания и продолжение кадра](#s-scheduler), [Cvar, CFG и привязки настроек](#s-config), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](#s-entity-lifetime)
- **Исходники.** [g_cod1_native_thread_frame.inc](../../src/game/gsc_host/g_cod1_native_thread_frame.inc) · [g_cod1_actor_face_frame.inc](../../src/game/gsc_host/g_cod1_actor_face_frame.inc)
- **Материалы.** [actors](ACTOR_ARCHITECTURE_AUDIT.md) · [perf](native-npc-ai/NPC_AI_PERFORMANCE.md) · [E0314](native-game-runtime/evidence/iteration-0312/README.md) · [E0619](native-game-runtime/evidence/iteration-0617/README.md) · [E0631](native-game-runtime/evidence/iteration-0629/README.md) · [E0635](native-game-runtime/evidence/iteration-0633/README.md) · [E0642](native-game-runtime/evidence/iteration-0640/README.md) · [E0644](native-game-runtime/evidence/iteration-0642/README.md) · [E0645](native-game-runtime/evidence/iteration-0643/README.md) · [E0647](native-game-runtime/evidence/iteration-0645/README.md) · [E0649](native-game-runtime/evidence/iteration-0647/README.md) · [E0650](native-game-runtime/evidence/iteration-0648/README.md) · [E0651](native-game-runtime/evidence/iteration-0649/README.md) · [E0652](native-game-runtime/evidence/iteration-0650/README.md) · [E0653](native-game-runtime/evidence/iteration-0651/README.md) · [E0654](native-game-runtime/evidence/iteration-0652/README.md) · [E0655](native-game-runtime/evidence/iteration-0653/README.md) · [E0656](native-game-runtime/evidence/iteration-0654/README.md) · [E0657](native-game-runtime/evidence/iteration-0655/README.md) · [E0658](native-game-runtime/evidence/iteration-0656/README.md) · [E0659](native-game-runtime/evidence/iteration-0657/README.md) · [E0660](native-game-runtime/evidence/iteration-0658/README.md) · [E0664](native-game-runtime/evidence/iteration-0662/README.md) · [E0665](native-game-runtime/evidence/iteration-0663/README.md) · [DR.X59](../deferred-research/cases/X59/HANDOFF.md) · [DR.M69](../deferred-research/cases/M69/HANDOFF.md) · [DR.X40](../deferred-research/cases/X40/HANDOFF.md) · [E0679](native-game-runtime/evidence/iteration-0677/README.md) · [E0680](native-game-runtime/evidence/iteration-0678/README.md) · [E0681](native-game-runtime/evidence/iteration-0679/README.md) · [E0682](native-game-runtime/evidence/iteration-0680/README.md) · [E0683](native-game-runtime/evidence/iteration-0681/README.md) · [E0684](native-game-runtime/evidence/iteration-0682/README.md) · [E0685](native-game-runtime/evidence/iteration-0683/README.md) · [E0686](native-game-runtime/evidence/iteration-0684/README.md) · [E0687](native-game-runtime/evidence/iteration-0685/README.md) · [E0688](native-game-runtime/evidence/iteration-0686/README.md) · [E0689](native-game-runtime/evidence/iteration-0687/README.md) · [E0690](native-game-runtime/evidence/iteration-0688/README.md) · [E0691](native-game-runtime/evidence/iteration-0689/README.md) · [E0692](native-game-runtime/evidence/iteration-0690/README.md) · [E0693](native-game-runtime/evidence/iteration-0691/README.md) · [E0694](native-game-runtime/evidence/iteration-0692/README.md) · [E0695](native-game-runtime/evidence/iteration-0693/README.md) · [E0696](native-game-runtime/evidence/iteration-0694/README.md) · [E0697](native-game-runtime/evidence/iteration-0695/README.md) · [E0698](native-game-runtime/evidence/iteration-0696/README.md) · [E0699](native-game-runtime/evidence/iteration-0697/README.md) · [E0700](native-game-runtime/evidence/iteration-0698/README.md) · [E0701](native-game-runtime/evidence/iteration-0699/README.md) · [E0702](native-game-runtime/evidence/iteration-0700/README.md) · [E0703](native-game-runtime/evidence/iteration-0701/README.md) · [E0704](native-game-runtime/evidence/iteration-0702/README.md) · [E0705](native-game-runtime/evidence/iteration-0703/README.md) · [E0706](native-game-runtime/evidence/iteration-0704/README.md) · [E0707](native-game-runtime/evidence/iteration-0705/README.md) · [E0708](native-game-runtime/evidence/iteration-0706/README.md) · [E0709](native-game-runtime/evidence/iteration-0707/README.md) · [E0710](native-game-runtime/evidence/iteration-0708/README.md) · [E0711](native-game-runtime/evidence/iteration-0709/README.md) · [E0712](native-game-runtime/evidence/iteration-0710/README.md) · [E0723](native-game-runtime/evidence/iteration-0721/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md) · [E0725](native-game-runtime/evidence/iteration-0723/README.md) · [E0726](native-game-runtime/evidence/iteration-0724/README.md) · [E0727](native-game-runtime/evidence/iteration-0725/README.md) · [E0728](native-game-runtime/evidence/iteration-0726/README.md) · [E0729](native-game-runtime/evidence/iteration-0727/README.md) · [E0730](native-game-runtime/evidence/iteration-0728/README.md) · [E0731](native-game-runtime/evidence/iteration-0729/README.md) · [E0732](native-game-runtime/evidence/iteration-0730/README.md) · [E0733](native-game-runtime/evidence/iteration-0731/README.md) · [E0734](native-game-runtime/evidence/iteration-0732/README.md)

<a id="s-state"></a>

### NPC AI · стек состояний и контроллеры

[NPC AI](#group-ai) · CANDIDATE · HIGH · вес 3 · оценка 0633 · сверка 0731

F `++--` A `++--` I `+---` V `++--` P `????`

- **Подтверждено.** Прослежены 4→9, 9→9 и возврат в 4. В Pathfinder E0644 видны завершение 912 и освобождение на следующем тике с последним назначением и прежним MAIN.
- **Остаётся.** Продолжить базовый Think после возврата, состояния 8 и 10 и другие переходы.
- **Ограничение.** В первые 140 тактов нет выбора источника. После возврата из 9 требуется работа 4 до закрытия того же такта. В 24800 мс сохраняется отказ по resumed4.
- **Зависимости.** [NPC AI · Think и порядок обработки](#s-think), [Sentient · состояние, команды и память](#s-sentient), [Навигация · поиск пути и цель](#s-route), [Выбор противника и оценка угроз](#s-threat)
- **Исходники.** [g_cod1_actor_scripted_controller.inc](../../src/game/gsc_host/g_cod1_actor_scripted_controller.inc) · [g_cod1_actor_scripted_queue.inc](../../src/game/gsc_host/g_cod1_actor_scripted_queue.inc)
- **Материалы.** [npc](native-npc-ai/NPC_AI_SYSTEM_INVENTORY.json) · [E0614](native-game-runtime/evidence/iteration-0612/README.md) · [E0631](native-game-runtime/evidence/iteration-0629/README.md) · [E0633](native-game-runtime/evidence/iteration-0631/README.md) · [E0634](native-game-runtime/evidence/iteration-0632/README.md) · [E0635](native-game-runtime/evidence/iteration-0633/README.md) · [E0636](native-game-runtime/evidence/iteration-0634/README.md) · [E0637](native-game-runtime/evidence/iteration-0635/README.md) · [E0638](native-game-runtime/evidence/iteration-0636/README.md) · [E0639](native-game-runtime/evidence/iteration-0637/README.md) · [E0641](native-game-runtime/evidence/iteration-0639/README.md) · [E0642](native-game-runtime/evidence/iteration-0640/README.md) · [E0643](native-game-runtime/evidence/iteration-0641/README.md) · [E0644](native-game-runtime/evidence/iteration-0642/README.md) · [E0645](native-game-runtime/evidence/iteration-0643/README.md) · [E0646](native-game-runtime/evidence/iteration-0644/README.md) · [E0647](native-game-runtime/evidence/iteration-0645/README.md) · [E0648](native-game-runtime/evidence/iteration-0646/README.md) · [E0649](native-game-runtime/evidence/iteration-0647/README.md) · [E0650](native-game-runtime/evidence/iteration-0648/README.md) · [E0651](native-game-runtime/evidence/iteration-0649/README.md) · [E0652](native-game-runtime/evidence/iteration-0650/README.md) · [E0653](native-game-runtime/evidence/iteration-0651/README.md) · [E0654](native-game-runtime/evidence/iteration-0652/README.md) · [E0655](native-game-runtime/evidence/iteration-0653/README.md) · [E0656](native-game-runtime/evidence/iteration-0654/README.md) · [E0657](native-game-runtime/evidence/iteration-0655/README.md) · [E0658](native-game-runtime/evidence/iteration-0656/README.md) · [E0659](native-game-runtime/evidence/iteration-0657/README.md) · [E0660](native-game-runtime/evidence/iteration-0658/README.md) · [E0661](native-game-runtime/evidence/iteration-0659/README.md) · [E0662](native-game-runtime/evidence/iteration-0660/README.md) · [E0663](native-game-runtime/evidence/iteration-0661/README.md) · [E0664](native-game-runtime/evidence/iteration-0662/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [DR.E0579](../deferred-research/cases/E0579/HANDOFF.md) · [DR.E0630](../deferred-research/cases/E0630/HANDOFF.md) · [E0673](native-game-runtime/evidence/iteration-0671/README.md) · [E0723](native-game-runtime/evidence/iteration-0721/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md) · [E0725](native-game-runtime/evidence/iteration-0723/README.md) · [E0726](native-game-runtime/evidence/iteration-0724/README.md) · [E0727](native-game-runtime/evidence/iteration-0725/README.md) · [E0728](native-game-runtime/evidence/iteration-0726/README.md) · [E0729](native-game-runtime/evidence/iteration-0727/README.md) · [E0730](native-game-runtime/evidence/iteration-0728/README.md) · [E0731](native-game-runtime/evidence/iteration-0729/README.md) · [E0732](native-game-runtime/evidence/iteration-0730/README.md) · [E0733](native-game-runtime/evidence/iteration-0731/README.md)

<a id="s-vision"></a>

### Восприятие · глаза, сектор и видимость

[NPC AI](#group-ai) · CANDIDATE · HIGH · вес 3 · оценка 0657 · сверка 0718

F `++--` A `++--` I `+---` V `+++-` P `????`

- **Подтверждено.** Голова, положение игрока, сектор и туман проверены в двух фазах жизни контроллера 178. В E0659 на 1150 мс при INIT и E0655 в 1200 мс при первом завершённом такте расчёт дал отрицательную проекцию для разных положений игрока.
- **Остаётся.** Проверить прочие пары, наклоны, препятствия и смену состава модели в бою.
- **Ограничение.** На INIT вычислена локальная строка. Нужны разрешённые запись, положительная трассировка и обработка смены цели.
- **Зависимости.** [Sentient · состояние, команды и память](#s-sentient), [ENGINE · point sight и кеш видимости](#s-sight-query), [DObj · скелет, кости и теги](#s-dobj), [Игрок · состояние и управление](#s-player)
- **Исходники.** [g_cod1_actor_observation.inc](../../src/game/gsc_host/g_cod1_actor_observation.inc) · [cod1_actor_tags14.h](../../src/qcommon/cod1_actor_tags14.h)
- **Материалы.** [E0573](native-game-runtime/evidence/iteration-0571/README.md) · [E0574](native-game-runtime/evidence/iteration-0572/README.md) · [E0618](native-game-runtime/evidence/iteration-0616/README.md) · [E0628](native-game-runtime/evidence/iteration-0626/README.md) · [E0631](native-game-runtime/evidence/iteration-0629/README.md) · [E0652](native-game-runtime/evidence/iteration-0650/README.md) · [E0653](native-game-runtime/evidence/iteration-0651/README.md) · [E0654](native-game-runtime/evidence/iteration-0652/README.md) · [E0655](native-game-runtime/evidence/iteration-0653/README.md) · [E0656](native-game-runtime/evidence/iteration-0654/README.md) · [E0659](native-game-runtime/evidence/iteration-0657/README.md) · [E0664](native-game-runtime/evidence/iteration-0662/README.md) · [DR.M50](../deferred-research/cases/M50/HANDOFF.md) · [E0671](native-game-runtime/evidence/iteration-0669/README.md) · [E0717](native-game-runtime/evidence/iteration-0715/README.md) · [E0718](native-game-runtime/evidence/iteration-0716/README.md) · [E0719](native-game-runtime/evidence/iteration-0717/README.md) · [E0720](native-game-runtime/evidence/iteration-0718/README.md)

<a id="s-hearing"></a>

### Восприятие · слух и источники шума

[NPC AI](#group-ai) · RESEARCH · LOW · вес 2 · оценка 0632 · сверка 0632

F `????` A `????` I `????` V `????` P `????`

- **Подтверждено.** Разделены наблюдения Sentient и воспроизведение звука. Путь слышимости NPC предстоит выделить.
- **Остаётся.** Установить источники игрового шума, радиусы, фильтры, память и реакцию.
- **Ограничение.** Слышимый микс не доказывает реакцию NPC.
- **Зависимости.** [Sentient · состояние, команды и память](#s-sentient), [GSC · notify, waittill, endon и полезная нагрузка](#s-events)
- **Исходники.** [g_cod1_actor_observation.inc](../../src/game/gsc_host/g_cod1_actor_observation.inc) · [g_cod1_script_sound_host.inc](../../src/game/gsc_host/g_cod1_script_sound_host.inc)
- **Материалы.** [npc](native-npc-ai/NPC_AI_SYSTEM_INVENTORY.json) · [deps](native-npc-ai/NPC_AI_DEPENDENCIES.md) · [E0573](native-game-runtime/evidence/iteration-0571/README.md)

<a id="s-threat"></a>

### Выбор противника и оценка угроз

[NPC AI](#group-ai) · CANDIDATE · HIGH · вес 3 · оценка 0632 · сверка 0722

F `++--` A `++--` I `----` V `++--` P `????`

- **Подтверждено.** На стенде проверены удержание, смена и очистка противника. В игре цель сохранена после обновления. E0671. В 77/59 снятие цели независимо обслуживает текущего и предпочитаемого врагов. Истечение и удаление разделены.
- **Остаётся.** Подключить проверку соседних узлов для скрытого противника и остальные боевые ветви.
- **Ограничение.** Проверка близкой скрытой цели требует текущего владельца графа.
- **Зависимости.** [Восприятие · глаза, сектор и видимость](#s-vision), [PathNodes · граф, видимость и связи](#s-nodes), [Sentient · состояние, команды и память](#s-sentient)
- **Исходники.** [g_cod1_actor_observation.inc](../../src/game/gsc_host/g_cod1_actor_observation.inc) · [g_cod1_node_graph_stage.inc](../../src/game/g_cod1_node_graph_stage.inc)
- **Материалы.** [E0575](native-game-runtime/evidence/iteration-0573/README.md) · [E0627](native-game-runtime/evidence/iteration-0625/README.md) · [E0628](native-game-runtime/evidence/iteration-0626/README.md) · [E0631](native-game-runtime/evidence/iteration-0629/README.md) · [E0652](native-game-runtime/evidence/iteration-0650/README.md) · [E0653](native-game-runtime/evidence/iteration-0651/README.md) · [E0654](native-game-runtime/evidence/iteration-0652/README.md) · [E0655](native-game-runtime/evidence/iteration-0653/README.md) · [E0659](native-game-runtime/evidence/iteration-0657/README.md) · [E0671](native-game-runtime/evidence/iteration-0669/README.md) · [E0718](native-game-runtime/evidence/iteration-0716/README.md) · [E0719](native-game-runtime/evidence/iteration-0717/README.md) · [E0720](native-game-runtime/evidence/iteration-0718/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md)

<a id="s-squad"></a>

### Группы и координация NPC

[NPC AI](#group-ai) · CANDIDATE · MEDIUM · вес 2 · оценка 0632 · сверка 0722

F `+---` A `+---` I `+---` V `????` P `????`

- **Подтверждено.** Есть массивы спавнеров и отдельные случаи передачи наблюдения союзникам. E0717. После включения маяка четверо десантников получили разные цели рядом с игроком. Двое обошли друг друга. Первый противник проверил четырёх союзников. Вторая точка появления вызвала проверку видимости до INIT. Вышел архив E0717 Lite.
- **Остаётся.** Сверить принятие групповых решений, роли, команды, обмен и удаление участника.
- **Ограничение.** Нет сквозного игрового подтверждения взаимодействия отряда.
- **Зависимости.** [Sentient · состояние, команды и память](#s-sentient), [GSC VM · задачи и кадры вызова](#s-vm)
- **Исходники.** [gsc_vm_spawner_team_arrays.inc](../../src/game/cod1_gsc/gsc_vm_spawner_team_arrays.inc) · [g_cod1_actor_observation.inc](../../src/game/gsc_host/g_cod1_actor_observation.inc)
- **Материалы.** [npc](native-npc-ai/NPC_AI_SYSTEM_INVENTORY.json) · [E0564](native-game-runtime/evidence/iteration-0562/README.md) · [E0566](native-game-runtime/evidence/iteration-0564/README.md) · [E0627](native-game-runtime/evidence/iteration-0625/README.md) · [E0717](native-game-runtime/evidence/iteration-0715/README.md) · [E0718](native-game-runtime/evidence/iteration-0716/README.md) · [E0719](native-game-runtime/evidence/iteration-0717/README.md) · [E0720](native-game-runtime/evidence/iteration-0718/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md)

<a id="s-nodes"></a>

### PathNodes · граф, видимость и связи

[NPC AI](#group-ai) · CANDIDATE · HIGH · вес 3 · оценка 0632 · сверка 0729

F `++--` A `++--` I `+---` V `++--` P `????`

- **Подтверждено.** Построен граф Pathfinder. Проверены публикация и позднее обновление связей. В E0648 поле origin читает физическую запись по сохранённому номеру. Обнуление типа не лишает её координат. E0677. Чтение origin использует опубликованный граф карты без зависимости от учебных целей. Проверены координаты шахмат и отсутствие позы актёра 178.
- **Остаётся.** Завершить все изменения занятости, блокировок и пересоздания при смене уровня.
- **Ограничение.** На 995–997 подтверждены размещение, обратные индексы и совпадение отбора с деревом. Нужны занятость, перестройка и другие карты.
- **Зависимости.** [BSP v59 и загрузка мира](#s-bsp), [CM и SV · формы, маски и трассировка](#s-collision)
- **Исходники.** [g_cod1_node_graph_stage.inc](../../src/game/g_cod1_node_graph_stage.inc) · [g_cod1_node_registry.inc](../../src/game/g_cod1_node_registry.inc) · [g_cod1_node_visibility.h](../../src/game/g_cod1_node_visibility.h)
- **Материалы.** [E0380](native-game-runtime/evidence/iteration-0378/README.md) · [E0545](native-game-runtime/evidence/iteration-0543/README.md) · [E0587](native-game-runtime/evidence/iteration-0585/README.md) · [E0590](native-game-runtime/evidence/iteration-0588/README.md) · [E0631](native-game-runtime/evidence/iteration-0629/README.md) · [E0642](native-game-runtime/evidence/iteration-0640/README.md) · [E0643](native-game-runtime/evidence/iteration-0641/README.md) · [E0644](native-game-runtime/evidence/iteration-0642/README.md) · [E0645](native-game-runtime/evidence/iteration-0643/README.md) · [E0646](native-game-runtime/evidence/iteration-0644/README.md) · [E0647](native-game-runtime/evidence/iteration-0645/README.md) · [E0648](native-game-runtime/evidence/iteration-0646/README.md) · [E0649](native-game-runtime/evidence/iteration-0647/README.md) · [E0677](native-game-runtime/evidence/iteration-0675/README.md) · [E0717](native-game-runtime/evidence/iteration-0715/README.md) · [E0718](native-game-runtime/evidence/iteration-0716/README.md) · [E0719](native-game-runtime/evidence/iteration-0717/README.md) · [E0720](native-game-runtime/evidence/iteration-0718/README.md) · [E0721](native-game-runtime/evidence/iteration-0719/README.md) · [E0722](native-game-runtime/evidence/iteration-0720/README.md) · [E0723](native-game-runtime/evidence/iteration-0721/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md) · [E0725](native-game-runtime/evidence/iteration-0723/README.md) · [E0726](native-game-runtime/evidence/iteration-0724/README.md) · [E0727](native-game-runtime/evidence/iteration-0725/README.md) · [E0728](native-game-runtime/evidence/iteration-0726/README.md) · [E0729](native-game-runtime/evidence/iteration-0727/README.md) · [E0730](native-game-runtime/evidence/iteration-0728/README.md) · [E0731](native-game-runtime/evidence/iteration-0729/README.md)

<a id="s-route"></a>

### Навигация · поиск пути и цель

[NPC AI](#group-ai) · PARTIAL · MEDIUM · вес 3 · оценка 0632 · сверка 0732

F `+---` A `+---` I `+---` V `+---` P `????`

- **Подтверждено.** Есть назначение цели, обход графа и прямое движение. Зафиксированы прибытия в Training.
- **Остаётся.** Сопоставить радиус прибытия и момент уведомления с оригиналом, преграды и перестроение.
- **Ограничение.** Условный расчёт прошёл от 96 до 1 на реальной топологии. Для обычной выдачи пути остаются допуск Think4, таймер, режим поиска, движения и препятствия.
- **Зависимости.** [PathNodes · граф, видимость и связи](#s-nodes), [Sentient · состояние, команды и память](#s-sentient)
- **Исходники.** [g_cod1_dynamic_path_graph.h](../../src/game/g_cod1_dynamic_path_graph.h) · [g_cod1_actor_goal.inc](../../src/game/gsc_host/g_cod1_actor_goal.inc)
- **Материалы.** [E0380](native-game-runtime/evidence/iteration-0378/README.md) · [E0561](native-game-runtime/evidence/iteration-0559/README.md) · [E0604](native-game-runtime/evidence/iteration-0602/README.md) · [npc](native-npc-ai/NPC_AI_SYSTEM_INVENTORY.json) · [E0642](native-game-runtime/evidence/iteration-0640/README.md) · [E0645](native-game-runtime/evidence/iteration-0643/README.md) · [E0646](native-game-runtime/evidence/iteration-0644/README.md) · [E0647](native-game-runtime/evidence/iteration-0645/README.md) · [E0648](native-game-runtime/evidence/iteration-0646/README.md) · [E0649](native-game-runtime/evidence/iteration-0647/README.md) · [E0650](native-game-runtime/evidence/iteration-0648/README.md) · [E0651](native-game-runtime/evidence/iteration-0649/README.md) · [E0652](native-game-runtime/evidence/iteration-0650/README.md) · [E0653](native-game-runtime/evidence/iteration-0651/README.md) · [E0717](native-game-runtime/evidence/iteration-0715/README.md) · [E0718](native-game-runtime/evidence/iteration-0716/README.md) · [E0719](native-game-runtime/evidence/iteration-0717/README.md) · [E0720](native-game-runtime/evidence/iteration-0718/README.md) · [E0721](native-game-runtime/evidence/iteration-0719/README.md) · [E0722](native-game-runtime/evidence/iteration-0720/README.md) · [E0723](native-game-runtime/evidence/iteration-0721/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md) · [E0725](native-game-runtime/evidence/iteration-0723/README.md) · [E0726](native-game-runtime/evidence/iteration-0724/README.md) · [E0727](native-game-runtime/evidence/iteration-0725/README.md) · [E0728](native-game-runtime/evidence/iteration-0726/README.md) · [E0729](native-game-runtime/evidence/iteration-0727/README.md) · [E0730](native-game-runtime/evidence/iteration-0728/README.md) · [E0731](native-game-runtime/evidence/iteration-0729/README.md) · [E0734](native-game-runtime/evidence/iteration-0732/README.md)

<a id="s-motion"></a>

### Передвижение и физика NPC

[NPC AI](#group-ai) · PARTIAL · MEDIUM · вес 3 · оценка 0632 · сверка 0731

F `++--` A `+---` I `+---` V `++--` P `????`

- **Подтверждено.** Курсанты двигаются на полосе. Есть шаги, скольжение и обновление пространственной связи. В изолированных компонентах E0651 и E0652 реализованы первый проход 53500 на непустом пути и расчёт запроса после классификации.
- **Остаётся.** Сопоставить уступы, лестницу, переползание, маршрут и прерывания по каждому Actor.
- **Ограничение.** В E0656 при INIT 178 получены действительные кэши гравитации и звука листвы, стояние на WORLD и опора NONE в сетевом состоянии. Проверить физику, обработку обеих областей, парные уведомления и связь с миром.
- **Зависимости.** [NPC AI · стек состояний и контроллеры](#s-state), [Навигация · поиск пути и цель](#s-route), [CM и SV · формы, маски и трассировка](#s-collision), [Физические материалы · C1Surface14, surfacetype, groundType и wheelSurface](#s-surface), [Sentient · состояние, команды и память](#s-sentient), [Игрок · состояние и управление](#s-player), [Cvar, CFG и привязки настроек](#s-config)
- **Исходники.** [bg_cod1_actor_physics.h](../../src/game/bg_cod1_actor_physics.h) · [g_cod1_actor_motion.inc](../../src/game/gsc_host/g_cod1_actor_motion.inc)
- **Материалы.** [actors](ACTOR_ARCHITECTURE_AUDIT.md) · [E0454](native-game-runtime/evidence/iteration-0452/README.md) · [E0475](native-game-runtime/evidence/iteration-0473/README.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0604](native-game-runtime/evidence/iteration-0602/README.md) · [E0638](native-game-runtime/evidence/iteration-0636/README.md) · [E0642](native-game-runtime/evidence/iteration-0640/README.md) · [E0644](native-game-runtime/evidence/iteration-0642/README.md) · [E0645](native-game-runtime/evidence/iteration-0643/README.md) · [E0650](native-game-runtime/evidence/iteration-0648/README.md) · [E0651](native-game-runtime/evidence/iteration-0649/README.md) · [E0652](native-game-runtime/evidence/iteration-0650/README.md) · [E0653](native-game-runtime/evidence/iteration-0651/README.md) · [E0655](native-game-runtime/evidence/iteration-0653/README.md) · [E0656](native-game-runtime/evidence/iteration-0654/README.md) · [E0657](native-game-runtime/evidence/iteration-0655/README.md) · [E0658](native-game-runtime/evidence/iteration-0656/README.md) · [E0659](native-game-runtime/evidence/iteration-0657/README.md) · [E0660](native-game-runtime/evidence/iteration-0658/README.md) · [E0661](native-game-runtime/evidence/iteration-0659/README.md) · [E0662](native-game-runtime/evidence/iteration-0660/README.md) · [E0663](native-game-runtime/evidence/iteration-0661/README.md) · [E0664](native-game-runtime/evidence/iteration-0662/README.md) · [E0665](native-game-runtime/evidence/iteration-0663/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [E0669](native-game-runtime/evidence/iteration-0667/README.md) · [E0715](native-game-runtime/evidence/iteration-0713/README.md) · [E0717](native-game-runtime/evidence/iteration-0715/README.md) · [E0718](native-game-runtime/evidence/iteration-0716/README.md) · [E0719](native-game-runtime/evidence/iteration-0717/README.md) · [E0720](native-game-runtime/evidence/iteration-0718/README.md) · [E0722](native-game-runtime/evidence/iteration-0720/README.md) · [E0723](native-game-runtime/evidence/iteration-0721/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md) · [E0725](native-game-runtime/evidence/iteration-0723/README.md) · [E0726](native-game-runtime/evidence/iteration-0724/README.md) · [E0727](native-game-runtime/evidence/iteration-0725/README.md) · [E0728](native-game-runtime/evidence/iteration-0726/README.md) · [E0729](native-game-runtime/evidence/iteration-0727/README.md) · [E0730](native-game-runtime/evidence/iteration-0728/README.md) · [E0731](native-game-runtime/evidence/iteration-0729/README.md) · [E0732](native-game-runtime/evidence/iteration-0730/README.md) · [E0733](native-game-runtime/evidence/iteration-0731/README.md)

<a id="s-prediction"></a>

### NPC · прогноз движения и проверка препятствий

[NPC AI](#group-ai) · CANDIDATE · MEDIUM · вес 2 · оценка 0632 · сверка 0636

F `+---` A `+---` I `????` V `????` P `????`

- **Подтверждено.** Проверено чтение графа при исполнении метода и ограниченный прогноз пути.
- **Остаётся.** Проследить встречные препятствия, альтернативные шаги и итоговую команду.
- **Ограничение.** Не подтверждён полный путь от maymovetopoint до выбора движения.
- **Зависимости.** [Передвижение и физика NPC](#s-motion), [XAnim · банк, дерево и часы](#s-xanim)
- **Исходники.** [bg_cod1_actor_direct_path.h](../../src/game/bg_cod1_actor_direct_path.h) · [g_cod1_actor_direct_path.inc](../../src/game/gsc_host/g_cod1_actor_direct_path.inc)
- **Материалы.** [npc](native-npc-ai/NPC_AI_SYSTEM_INVENTORY.json) · [E0401](native-game-runtime/evidence/iteration-0399/README.md) · [E0402](native-game-runtime/evidence/iteration-0400/README.md) · [E0403](native-game-runtime/evidence/iteration-0401/README.md) · [E0638](native-game-runtime/evidence/iteration-0636/README.md)

<a id="s-npc-combat"></a>

### NPC · атака, стрельба и укрытия

[NPC AI](#group-ai) · PARTIAL · MEDIUM · вес 3 · оценка 0632 · сверка 0732

F `+---` A `????` I `+???` V `????` P `????`

- **Подтверждено.** Есть отдельные операции прицеливания, выбора оружия и проверки доступности.
- **Остаётся.** Сверить атаку, укрытия, подавление, перезарядку, реакцию на попадание и тактику групп.
- **Ограничение.** Обычный бой на нескольких исходных картах не принят.
- **Зависимости.** [NPC AI · стек состояний и контроллеры](#s-state), [Выбор противника и оценка угроз](#s-threat), [Навигация · поиск пути и цель](#s-route), [Оружие · определения, режимы и выбор](#s-weapon)
- **Исходники.** [g_cod1_actor_aim_at_pos.inc](../../src/game/gsc_host/g_cod1_actor_aim_at_pos.inc) · [g_cod1_actor_weapon_fields.inc](../../src/game/gsc_host/g_cod1_actor_weapon_fields.inc)
- **Материалы.** [npc](native-npc-ai/NPC_AI_SYSTEM_INVENTORY.json) · [E0525](native-game-runtime/evidence/iteration-0523/README.md) · [E0526](native-game-runtime/evidence/iteration-0524/README.md) · [E0527](native-game-runtime/evidence/iteration-0525/README.md) · [E0716](native-game-runtime/evidence/iteration-0714/README.md) · [E0718](native-game-runtime/evidence/iteration-0716/README.md) · [E0719](native-game-runtime/evidence/iteration-0717/README.md) · [E0720](native-game-runtime/evidence/iteration-0718/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md) · [E0725](native-game-runtime/evidence/iteration-0723/README.md) · [E0726](native-game-runtime/evidence/iteration-0724/README.md) · [E0727](native-game-runtime/evidence/iteration-0725/README.md) · [E0728](native-game-runtime/evidence/iteration-0726/README.md) · [E0729](native-game-runtime/evidence/iteration-0727/README.md) · [E0730](native-game-runtime/evidence/iteration-0728/README.md) · [E0731](native-game-runtime/evidence/iteration-0729/README.md) · [E0732](native-game-runtime/evidence/iteration-0730/README.md) · [E0733](native-game-runtime/evidence/iteration-0731/README.md) · [E0734](native-game-runtime/evidence/iteration-0732/README.md)

<a id="s-retire"></a>

### Смерть, удаление и повторная выдача Actor

[NPC AI](#group-ai) · CANDIDATE · MEDIUM · вес 2 · оценка 0664 · сверка 0717

F `+---` A `+---` I `+---` V `++--` P `????`

- **Подтверждено.** Проверено, что освобождение с повторной выдачей не переносит запись прежнего владельца новому. В обычной GAME ранние часы инструктора принимают завершённое удаление исходного поколения на текущей карте. Принята транзакция 2 для 199/228. На двух обычных сборках видны девять отдельных освобождений и подтверждение для исходного инструктора после них. В E0666 проверены поколения семерых курсантов и 199/228, продолжение второго подбора и стрельба. Порядок сообщений внутри такта относительно первой реплики Moody менялся. E0671. В GAME принят D04, включая проверку источников четырёх ограничений, срок и точную привязку соседа. M75 прошёл по 512 сочетаний в обычном режиме и под ASan.
- **Остаётся.** Свести смерть, трупы, ссылки, отмену задач, освобождение моделей и повторную выдачу.
- **Ограничение.** Выход из состояния 9 отличается от полного удаления Actor. После отказа внутри освобождения снятие пространственной связи может сохраниться. Нужна проверка остальных владельцев.
- **Зависимости.** [Actor · создание, привязка и INIT](#s-actor), [GSC · notify, waittill, endon и полезная нагрузка](#s-events), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](#s-entity-lifetime)
- **Исходники.** [g_cod1_actor_scripted_lifecycle.inc](../../src/game/gsc_host/g_cod1_actor_scripted_lifecycle.inc) · [g_cod1_actor_spawn_allocation.inc](../../src/game/gsc_host/g_cod1_actor_spawn_allocation.inc)
- **Материалы.** [npc](native-npc-ai/NPC_AI_SYSTEM_INVENTORY.json) · [E0502](native-game-runtime/evidence/iteration-0500/README.md) · [E0614](native-game-runtime/evidence/iteration-0612/README.md) · [E0633](native-game-runtime/evidence/iteration-0631/README.md) · [E0634](native-game-runtime/evidence/iteration-0632/README.md) · [E0639](native-game-runtime/evidence/iteration-0637/README.md) · [E0662](native-game-runtime/evidence/iteration-0660/README.md) · [E0663](native-game-runtime/evidence/iteration-0661/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [E0667](native-game-runtime/evidence/iteration-0665/README.md) · [DR.M69](../deferred-research/cases/M69/HANDOFF.md) · [E0669](native-game-runtime/evidence/iteration-0667/README.md) · [E0670](native-game-runtime/evidence/iteration-0668/README.md) · [E0671](native-game-runtime/evidence/iteration-0669/README.md) · [E0716](native-game-runtime/evidence/iteration-0714/README.md) · [E0717](native-game-runtime/evidence/iteration-0715/README.md) · [E0718](native-game-runtime/evidence/iteration-0716/README.md) · [E0719](native-game-runtime/evidence/iteration-0717/README.md)

<a id="s-compiler"></a>

### GSC · разбор, компиляция и связывание

[Скриптовая система](#group-scripts) · PARTIAL · MEDIUM · вес 3 · оценка 0632 · сверка 0666

F `++--` A `+---` I `+---` V `++--` P `????`

- **Подтверждено.** Загружаются неизменённые GSC, разрешаются функции и анимационные имена нескольких уровней.
- **Остаётся.** Сверить порядок вычислений, весь набор операций и разрешение символов во всей кампании.
- **Ограничение.** Поддержка двух реализаций VM не закрывает различия байткода.
- **Зависимости.** [Файловая система, PK3 и потоки](#s-fs), [Реестры ресурсов, precache и configstrings](#s-resources)
- **Исходники.** [gsc_fixture.c](../../src/game/cod1_gsc/gsc_fixture.c) · [gsc_stack_compile.inc](../../src/game/cod1_gsc/gsc_stack_compile.inc)
- **Материалы.** [gsc](GSC_VM_ARCHITECTURE.md) · [stack](GSC_STACK_VM_EXPERIMENT.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0600](native-game-runtime/evidence/iteration-0598/README.md) · [DR.E0515](../deferred-research/cases/E0515/HANDOFF.md)

<a id="s-values"></a>

### GSC · значения, ссылки и массивы

[Скриптовая система](#group-scripts) · PARTIAL · MEDIUM · вес 2 · оценка 0632 · сверка 0721

F `++--` A `+---` I `+???` V `????` P `????`

- **Подтверждено.** Используются типизированные значения и ссылки на сущности, массивы и копирование при изменении. E0674. Подключено смешанное равенство R239 в профиле Actor без турелей. На 85/61 пройдены назначение цели 1 и завершение первой реплики до отказа лицевой команды.
- **Остаётся.** Сопоставить все переходы типов, области жизни и освобождение на ошибке.
- **Ограничение.** Нет полной сверки форматов и удержания всех значений.
- **Зависимости.** [GSC · разбор, компиляция и связывание](#s-compiler), [Память · Hunk, Zone и временные объекты](#s-memory)
- **Исходники.** [gsc_stack_value.inc](../../src/game/cod1_gsc/gsc_stack_value.inc) · [gsc_session_r238_array_value_cow.inc](../../src/game/cod1_gsc/gsc_session_r238_array_value_cow.inc)
- **Материалы.** [gsc](GSC_VM_ARCHITECTURE.md) · [stack](GSC_STACK_VM_EXPERIMENT.md) · [E0115](native-game-runtime/evidence/iteration-0113/README.md) · [E0602](native-game-runtime/evidence/iteration-0600/README.md) · [E0638](native-game-runtime/evidence/iteration-0636/README.md) · [E0640](native-game-runtime/evidence/iteration-0638/README.md) · [E0641](native-game-runtime/evidence/iteration-0639/README.md) · [E0674](native-game-runtime/evidence/iteration-0672/README.md) · [E0723](native-game-runtime/evidence/iteration-0721/README.md)

<a id="s-vm"></a>

### GSC VM · задачи и кадры вызова

[Скриптовая система](#group-scripts) · CANDIDATE · HIGH · вес 3 · оценка 0632 · сверка 0730

F `++--` A `++--` I `+---` V `++--` P `????`

- **Подтверждено.** Обе реализации выполняют сценарные задачи. Смена удерживаемой задачи MAIN подтверждена отдельно. Ранние команды VM используют подтверждение строки до шага выбранного актёра. Кадр и Aim сохраняют прежние условия. В обычной GAME чтение предыдущей позы и два чтения GscTestNativeFrameAdvance получают семь полей Session через gsc_session_timing. E0679. Проверка поставщика анимации Actor в Session для карт без турельного профиля. E0680. В сборке 86/61 клиент принял позу 178, сервер сменил клипы 914, 913, 912. После возврата в 4 остановка в 24800 мс. E0681. GAME 86 и CGAME 61 собираются с --campaign. В Pathfinder отрисовщик принял тело и оружие. После поворота актёр построил путь и вошёл в штатный run::main. E0682. Для GAME 86 исправлены время и источник GetEye. В Pathfinder обычный run::main получил позу головы, применил четыре направления и зарегистрировал переход. Следующий вызов после wait остановлен в 24950 мс. E0683. GAME 86 принимает команды действующего потока бега после wait, читает GetEye между шагами анимации и передаёт последующие позы в CGAME. В 34700 мс новое назначение № 3 потеряло связь с графом. E0684. GAME сохранила активный MAIN при повторном setgoalnode. На 190 тактах бега среднее GAME снизилось с 375,05 до 174,82 мс. E0721. Сценарии десанта в двух режимах VM, передача цели при повторном занятии слота бойца и состояние MG42 при подготовке графа. Пользователь подтвердил выход на десантирование в E0721. E0722. По исходным сценариям исправлены запуск без начальной группы бойцов, очистка временных массивов VM, очередь команд, движение триггеров и переходы между назначенной целью, анимацией и репликой. На Dawnville достигнут вызов println в строке 3978. E0723. Исправлены вывод объектов в GSC, поля WORLD, здоровье бойца, переход к движению, выбор ближайшего узла и события реплик. В Dawnville сценарий получил mortars и дошёл до 25700 мс без ошибки GSC. E0724. После сумки и маяка десант вступил в бой. В Dawnville событие цели возобновило скрипт Фоули. Обновлены выбор маршрута, обработка контактов, ориентация и передача локальных снимков. E0725. Исправлен запрос назначения действия при запуске GSC. При отказе игрок получает первичную ошибку вместо результата последующего обхода уже закрытой сессии. Восстановлены смена цели движения, чтение узлов маскировки и обработка контакта во время боевой анимации. E0726. Исправлены остановки движения у цели, обновление прицеливания после триггера и проверка противника при смене цели в текущей анимации. Сокращено число повторных обходов мира при подготовке навигации. E0727. Исправлены удаление созданных сценарием бойцов после прибытия к цели, запись dropweapon из обработчика смерти, переходы поиска цели и укрытия. Союзник с невидимым противником сохраняет задание. Повторный расчёт видимости использует текущие данные после ранения и смены ведущего. E0728. Исправлены обработка привязок вне локали C, завершение анимации попадания при смерти и удаление после сигнала о достижении цели. При выстрелах бойцов учитываются подвижные поверхности и пересечения триггеров урона. Вызов CanSee из GSC обновляет просроченную запись видимости. E0729. Исправлены порядок вычислений DoDamage и обработка попадания в собственный origin бойца. Проверенный запрос головы при смерти действует до отделения тела. Удаление зарегистрированной точки появления завершает привязанные к ней ожидания VM и сохраняет созданных бойцов. Общий обработчик взрывов получает spawnflags модели и размещённой аптечки. При face motion поворот использует уже обновлённую историю направлений. E0730. После удаления точек появления запросы GSC работают с актуальным составом. До перехода к смерти учитываются команды активных потоков укрытия и движения. Освобождение актёра снимает его номер с обходного пути соседей, сохраняя младшее слово. Сокращена подготовка чтения направления и расстояния до врага. Для независимых потоковых эффектов восстановлены пустой канал и auto без замены реплики и таймера GSC. E0731. Восстановлены выбор парных узлов, переход к сценарию движения и возврат, удержание маршрута при встречном движении и арифметика ранений. В Pathfinder завершены две задачи, закрыты четыре точки появления врагов. E0732. E0732. Pathfinder запускается и проходит высадку на Windows x86 без читов. С `god` включены оба маяка и получена третья задача. Исправлены выстрелы при пересечении, обновление взгляда, смена цели и ожидание в бою.
- **Остаётся.** Свести остальные формы вызова, возврата, отмены и восстановления контекста.
- **Ограничение.** В строгом режиме три MAIN пройдены до проверки допуска. Нужны действительный переход, доставка уведомления и первый шаг обычного MAIN.
- **Зависимости.** [GSC · разбор, компиляция и связывание](#s-compiler), [GSC · значения, ссылки и массивы](#s-values), [Серверный кадр и планировщик GAME](#s-server)
- **Исходники.** [gsc_fixture.c](../../src/game/cod1_gsc/gsc_fixture.c) · [gsc_session.c](../../src/game/cod1_gsc/gsc_session.c)
- **Материалы.** [gsc](GSC_VM_ARCHITECTURE.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0631](native-game-runtime/evidence/iteration-0629/README.md) · [E0634](native-game-runtime/evidence/iteration-0632/README.md) · [E0635](native-game-runtime/evidence/iteration-0633/README.md) · [E0637](native-game-runtime/evidence/iteration-0635/README.md) · [E0638](native-game-runtime/evidence/iteration-0636/README.md) · [E0639](native-game-runtime/evidence/iteration-0637/README.md) · [E0640](native-game-runtime/evidence/iteration-0638/README.md) · [E0641](native-game-runtime/evidence/iteration-0639/README.md) · [E0642](native-game-runtime/evidence/iteration-0640/README.md) · [E0643](native-game-runtime/evidence/iteration-0641/README.md) · [E0644](native-game-runtime/evidence/iteration-0642/README.md) · [E0645](native-game-runtime/evidence/iteration-0643/README.md) · [E0646](native-game-runtime/evidence/iteration-0644/README.md) · [E0647](native-game-runtime/evidence/iteration-0645/README.md) · [E0648](native-game-runtime/evidence/iteration-0646/README.md) · [E0649](native-game-runtime/evidence/iteration-0647/README.md) · [E0650](native-game-runtime/evidence/iteration-0648/README.md) · [E0656](native-game-runtime/evidence/iteration-0654/README.md) · [E0657](native-game-runtime/evidence/iteration-0655/README.md) · [E0658](native-game-runtime/evidence/iteration-0656/README.md) · [E0659](native-game-runtime/evidence/iteration-0657/README.md) · [E0660](native-game-runtime/evidence/iteration-0658/README.md) · [E0661](native-game-runtime/evidence/iteration-0659/README.md) · [E0662](native-game-runtime/evidence/iteration-0660/README.md) · [E0663](native-game-runtime/evidence/iteration-0661/README.md) · [E0664](native-game-runtime/evidence/iteration-0662/README.md) · [E0665](native-game-runtime/evidence/iteration-0663/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [DR.X59](../deferred-research/cases/X59/HANDOFF.md) · [E0671](native-game-runtime/evidence/iteration-0669/README.md) · [E0673](native-game-runtime/evidence/iteration-0671/README.md) · [E0674](native-game-runtime/evidence/iteration-0672/README.md) · [E0679](native-game-runtime/evidence/iteration-0677/README.md) · [E0680](native-game-runtime/evidence/iteration-0678/README.md) · [E0681](native-game-runtime/evidence/iteration-0679/README.md) · [E0682](native-game-runtime/evidence/iteration-0680/README.md) · [E0683](native-game-runtime/evidence/iteration-0681/README.md) · [E0684](native-game-runtime/evidence/iteration-0682/README.md) · [E0685](native-game-runtime/evidence/iteration-0683/README.md) · [E0686](native-game-runtime/evidence/iteration-0684/README.md) · [E0687](native-game-runtime/evidence/iteration-0685/README.md) · [E0688](native-game-runtime/evidence/iteration-0686/README.md) · [E0689](native-game-runtime/evidence/iteration-0687/README.md) · [E0690](native-game-runtime/evidence/iteration-0688/README.md) · [E0691](native-game-runtime/evidence/iteration-0689/README.md) · [E0692](native-game-runtime/evidence/iteration-0690/README.md) · [E0693](native-game-runtime/evidence/iteration-0691/README.md) · [E0694](native-game-runtime/evidence/iteration-0692/README.md) · [E0695](native-game-runtime/evidence/iteration-0693/README.md) · [E0696](native-game-runtime/evidence/iteration-0694/README.md) · [E0697](native-game-runtime/evidence/iteration-0695/README.md) · [E0698](native-game-runtime/evidence/iteration-0696/README.md) · [E0699](native-game-runtime/evidence/iteration-0697/README.md) · [E0700](native-game-runtime/evidence/iteration-0698/README.md) · [E0701](native-game-runtime/evidence/iteration-0699/README.md) · [E0702](native-game-runtime/evidence/iteration-0700/README.md) · [E0703](native-game-runtime/evidence/iteration-0701/README.md) · [E0704](native-game-runtime/evidence/iteration-0702/README.md) · [E0705](native-game-runtime/evidence/iteration-0703/README.md) · [E0706](native-game-runtime/evidence/iteration-0704/README.md) · [E0707](native-game-runtime/evidence/iteration-0705/README.md) · [E0708](native-game-runtime/evidence/iteration-0706/README.md) · [E0709](native-game-runtime/evidence/iteration-0707/README.md) · [E0710](native-game-runtime/evidence/iteration-0708/README.md) · [E0711](native-game-runtime/evidence/iteration-0709/README.md) · [E0712](native-game-runtime/evidence/iteration-0710/README.md) · [E0713](native-game-runtime/evidence/iteration-0711/README.md) · [E0714](native-game-runtime/evidence/iteration-0712/README.md) · [E0715](native-game-runtime/evidence/iteration-0713/README.md) · [E0716](native-game-runtime/evidence/iteration-0714/README.md) · [E0717](native-game-runtime/evidence/iteration-0715/README.md) · [E0718](native-game-runtime/evidence/iteration-0716/README.md) · [E0719](native-game-runtime/evidence/iteration-0717/README.md) · [E0720](native-game-runtime/evidence/iteration-0718/README.md) · [E0721](native-game-runtime/evidence/iteration-0719/README.md) · [E0722](native-game-runtime/evidence/iteration-0720/README.md) · [E0723](native-game-runtime/evidence/iteration-0721/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md) · [E0725](native-game-runtime/evidence/iteration-0723/README.md) · [E0726](native-game-runtime/evidence/iteration-0724/README.md) · [E0727](native-game-runtime/evidence/iteration-0725/README.md) · [E0728](native-game-runtime/evidence/iteration-0726/README.md) · [E0729](native-game-runtime/evidence/iteration-0727/README.md) · [E0730](native-game-runtime/evidence/iteration-0728/README.md) · [E0731](native-game-runtime/evidence/iteration-0729/README.md) · [E0732](native-game-runtime/evidence/iteration-0730/README.md)

<a id="s-scheduler"></a>

### GSC · R237, ожидания и продолжение кадра

[Скриптовая система](#group-scripts) · CANDIDATE · HIGH · вес 3 · оценка 0632 · сверка 0730

F `++--` A `++--` I `+---` V `++--` P `????`

- **Подтверждено.** Проверены частичные шаги, завершение bucket и возобновление слушателя на следующем тике. В M79 проверены 25 вариантов остановки раннего курсора и 11 отказов после снятия инструктора. В E0666 проверены оба чтения состояния кадра, включая приостановку и возобновление на стенде. Порядок вызовов сохранён.
- **Остаётся.** Сопоставить длинные очереди и несколько владельцев в одном незавершённом кадре на всех картах.
- **Ограничение.** При 1150 мс зафиксированы 307 потоков и закрытая Session на нулевой отметке. Нужен достоверный предыдущий интервал до первого положительного шага и проверка очередей замены при 24700 мс. В E0660 во всех 2148 и 2146 изначально пустых очередях выполнялся SOURCE. Сохранять исполнение и отделить вложенную работу.
- **Зависимости.** [GSC VM · задачи и кадры вызова](#s-vm)
- **Исходники.** [gsc_vm_r237_frame_buckets.inc](../../src/game/cod1_gsc/gsc_vm_r237_frame_buckets.inc) · [gsc_session_r237_frame_buckets.inc](../../src/game/cod1_gsc/gsc_session_r237_frame_buckets.inc)
- **Материалы.** [vm](OPT_R55B_VM_BREAKDOWN.md) · [E0314](native-game-runtime/evidence/iteration-0312/README.md) · [E0631](native-game-runtime/evidence/iteration-0629/README.md) · [E0634](native-game-runtime/evidence/iteration-0632/README.md) · [E0635](native-game-runtime/evidence/iteration-0633/README.md) · [E0640](native-game-runtime/evidence/iteration-0638/README.md) · [E0641](native-game-runtime/evidence/iteration-0639/README.md) · [E0642](native-game-runtime/evidence/iteration-0640/README.md) · [E0656](native-game-runtime/evidence/iteration-0654/README.md) · [E0657](native-game-runtime/evidence/iteration-0655/README.md) · [E0658](native-game-runtime/evidence/iteration-0656/README.md) · [E0659](native-game-runtime/evidence/iteration-0657/README.md) · [E0660](native-game-runtime/evidence/iteration-0658/README.md) · [E0661](native-game-runtime/evidence/iteration-0659/README.md) · [E0662](native-game-runtime/evidence/iteration-0660/README.md) · [E0663](native-game-runtime/evidence/iteration-0661/README.md) · [E0664](native-game-runtime/evidence/iteration-0662/README.md) · [E0665](native-game-runtime/evidence/iteration-0663/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [DR.X59](../deferred-research/cases/X59/HANDOFF.md) · [DR.M69](../deferred-research/cases/M69/HANDOFF.md) · [DR.X38](../deferred-research/cases/X38/HANDOFF.md) · [DR.X40](../deferred-research/cases/X40/HANDOFF.md) · [E0679](native-game-runtime/evidence/iteration-0677/README.md) · [E0680](native-game-runtime/evidence/iteration-0678/README.md) · [E0681](native-game-runtime/evidence/iteration-0679/README.md) · [E0682](native-game-runtime/evidence/iteration-0680/README.md) · [E0683](native-game-runtime/evidence/iteration-0681/README.md) · [E0684](native-game-runtime/evidence/iteration-0682/README.md) · [E0685](native-game-runtime/evidence/iteration-0683/README.md) · [E0686](native-game-runtime/evidence/iteration-0684/README.md) · [E0687](native-game-runtime/evidence/iteration-0685/README.md) · [E0688](native-game-runtime/evidence/iteration-0686/README.md) · [E0689](native-game-runtime/evidence/iteration-0687/README.md) · [E0690](native-game-runtime/evidence/iteration-0688/README.md) · [E0691](native-game-runtime/evidence/iteration-0689/README.md) · [E0692](native-game-runtime/evidence/iteration-0690/README.md) · [E0693](native-game-runtime/evidence/iteration-0691/README.md) · [E0694](native-game-runtime/evidence/iteration-0692/README.md) · [E0695](native-game-runtime/evidence/iteration-0693/README.md) · [E0696](native-game-runtime/evidence/iteration-0694/README.md) · [E0697](native-game-runtime/evidence/iteration-0695/README.md) · [E0698](native-game-runtime/evidence/iteration-0696/README.md) · [E0699](native-game-runtime/evidence/iteration-0697/README.md) · [E0700](native-game-runtime/evidence/iteration-0698/README.md) · [E0701](native-game-runtime/evidence/iteration-0699/README.md) · [E0702](native-game-runtime/evidence/iteration-0700/README.md) · [E0703](native-game-runtime/evidence/iteration-0701/README.md) · [E0704](native-game-runtime/evidence/iteration-0702/README.md) · [E0705](native-game-runtime/evidence/iteration-0703/README.md) · [E0706](native-game-runtime/evidence/iteration-0704/README.md) · [E0707](native-game-runtime/evidence/iteration-0705/README.md) · [E0708](native-game-runtime/evidence/iteration-0706/README.md) · [E0709](native-game-runtime/evidence/iteration-0707/README.md) · [E0710](native-game-runtime/evidence/iteration-0708/README.md) · [E0711](native-game-runtime/evidence/iteration-0709/README.md) · [E0712](native-game-runtime/evidence/iteration-0710/README.md) · [E0713](native-game-runtime/evidence/iteration-0711/README.md) · [E0714](native-game-runtime/evidence/iteration-0712/README.md) · [E0715](native-game-runtime/evidence/iteration-0713/README.md) · [E0716](native-game-runtime/evidence/iteration-0714/README.md) · [E0717](native-game-runtime/evidence/iteration-0715/README.md) · [E0718](native-game-runtime/evidence/iteration-0716/README.md) · [E0719](native-game-runtime/evidence/iteration-0717/README.md) · [E0720](native-game-runtime/evidence/iteration-0718/README.md) · [E0721](native-game-runtime/evidence/iteration-0719/README.md) · [E0722](native-game-runtime/evidence/iteration-0720/README.md) · [E0723](native-game-runtime/evidence/iteration-0721/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md) · [E0725](native-game-runtime/evidence/iteration-0723/README.md) · [E0726](native-game-runtime/evidence/iteration-0724/README.md) · [E0727](native-game-runtime/evidence/iteration-0725/README.md) · [E0728](native-game-runtime/evidence/iteration-0726/README.md) · [E0729](native-game-runtime/evidence/iteration-0727/README.md) · [E0730](native-game-runtime/evidence/iteration-0728/README.md) · [E0731](native-game-runtime/evidence/iteration-0729/README.md) · [E0732](native-game-runtime/evidence/iteration-0730/README.md)

<a id="s-events"></a>

### GSC · notify, waittill, endon и полезная нагрузка

[Скриптовая система](#group-scripts) · CANDIDATE · HIGH · вес 3 · оценка 0632 · сверка 0730

F `++--` A `++--` I `+---` V `++--` P `????`

- **Подтверждено.** Проверены уведомления с аргументами, сопоставление end, очередность получателей touch и killanimscript.
- **Остаётся.** Проверить остальные типы аргументов, дерево отмен, смену уровня и сериализацию.
- **Ограничение.** Проверены только отдельные комбинации получателей и очередей.
- **Зависимости.** [GSC · R237, ожидания и продолжение кадра](#s-scheduler)
- **Исходники.** [gsc_vm_event_payloads.inc](../../src/game/cod1_gsc/gsc_vm_event_payloads.inc)
- **Материалы.** [E0290](native-game-runtime/evidence/iteration-0288/README.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0630](native-game-runtime/evidence/iteration-0628/README.md) · [E0631](native-game-runtime/evidence/iteration-0629/README.md) · [E0634](native-game-runtime/evidence/iteration-0632/README.md) · [E0635](native-game-runtime/evidence/iteration-0633/README.md) · [E0637](native-game-runtime/evidence/iteration-0635/README.md) · [E0638](native-game-runtime/evidence/iteration-0636/README.md) · [E0639](native-game-runtime/evidence/iteration-0637/README.md) · [E0640](native-game-runtime/evidence/iteration-0638/README.md) · [E0641](native-game-runtime/evidence/iteration-0639/README.md) · [E0642](native-game-runtime/evidence/iteration-0640/README.md) · [E0649](native-game-runtime/evidence/iteration-0647/README.md) · [E0657](native-game-runtime/evidence/iteration-0655/README.md) · [E0658](native-game-runtime/evidence/iteration-0656/README.md) · [E0660](native-game-runtime/evidence/iteration-0658/README.md) · [E0661](native-game-runtime/evidence/iteration-0659/README.md) · [E0662](native-game-runtime/evidence/iteration-0660/README.md) · [E0663](native-game-runtime/evidence/iteration-0661/README.md) · [E0665](native-game-runtime/evidence/iteration-0663/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [DR.E0579](../deferred-research/cases/E0579/HANDOFF.md) · [DR.X38](../deferred-research/cases/X38/HANDOFF.md) · [DR.X40](../deferred-research/cases/X40/HANDOFF.md) · [E0671](native-game-runtime/evidence/iteration-0669/README.md) · [E0672](native-game-runtime/evidence/iteration-0670/README.md) · [E0673](native-game-runtime/evidence/iteration-0671/README.md) · [E0675](native-game-runtime/evidence/iteration-0673/README.md) · [E0676](native-game-runtime/evidence/iteration-0674/README.md) · [E0715](native-game-runtime/evidence/iteration-0713/README.md) · [E0716](native-game-runtime/evidence/iteration-0714/README.md) · [E0721](native-game-runtime/evidence/iteration-0719/README.md) · [E0722](native-game-runtime/evidence/iteration-0720/README.md) · [E0723](native-game-runtime/evidence/iteration-0721/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md) · [E0725](native-game-runtime/evidence/iteration-0723/README.md) · [E0726](native-game-runtime/evidence/iteration-0724/README.md) · [E0727](native-game-runtime/evidence/iteration-0725/README.md) · [E0728](native-game-runtime/evidence/iteration-0726/README.md) · [E0729](native-game-runtime/evidence/iteration-0727/README.md) · [E0730](native-game-runtime/evidence/iteration-0728/README.md) · [E0731](native-game-runtime/evidence/iteration-0729/README.md) · [E0732](native-game-runtime/evidence/iteration-0730/README.md)

<a id="s-natives"></a>

### GSC · встроенные методы и поля объектов

[Скриптовая система](#group-scripts) · CANDIDATE · HIGH · вес 3 · оценка 0646 · сверка 0732

F `++--` A `++--` I `+---` V `++--` P `????`

- **Подтверждено.** Исправлены запись target и доступ к classname на живой сущности. Оба места пройдены в игре. В E0638 добавлено чтение groundType с сохранением undefined. В E0648 проверена последовательность от поля origin до позиции и угла цели при перестановке узлов.
- **Остаётся.** Завершить все используемые в кампании поля, классы и проверки аргументов.
- **Ограничение.** Для двух pathnode в Pathfinder подтверждены размещённые координаты и угол. Нужны остальные классы и проверки аргументов.
- **Зависимости.** [GSC VM · задачи и кадры вызова](#s-vm), [GAME · сущности и жизненный цикл уровня](#s-game), [PathNodes · граф, видимость и связи](#s-nodes), [Sentient · состояние, команды и память](#s-sentient)
- **Исходники.** [g_cod1_gsc_test.c](../../src/game/gsc_host/g_cod1_gsc_test.c) · [g_cod1_actor_script_fields.inc](../../src/game/gsc_host/g_cod1_actor_script_fields.inc) · [g_cod1_node_registry.inc](../../src/game/g_cod1_node_registry.inc) · [g_cod1_actor_goal.inc](../../src/game/gsc_host/g_cod1_actor_goal.inc)
- **Материалы.** [E0600](native-game-runtime/evidence/iteration-0598/README.md) · [E0601](native-game-runtime/evidence/iteration-0599/README.md) · [E0602](native-game-runtime/evidence/iteration-0600/README.md) · [E0607](native-game-runtime/evidence/iteration-0605/README.md) · [E0637](native-game-runtime/evidence/iteration-0635/README.md) · [E0638](native-game-runtime/evidence/iteration-0636/README.md) · [E0639](native-game-runtime/evidence/iteration-0637/README.md) · [E0640](native-game-runtime/evidence/iteration-0638/README.md) · [E0641](native-game-runtime/evidence/iteration-0639/README.md) · [E0646](native-game-runtime/evidence/iteration-0644/README.md) · [E0647](native-game-runtime/evidence/iteration-0645/README.md) · [E0648](native-game-runtime/evidence/iteration-0646/README.md) · [E0649](native-game-runtime/evidence/iteration-0647/README.md) · [E0657](native-game-runtime/evidence/iteration-0655/README.md) · [E0658](native-game-runtime/evidence/iteration-0656/README.md) · [E0660](native-game-runtime/evidence/iteration-0658/README.md) · [E0661](native-game-runtime/evidence/iteration-0659/README.md) · [E0662](native-game-runtime/evidence/iteration-0660/README.md) · [E0663](native-game-runtime/evidence/iteration-0661/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [E0717](native-game-runtime/evidence/iteration-0715/README.md) · [E0718](native-game-runtime/evidence/iteration-0716/README.md) · [E0719](native-game-runtime/evidence/iteration-0717/README.md) · [E0720](native-game-runtime/evidence/iteration-0718/README.md) · [E0722](native-game-runtime/evidence/iteration-0720/README.md) · [E0723](native-game-runtime/evidence/iteration-0721/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md) · [E0725](native-game-runtime/evidence/iteration-0723/README.md) · [E0726](native-game-runtime/evidence/iteration-0724/README.md) · [E0727](native-game-runtime/evidence/iteration-0725/README.md) · [E0728](native-game-runtime/evidence/iteration-0726/README.md) · [E0729](native-game-runtime/evidence/iteration-0727/README.md) · [E0730](native-game-runtime/evidence/iteration-0728/README.md) · [E0731](native-game-runtime/evidence/iteration-0729/README.md) · [E0732](native-game-runtime/evidence/iteration-0730/README.md) · [E0733](native-game-runtime/evidence/iteration-0731/README.md) · [E0734](native-game-runtime/evidence/iteration-0732/README.md)

<a id="s-bootstrap"></a>

### Владелец программы карты, session и INIT

[Скриптовая система](#group-scripts) · CANDIDATE · HIGH · вес 3 · оценка 0632 · сверка 0731

F `++--` A `++--` I `+---` V `++--` P `????`

- **Подтверждено.** Переданы поля размещённых сущностей. Подтверждён запуск исходной программы Pathfinder после INIT. В E0666 для Pathfinder загружена начальная проекция тумана. Исполнение сценария на этой обычной GAME не подтверждено.
- **Остаётся.** Сверить повторный вход и все профили карт, снять избыточные проверки с доказательством неизменности.
- **Ограничение.** Инициализация Pathfinder занимает длительное время. Полный бюджет ещё не измерен.
- **Зависимости.** [GSC VM · задачи и кадры вызова](#s-vm), [GAME · сущности и жизненный цикл уровня](#s-game), [Реестры ресурсов, precache и configstrings](#s-resources)
- **Исходники.** [g_cod1_campaign_owner47.h](../../src/game/gsc_host/g_cod1_campaign_owner47.h) · [g_cod1_campaign_entry47.h](../../src/game/gsc_host/g_cod1_campaign_entry47.h)
- **Материалы.** [campaignLane](OPT_R47E_CAMPAIGN_LANE.md) · [E0593](native-game-runtime/evidence/iteration-0591/README.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0603](native-game-runtime/evidence/iteration-0601/README.md) · [E0631](native-game-runtime/evidence/iteration-0629/README.md) · [E0659](native-game-runtime/evidence/iteration-0657/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [DR.E0515](../deferred-research/cases/E0515/HANDOFF.md) · [E0719](native-game-runtime/evidence/iteration-0717/README.md) · [E0722](native-game-runtime/evidence/iteration-0720/README.md) · [E0725](native-game-runtime/evidence/iteration-0723/README.md) · [E0733](native-game-runtime/evidence/iteration-0731/README.md)

<a id="s-xanim"></a>

### XAnim · банк, дерево и часы

[Анимационная система](#group-animation) · CANDIDATE · HIGH · вес 3 · оценка 0632 · сверка 0730

F `++--` A `++--` I `+---` V `++--` P `????`

- **Подтверждено.** Сопоставлены разреженное дерево, команды, часы, циклы и частичное продолжение. При замене сверены 2078 строк. В обычной GAME для Aim и Prone внутреннее копирование ограничено одним узлом в каждую сторону. Сверены предки, синхронизация, отказ и откат. В E0662 проверены класс команды VM, 56 SetAnim и 84 SetWeight для обычного пути с отдельным наблюдением. Временный подъём родителей и итоговая цель различаются. E0675. GAME готовит лицевой перезапуск на проверенном дереве. Клипы 1615 и 1616 дали end в компоненте, часы на карте не продвинулись до времени запроса. E0676. В GAME выделена публикация строк XAnim. На отдельной сборке 85/61 получена сумка и открыта цель 2 Pathfinder. E0678. Добавлены 20 клипов в каталог передачи поз. Активация тела 178 не подтверждена.
- **Остаётся.** Сопоставить новый внутренний обход X86 с обычным игровым путём, включая результат успешной публикации. Проверить общий банк клиента и срок жизни всех деревьев.
- **Ограничение.** Сохраняются разные пути и запрос полного блока памяти. Требуются широкий набор команд, фазовые события и сопоставимая цена кадра. Зафиксированные снимки пяти узлов сами по себе не доказывают отсутствие сбросов времени.
- **Зависимости.** [Реестры ресурсов, precache и configstrings](#s-resources)
- **Исходники.** [cod1_xanim_instance.h](../../src/qcommon/cod1_xanim_instance.h) · [cod1_xanim_clock.h](../../src/qcommon/cod1_xanim_clock.h) · [cod1_xanim_commands.h](../../src/qcommon/cod1_xanim_commands.h) · [cod1_actor_aim_weight14.h](../../src/qcommon/cod1_actor_aim_weight14.h) · [g_cod1_actor_aim_at_pos.inc](../../src/game/gsc_host/g_cod1_actor_aim_at_pos.inc)
- **Материалы.** [actors](ACTOR_ARCHITECTURE_AUDIT.md) · [E0478](native-game-runtime/evidence/iteration-0476/README.md) · [E0614](native-game-runtime/evidence/iteration-0612/README.md) · [E0631](native-game-runtime/evidence/iteration-0629/README.md) · [E0634](native-game-runtime/evidence/iteration-0632/README.md) · [E0635](native-game-runtime/evidence/iteration-0633/README.md) · [E0641](native-game-runtime/evidence/iteration-0639/README.md) · [E0642](native-game-runtime/evidence/iteration-0640/README.md) · [E0654](native-game-runtime/evidence/iteration-0652/README.md) · [E0655](native-game-runtime/evidence/iteration-0653/README.md) · [E0656](native-game-runtime/evidence/iteration-0654/README.md) · [E0657](native-game-runtime/evidence/iteration-0655/README.md) · [E0658](native-game-runtime/evidence/iteration-0656/README.md) · [E0660](native-game-runtime/evidence/iteration-0658/README.md) · [E0661](native-game-runtime/evidence/iteration-0659/README.md) · [E0662](native-game-runtime/evidence/iteration-0660/README.md) · [E0663](native-game-runtime/evidence/iteration-0661/README.md) · [E0665](native-game-runtime/evidence/iteration-0663/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [E0668](native-game-runtime/evidence/iteration-0666/README.md) · [DR.E0515](../deferred-research/cases/E0515/HANDOFF.md) · [DR.E0570](../deferred-research/cases/E0570/HANDOFF.md) · [DR.E0579](../deferred-research/cases/E0579/HANDOFF.md) · [DR.X38](../deferred-research/cases/X38/HANDOFF.md) · [E0669](native-game-runtime/evidence/iteration-0667/README.md) · [E0670](native-game-runtime/evidence/iteration-0668/README.md) · [E0675](native-game-runtime/evidence/iteration-0673/README.md) · [E0676](native-game-runtime/evidence/iteration-0674/README.md) · [E0678](native-game-runtime/evidence/iteration-0676/README.md) · [E0680](native-game-runtime/evidence/iteration-0678/README.md) · [E0681](native-game-runtime/evidence/iteration-0679/README.md) · [E0682](native-game-runtime/evidence/iteration-0680/README.md) · [E0683](native-game-runtime/evidence/iteration-0681/README.md) · [E0684](native-game-runtime/evidence/iteration-0682/README.md) · [E0685](native-game-runtime/evidence/iteration-0683/README.md) · [E0686](native-game-runtime/evidence/iteration-0684/README.md) · [E0687](native-game-runtime/evidence/iteration-0685/README.md) · [E0688](native-game-runtime/evidence/iteration-0686/README.md) · [E0689](native-game-runtime/evidence/iteration-0687/README.md) · [E0690](native-game-runtime/evidence/iteration-0688/README.md) · [E0691](native-game-runtime/evidence/iteration-0689/README.md) · [E0692](native-game-runtime/evidence/iteration-0690/README.md) · [E0693](native-game-runtime/evidence/iteration-0691/README.md) · [E0694](native-game-runtime/evidence/iteration-0692/README.md) · [E0696](native-game-runtime/evidence/iteration-0694/README.md) · [E0697](native-game-runtime/evidence/iteration-0695/README.md) · [E0698](native-game-runtime/evidence/iteration-0696/README.md) · [E0699](native-game-runtime/evidence/iteration-0697/README.md) · [E0700](native-game-runtime/evidence/iteration-0698/README.md) · [E0701](native-game-runtime/evidence/iteration-0699/README.md) · [E0702](native-game-runtime/evidence/iteration-0700/README.md) · [E0703](native-game-runtime/evidence/iteration-0701/README.md) · [E0704](native-game-runtime/evidence/iteration-0702/README.md) · [E0705](native-game-runtime/evidence/iteration-0703/README.md) · [E0706](native-game-runtime/evidence/iteration-0704/README.md) · [E0707](native-game-runtime/evidence/iteration-0705/README.md) · [E0708](native-game-runtime/evidence/iteration-0706/README.md) · [E0709](native-game-runtime/evidence/iteration-0707/README.md) · [E0710](native-game-runtime/evidence/iteration-0708/README.md) · [E0711](native-game-runtime/evidence/iteration-0709/README.md) · [E0712](native-game-runtime/evidence/iteration-0710/README.md) · [E0713](native-game-runtime/evidence/iteration-0711/README.md) · [E0714](native-game-runtime/evidence/iteration-0712/README.md) · [E0715](native-game-runtime/evidence/iteration-0713/README.md) · [E0716](native-game-runtime/evidence/iteration-0714/README.md) · [E0717](native-game-runtime/evidence/iteration-0715/README.md) · [E0718](native-game-runtime/evidence/iteration-0716/README.md) · [E0719](native-game-runtime/evidence/iteration-0717/README.md) · [E0720](native-game-runtime/evidence/iteration-0718/README.md) · [E0722](native-game-runtime/evidence/iteration-0720/README.md) · [E0723](native-game-runtime/evidence/iteration-0721/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md) · [E0725](native-game-runtime/evidence/iteration-0723/README.md) · [E0726](native-game-runtime/evidence/iteration-0724/README.md) · [E0727](native-game-runtime/evidence/iteration-0725/README.md) · [E0728](native-game-runtime/evidence/iteration-0726/README.md) · [E0729](native-game-runtime/evidence/iteration-0727/README.md) · [E0730](native-game-runtime/evidence/iteration-0728/README.md) · [E0731](native-game-runtime/evidence/iteration-0729/README.md) · [E0732](native-game-runtime/evidence/iteration-0730/README.md)

<a id="s-xmodel"></a>

### XModel · загрузка и состав моделей

[Анимационная система](#group-animation) · PARTIAL · MEDIUM · вес 3 · оценка 0632 · сверка 0652

F `++--` A `+---` I `+---` V `++--` P `????`

- **Подтверждено.** Загружаются модели и метаданные. Подтверждено изменение состава при переносе оружия.
- **Остаётся.** Сопоставить весь каталог, варианты поверхностей, кэширование и освобождение.
- **Ограничение.** Не проверены все сочетания моделей и геометрии.
- **Зависимости.** [Реестры ресурсов, precache и configstrings](#s-resources)
- **Исходники.** [cod1_model_metadata.h](../../src/qcommon/cod1_model_metadata.h) · [cod1_model_resource.h](../../src/qcommon/cod1_model_resource.h) · [tr_model.c](../../src/renderer/tr_model.c)
- **Материалы.** [E0092](native-game-runtime/evidence/iteration-0090/README.md) · [E0580](native-game-runtime/evidence/iteration-0578/README.md) · [E0622](native-game-runtime/evidence/iteration-0620/README.md) · [E0631](native-game-runtime/evidence/iteration-0629/README.md) · [E0654](native-game-runtime/evidence/iteration-0652/README.md)

<a id="s-dobj"></a>

### DObj · скелет, кости и теги

[Анимационная система](#group-animation) · CANDIDATE · HIGH · вес 3 · оценка 0653 · сверка 0722

F `++--` A `++--` I `+---` V `+++-` P `????`

- **Подтверждено.** В игре после снятия и крепления модели наблюдались 102 и 108 костей. В E0655 на новом составе из шести моделей при нуле листьев собраны 110 костей, измерен BIP01 HEAD с индексом 32.
- **Остаётся.** Свести ленивый расчёт, инвалидирование, повторные запросы и потребителей CGAME.
- **Ограничение.** Требуется полное согласование серверной и клиентской позы при повторном входе, восстановлении и на следующей карте.
- **Зависимости.** [XModel · загрузка и состав моделей](#s-xmodel), [XAnim · банк, дерево и часы](#s-xanim)
- **Исходники.** [g_cod1_actor_dobj.inc](../../src/game/gsc_host/g_cod1_actor_dobj.inc) · [cod1_actor_dobj_pose14.h](../../src/qcommon/cod1_actor_dobj_pose14.h)
- **Материалы.** [actors](ACTOR_ARCHITECTURE_AUDIT.md) · [E0502](native-game-runtime/evidence/iteration-0500/README.md) · [E0618](native-game-runtime/evidence/iteration-0616/README.md) · [E0622](native-game-runtime/evidence/iteration-0620/README.md) · [E0631](native-game-runtime/evidence/iteration-0629/README.md) · [E0642](native-game-runtime/evidence/iteration-0640/README.md) · [E0653](native-game-runtime/evidence/iteration-0651/README.md) · [E0654](native-game-runtime/evidence/iteration-0652/README.md) · [E0655](native-game-runtime/evidence/iteration-0653/README.md) · [E0656](native-game-runtime/evidence/iteration-0654/README.md) · [E0657](native-game-runtime/evidence/iteration-0655/README.md) · [E0658](native-game-runtime/evidence/iteration-0656/README.md) · [E0659](native-game-runtime/evidence/iteration-0657/README.md) · [E0660](native-game-runtime/evidence/iteration-0658/README.md) · [E0661](native-game-runtime/evidence/iteration-0659/README.md) · [E0662](native-game-runtime/evidence/iteration-0660/README.md) · [E0664](native-game-runtime/evidence/iteration-0662/README.md) · [E0665](native-game-runtime/evidence/iteration-0663/README.md) · [DR.M50](../deferred-research/cases/M50/HANDOFF.md) · [DR.E0570](../deferred-research/cases/E0570/HANDOFF.md) · [E0717](native-game-runtime/evidence/iteration-0715/README.md) · [E0718](native-game-runtime/evidence/iteration-0716/README.md) · [E0719](native-game-runtime/evidence/iteration-0717/README.md) · [E0720](native-game-runtime/evidence/iteration-0718/README.md) · [E0722](native-game-runtime/evidence/iteration-0720/README.md) · [E0723](native-game-runtime/evidence/iteration-0721/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md)

<a id="s-scripted"></a>

### Сценарная анимация · animscripted и MAIN

[Анимационная система](#group-animation) · CANDIDATE · HIGH · вес 3 · оценка 0633 · сверка 0732

F `++--` A `++--` I `+---` V `++--` P `????`

- **Подтверждено.** На карте проверены постановка, передача новому MAIN, последующий тик и продолжение после end. В E0637 были 10 повторов и 20 смен клипа, включая 914→913→912. E0673. Общий допуск повторного push 2/9 проверен в GAME. В профиле 85/61 подтверждены оба INIT и дальнейшее движение до PlayFaceThread.
- **Остаётся.** Сверить явную остановку, завершение у других актёров, длинные комбинации и следующие карты.
- **Ограничение.** В E0659 у 178 на 1150 мс исполнен INIT 101 при пустом MAIN до и после шага. Это не даёт разрешения. В E0649 после выхода 9 удерживается MAIN 694/31. Нужны решение состояния 4, уведомление владельца, снятие ссылки, новый источник и шаг.
- **Зависимости.** [NPC AI · стек состояний и контроллеры](#s-state), [XAnim · банк, дерево и часы](#s-xanim), [GSC VM · задачи и кадры вызова](#s-vm), [Notetrack · регистрация, доставка и продолжение](#s-notes), [DObj · скелет, кости и теги](#s-dobj), [PathNodes · граф, видимость и связи](#s-nodes), [Sentient · состояние, команды и память](#s-sentient)
- **Исходники.** [g_cod1_actor_scripted_prefix.inc](../../src/game/gsc_host/g_cod1_actor_scripted_prefix.inc) · [g_cod1_actor_scripted_record.inc](../../src/game/gsc_host/g_cod1_actor_scripted_record.inc)
- **Материалы.** [E0579](native-game-runtime/evidence/iteration-0577/README.md) · [E0631](native-game-runtime/evidence/iteration-0629/README.md) · [E0633](native-game-runtime/evidence/iteration-0631/README.md) · [E0634](native-game-runtime/evidence/iteration-0632/README.md) · [E0635](native-game-runtime/evidence/iteration-0633/README.md) · [E0637](native-game-runtime/evidence/iteration-0635/README.md) · [E0638](native-game-runtime/evidence/iteration-0636/README.md) · [E0639](native-game-runtime/evidence/iteration-0637/README.md) · [E0641](native-game-runtime/evidence/iteration-0639/README.md) · [E0642](native-game-runtime/evidence/iteration-0640/README.md) · [E0643](native-game-runtime/evidence/iteration-0641/README.md) · [E0644](native-game-runtime/evidence/iteration-0642/README.md) · [E0645](native-game-runtime/evidence/iteration-0643/README.md) · [E0646](native-game-runtime/evidence/iteration-0644/README.md) · [E0647](native-game-runtime/evidence/iteration-0645/README.md) · [E0648](native-game-runtime/evidence/iteration-0646/README.md) · [E0649](native-game-runtime/evidence/iteration-0647/README.md) · [E0650](native-game-runtime/evidence/iteration-0648/README.md) · [E0653](native-game-runtime/evidence/iteration-0651/README.md) · [E0656](native-game-runtime/evidence/iteration-0654/README.md) · [E0659](native-game-runtime/evidence/iteration-0657/README.md) · [E0662](native-game-runtime/evidence/iteration-0660/README.md) · [E0665](native-game-runtime/evidence/iteration-0663/README.md) · [E0668](native-game-runtime/evidence/iteration-0666/README.md) · [DR.X59](../deferred-research/cases/X59/HANDOFF.md) · [DR.E0579](../deferred-research/cases/E0579/HANDOFF.md) · [E0669](native-game-runtime/evidence/iteration-0667/README.md) · [E0670](native-game-runtime/evidence/iteration-0668/README.md) · [E0672](native-game-runtime/evidence/iteration-0670/README.md) · [E0673](native-game-runtime/evidence/iteration-0671/README.md) · [E0674](native-game-runtime/evidence/iteration-0672/README.md) · [E0675](native-game-runtime/evidence/iteration-0673/README.md) · [E0676](native-game-runtime/evidence/iteration-0674/README.md) · [E0679](native-game-runtime/evidence/iteration-0677/README.md) · [E0680](native-game-runtime/evidence/iteration-0678/README.md) · [E0681](native-game-runtime/evidence/iteration-0679/README.md) · [E0682](native-game-runtime/evidence/iteration-0680/README.md) · [E0683](native-game-runtime/evidence/iteration-0681/README.md) · [E0684](native-game-runtime/evidence/iteration-0682/README.md) · [E0685](native-game-runtime/evidence/iteration-0683/README.md) · [E0686](native-game-runtime/evidence/iteration-0684/README.md) · [E0687](native-game-runtime/evidence/iteration-0685/README.md) · [E0688](native-game-runtime/evidence/iteration-0686/README.md) · [E0689](native-game-runtime/evidence/iteration-0687/README.md) · [E0690](native-game-runtime/evidence/iteration-0688/README.md) · [E0691](native-game-runtime/evidence/iteration-0689/README.md) · [E0692](native-game-runtime/evidence/iteration-0690/README.md) · [E0693](native-game-runtime/evidence/iteration-0691/README.md) · [E0694](native-game-runtime/evidence/iteration-0692/README.md) · [E0695](native-game-runtime/evidence/iteration-0693/README.md) · [E0696](native-game-runtime/evidence/iteration-0694/README.md) · [E0697](native-game-runtime/evidence/iteration-0695/README.md) · [E0698](native-game-runtime/evidence/iteration-0696/README.md) · [E0699](native-game-runtime/evidence/iteration-0697/README.md) · [E0700](native-game-runtime/evidence/iteration-0698/README.md) · [E0701](native-game-runtime/evidence/iteration-0699/README.md) · [E0702](native-game-runtime/evidence/iteration-0700/README.md) · [E0703](native-game-runtime/evidence/iteration-0701/README.md) · [E0704](native-game-runtime/evidence/iteration-0702/README.md) · [E0705](native-game-runtime/evidence/iteration-0703/README.md) · [E0706](native-game-runtime/evidence/iteration-0704/README.md) · [E0707](native-game-runtime/evidence/iteration-0705/README.md) · [E0708](native-game-runtime/evidence/iteration-0706/README.md) · [E0709](native-game-runtime/evidence/iteration-0707/README.md) · [E0710](native-game-runtime/evidence/iteration-0708/README.md) · [E0711](native-game-runtime/evidence/iteration-0709/README.md) · [E0712](native-game-runtime/evidence/iteration-0710/README.md) · [E0713](native-game-runtime/evidence/iteration-0711/README.md) · [E0714](native-game-runtime/evidence/iteration-0712/README.md) · [E0715](native-game-runtime/evidence/iteration-0713/README.md) · [E0716](native-game-runtime/evidence/iteration-0714/README.md) · [E0721](native-game-runtime/evidence/iteration-0719/README.md) · [E0722](native-game-runtime/evidence/iteration-0720/README.md) · [E0723](native-game-runtime/evidence/iteration-0721/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md) · [E0725](native-game-runtime/evidence/iteration-0723/README.md) · [E0726](native-game-runtime/evidence/iteration-0724/README.md) · [E0727](native-game-runtime/evidence/iteration-0725/README.md) · [E0728](native-game-runtime/evidence/iteration-0726/README.md) · [E0729](native-game-runtime/evidence/iteration-0727/README.md) · [E0730](native-game-runtime/evidence/iteration-0728/README.md) · [E0731](native-game-runtime/evidence/iteration-0729/README.md) · [E0732](native-game-runtime/evidence/iteration-0730/README.md) · [E0733](native-game-runtime/evidence/iteration-0731/README.md) · [E0734](native-game-runtime/evidence/iteration-0732/README.md)

<a id="s-notes"></a>

### Notetrack · регистрация, доставка и продолжение

[Анимационная система](#group-animation) · CANDIDATE · HIGH · вес 3 · оценка 0632 · сверка 0722

F `++--` A `++--` I `+---` V `++--` P `????`

- **Подтверждено.** Пройдены оба шага 912 и смена руки после attach gun left. В пяти парах 536 различены событие листа и следующая доставка в терминальной точке той же регистрации. У 178 в 24700 мс второй проход также сохранил регистрацию. На стенде подписка меняется независимо от строки дерева.
- **Остаётся.** Сверить 63 внешние цепочки старта X94 после изменения. Проверить доставку при повторной регистрации, смене владельца и переходе между мирами.
- **Ограничение.** Список имён очищен на кадре 471, серийный номер 3 сохранён. Полный цикл до следующего источника на карте не пройден.
- **Зависимости.** [XAnim · банк, дерево и часы](#s-xanim), [GSC · notify, waittill, endon и полезная нагрузка](#s-events)
- **Исходники.** [g_cod1_actor_named_notify.inc](../../src/game/gsc_host/g_cod1_actor_named_notify.inc) · [g_cod1_actor_face_frame.inc](../../src/game/gsc_host/g_cod1_actor_face_frame.inc)
- **Материалы.** [E0520](native-game-runtime/evidence/iteration-0518/README.md) · [E0631](native-game-runtime/evidence/iteration-0629/README.md) · [E0632](native-game-runtime/evidence/iteration-0630/README.md) · [E0634](native-game-runtime/evidence/iteration-0632/README.md) · [E0635](native-game-runtime/evidence/iteration-0633/README.md) · [E0637](native-game-runtime/evidence/iteration-0635/README.md) · [E0638](native-game-runtime/evidence/iteration-0636/README.md) · [E0639](native-game-runtime/evidence/iteration-0637/README.md) · [E0641](native-game-runtime/evidence/iteration-0639/README.md) · [E0642](native-game-runtime/evidence/iteration-0640/README.md) · [E0643](native-game-runtime/evidence/iteration-0641/README.md) · [E0644](native-game-runtime/evidence/iteration-0642/README.md) · [E0646](native-game-runtime/evidence/iteration-0644/README.md) · [E0647](native-game-runtime/evidence/iteration-0645/README.md) · [E0649](native-game-runtime/evidence/iteration-0647/README.md) · [E0657](native-game-runtime/evidence/iteration-0655/README.md) · [E0658](native-game-runtime/evidence/iteration-0656/README.md) · [E0660](native-game-runtime/evidence/iteration-0658/README.md) · [E0661](native-game-runtime/evidence/iteration-0659/README.md) · [E0662](native-game-runtime/evidence/iteration-0660/README.md) · [E0665](native-game-runtime/evidence/iteration-0663/README.md) · [E0668](native-game-runtime/evidence/iteration-0666/README.md) · [DR.X38](../deferred-research/cases/X38/HANDOFF.md) · [DR.X40](../deferred-research/cases/X40/HANDOFF.md) · [E0669](native-game-runtime/evidence/iteration-0667/README.md) · [E0670](native-game-runtime/evidence/iteration-0668/README.md) · [E0723](native-game-runtime/evidence/iteration-0721/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md)

<a id="s-prone"></a>

### Стойки NPC, root motion и переход в prone

[Анимационная система](#group-animation) · PARTIAL · MEDIUM · вес 3 · оценка 0655 · сверка 0667

F `+---` A `+---` I `+---` V `++--` P `????`

- **Подтверждено.** В диагностической GAME в Training измерены последовательные клипы 229, 273 и 276 у каждого из семи курсантов. Тридцать, семнадцать и тридцать четыре отсчёта возрастают без перезапуска фазы. Все 28 команд UPDATE_PRONE обрабатывают оба листа 282/284 без сброса. В обычной GAME по четыре вызова приняты у семерых. В A63 листья 282 и 284 изменили веса только на первом вызове каждого. На трёх остальных изменялись промежуточные состояния родителей. Из 28 команд 14 видели предыдущий тик дерева. После изменения запроса времени подтверждены те же 28 UPDATE_PRONE и семь уведомлений 24 на обычной GAME.
- **Остаётся.** Дополнить проверку сопоставлением с оригинальным движением на карте, видимостью и графиком кадров клиента, а также другими стойками, прерыванием и продолжением после загрузки.
- **Ограничение.** Клипы 229 и 273 различаются. Начальная публикация 273 участвовала в одном, двух или трёх представлениях. Нужны видимое сопоставление с оригиналом и проверка прочих переходов стоек. Вывод об отсутствии сброса времени в A63 основан на переходах штатного дерева. Для произвольного импортированного состояния он не доказан.
- **Зависимости.** [Передвижение и физика NPC](#s-motion), [XAnim · банк, дерево и часы](#s-xanim), [DObj · скелет, кости и теги](#s-dobj), [GSC · встроенные методы и поля объектов](#s-natives), [GSC · R237, ожидания и продолжение кадра](#s-scheduler)
- **Исходники.** [bg_cod1_actor_prone14.h](../../src/game/bg_cod1_actor_prone14.h) · [g_cod1_actor_active_prone.inc](../../src/game/gsc_host/g_cod1_actor_active_prone.inc)
- **Материалы.** [perf](native-npc-ai/NPC_AI_PERFORMANCE.md) · [E0333](native-game-runtime/evidence/iteration-0331/README.md) · [E0491](native-game-runtime/evidence/iteration-0489/README.md) · [E0597](native-game-runtime/evidence/iteration-0595/README.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0657](native-game-runtime/evidence/iteration-0655/README.md) · [E0658](native-game-runtime/evidence/iteration-0656/README.md) · [E0660](native-game-runtime/evidence/iteration-0658/README.md) · [E0661](native-game-runtime/evidence/iteration-0659/README.md) · [E0662](native-game-runtime/evidence/iteration-0660/README.md) · [E0663](native-game-runtime/evidence/iteration-0661/README.md) · [E0665](native-game-runtime/evidence/iteration-0663/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [E0667](native-game-runtime/evidence/iteration-0665/README.md) · [E0669](native-game-runtime/evidence/iteration-0667/README.md)

<a id="s-pose-client"></a>

### Клиентская поза и синхронизация анимации

[Анимационная система](#group-animation) · PARTIAL · MEDIUM · вес 2 · оценка 0656 · сверка 0690

F `+---` A `+---` I `+---` V `++--` P `????`

- **Подтверждено.** Сохранена одна начальная фаза 273 на каждом из семи актёров. В E0658 отмечены две роли у каждого. В E0660 у 220 и 222 дополнительно возникает одиночная поза между двумя интерполяциями. По каждой доступной паре сверены 190 слов с учётом знака нуля.
- **Остаётся.** Сопоставить позу и все источники костей на другой карте, после восстановления и повторного входа. Проверить видимость и кадры с заменой модели.
- **Ограничение.** Без отметки клиента 74 из 560 ключей в E0658 и 2 и 53 из 560 в двух запусках E0660. Не доказаны все получения, отображение на экране и точная причина одиночного пути.
- **Зависимости.** [CGAME · кадр и построение сцены](#s-cgame), [Серверные snapshots и передача состояния](#s-snapshot), [DObj · скелет, кости и теги](#s-dobj), [CGAME · интерполяция и prediction](#s-interpolate)
- **Исходники.** [cg_cod1_source_pose.inc](../../src/cgame/cg_cod1_source_pose.inc) · [cg_cod1_shared_pose.inc](../../src/cgame/cg_cod1_shared_pose.inc)
- **Материалы.** [view](CLIENT_ARCHITECTURE_AUDIT.md) · [actors](ACTOR_ARCHITECTURE_AUDIT.md) · [E0499](native-game-runtime/evidence/iteration-0497/README.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0657](native-game-runtime/evidence/iteration-0655/README.md) · [E0658](native-game-runtime/evidence/iteration-0656/README.md) · [E0660](native-game-runtime/evidence/iteration-0658/README.md) · [E0662](native-game-runtime/evidence/iteration-0660/README.md) · [E0665](native-game-runtime/evidence/iteration-0663/README.md) · [DR.M50](../deferred-research/cases/M50/HANDOFF.md) · [E0692](native-game-runtime/evidence/iteration-0690/README.md)

<a id="s-attachments"></a>

### Крепления, модели оружия и связи по тегам

[Анимационная система](#group-animation) · CANDIDATE · HIGH · вес 2 · оценка 0632 · сверка 0715

F `++--` A `++--` I `+---` V `++--` P `????`

- **Подтверждено.** Подтверждены detach и attach при отметке руки, обновление состава и связь через кость.
- **Остаётся.** Свести иерархии родителей, удаление звена и возврат при смене состояния.
- **Ограничение.** Остаются иные классы получателей и циклы перестройки.
- **Зависимости.** [GAME · сущности и жизненный цикл уровня](#s-game), [DObj · скелет, кости и теги](#s-dobj)
- **Исходники.** [g_cod1_actor_model_methods.inc](../../src/game/gsc_host/g_cod1_actor_model_methods.inc) · [bg_cod1_entity_link_math.h](../../src/game/bg_cod1_entity_link_math.h)
- **Материалы.** [E0581](native-game-runtime/evidence/iteration-0579/README.md) · [E0622](native-game-runtime/evidence/iteration-0620/README.md) · [E0623](native-game-runtime/evidence/iteration-0621/README.md) · [E0631](native-game-runtime/evidence/iteration-0629/README.md) · [E0716](native-game-runtime/evidence/iteration-0714/README.md) · [E0717](native-game-runtime/evidence/iteration-0715/README.md)

<a id="s-look"></a>

### Взгляд, поворот корпуса и ориентация

[Анимационная система](#group-animation) · CANDIDATE · MEDIUM · вес 2 · оценка 0632 · сверка 0722

F `+---` A `+---` I `+---` V `????` P `????`

- **Подтверждено.** Отделены команды Actor и сценарной модели. В E0659 на первом визите измерены действительные входные углы и пересчитаны три слова проекции. Изменения корпуса и прицела ещё не применялись.
- **Остаётся.** Сопоставить углы, приоритеты, переходы и совместное действие прицела и позы.
- **Ограничение.** Подтвердить происхождение команд, порядок записи тела и углов относительно проверок контакта и реальный поворот при движении.
- **Зависимости.** [DObj · скелет, кости и теги](#s-dobj), [NPC AI · стек состояний и контроллеры](#s-state)
- **Исходники.** [bg_cod1_actor_look14.h](../../src/game/bg_cod1_actor_look14.h) · [bg_cod1_actor_body_turn14.h](../../src/game/bg_cod1_actor_body_turn14.h)
- **Материалы.** [E0296](native-game-runtime/evidence/iteration-0294/README.md) · [E0570](native-game-runtime/evidence/iteration-0568/README.md) · [E0577](native-game-runtime/evidence/iteration-0575/README.md) · [E0578](native-game-runtime/evidence/iteration-0576/README.md) · [E0656](native-game-runtime/evidence/iteration-0654/README.md) · [E0659](native-game-runtime/evidence/iteration-0657/README.md) · [E0665](native-game-runtime/evidence/iteration-0663/README.md) · [DR.E0570](../deferred-research/cases/E0570/HANDOFF.md) · [E0669](native-game-runtime/evidence/iteration-0667/README.md) · [E0672](native-game-runtime/evidence/iteration-0670/README.md) · [E0716](native-game-runtime/evidence/iteration-0714/README.md) · [E0718](native-game-runtime/evidence/iteration-0716/README.md) · [E0719](native-game-runtime/evidence/iteration-0717/README.md) · [E0720](native-game-runtime/evidence/iteration-0718/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md)

<a id="s-render"></a>

### Рендеринг · сцена и геометрия мира

[Графика и ресурсы](#group-graphics) · PARTIAL · MEDIUM · вес 3 · оценка 0632 · сверка 0658

F `++--` A `+---` I `+???` V `++--` P `????`

- **Подтверждено.** Есть игровой вывод Training, видны геометрия и персонажи на локальном программном OpenGL.
- **Остаётся.** Сопоставить проекцию, видимость поверхностей, глубину, сортировку и остальные карты.
- **Ограничение.** Нет аппаратной или покадровой визуальной приёмки.
- **Зависимости.** [BSP v59 и загрузка мира](#s-bsp), [CGAME · кадр и построение сцены](#s-cgame)
- **Исходники.** [tr_main.c](../../src/renderer/tr_main.c) · [tr_bsp.c](../../src/renderer/tr_bsp.c) · [tr_backend.c](../../src/renderer/tr_backend.c)
- **Материалы.** [renderer](native-game-runtime/RENDERER_STATUS.md) · [E0062](native-game-runtime/evidence/iteration-0060/README.md) · [view](CLIENT_ARCHITECTURE_AUDIT.md) · [E0658](native-game-runtime/evidence/iteration-0656/README.md) · [E0660](native-game-runtime/evidence/iteration-0658/README.md)

<a id="s-materials"></a>

### Материалы, шейдеры, текстуры и вода

[Графика и ресурсы](#group-graphics) · PARTIAL · LOW · вес 2 · оценка 0632 · сверка 0632

F `+???` A `????` I `+???` V `????` P `????`

- **Подтверждено.** В исходниках выделены материалы CoD и отдельная обработка воды.
- **Остаётся.** Проверить порядок слоёв, константы, текстуры и свойства воды на оригинальных сценах.
- **Ограничение.** Сборка модулей не подтверждает правильность материалов.
- **Зависимости.** [Рендеринг · сцена и геометрия мира](#s-render), [Реестры ресурсов, precache и configstrings](#s-resources)
- **Исходники.** [tr_shader.c](../../src/renderer/tr_shader.c) · [cod1_material_map.h](../../src/renderer/cod1_material_map.h) · [cod1_material_water_fixed2.h](../../src/renderer/cod1_material_water_fixed2.h)
- **Материалы.** [renderer](native-game-runtime/RENDERER_STATUS.md) · [E0062](native-game-runtime/evidence/iteration-0060/README.md) · [E0626](native-game-runtime/evidence/iteration-0624/README.md)

<a id="s-lighting"></a>

### Освещение, тени и туман

[Графика и ресурсы](#group-graphics) · PARTIAL · MEDIUM · вес 2 · оценка 0632 · сверка 0632

F `+???` A `????` I `+???` V `+???` P `????`

- **Подтверждено.** Есть обработка освещения и флаг тумана в результате кадра.
- **Остаётся.** Сопоставить световые карты, динамический свет, затенение и фактическую глубину тумана.
- **Ограничение.** Переданный параметр не определяет итоговый цвет кадра.
- **Зависимости.** [Рендеринг · сцена и геометрия мира](#s-render)
- **Исходники.** [tr_light.c](../../src/renderer/tr_light.c) · [cod1_local_light.h](../../src/renderer/cod1_local_light.h) · [bg_cod1_direct_fog.h](../../src/game/bg_cod1_direct_fog.h)
- **Материалы.** [renderer](native-game-runtime/RENDERER_STATUS.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0607](native-game-runtime/evidence/iteration-0605/README.md)

<a id="s-lod"></a>

### LOD и выбор видимых моделей

[Графика и ресурсы](#group-graphics) · PARTIAL · LOW · вес 1 · оценка 0632 · сверка 0632

F `????` A `????` I `????` V `????` P `????`

- **Подтверждено.** Найдены исходные точки выбора детализации персонажа.
- **Остаётся.** Проверить исходные пороги, масштаб, переключение и крайние расстояния.
- **Ограничение.** Нет сохранённого сравнения выбора LOD с оригиналом на общей сцене.
- **Зависимости.** [Рендеринг · сцена и геометрия мира](#s-render), [XModel · загрузка и состав моделей](#s-xmodel)
- **Исходники.** [cod1_actor_lod.h](../../src/renderer/cod1_actor_lod.h) · [tr_model.c](../../src/renderer/tr_model.c)
- **Материалы.** [renderer](native-game-runtime/RENDERER_STATUS.md) · [view](CLIENT_ARCHITECTURE_AUDIT.md)

<a id="s-fx"></a>

### FX, частицы и привязанные эффекты

[Графика и ресурсы](#group-graphics) · PARTIAL · MEDIUM · вес 2 · оценка 0632 · сверка 0716

F `+---` A `+---` I `+---` V `+---` P `????`

- **Подтверждено.** Есть обработка сценарных и материальных событий и части EFX.
- **Остаётся.** Классифицировать оставшиеся отказы, сверить частицы, время и привязки к тегам.
- **Ограничение.** В E0607 наблюдалось 14 отказов FX. Причины разделены не полностью.
- **Зависимости.** [Рендеринг · сцена и геометрия мира](#s-render), [GSC · notify, waittill, endon и полезная нагрузка](#s-events), [DObj · скелет, кости и теги](#s-dobj)
- **Исходники.** [cg_cod1_efx.h](../../src/cgame/cg_cod1_efx.h) · [cg_cod1_efx_script.inc](../../src/cgame/cg_cod1_efx_script.inc) · [cg_particles.c](../../src/cgame/cg_particles.c)
- **Материалы.** [renderer](native-game-runtime/RENDERER_STATUS.md) · [E0367](native-game-runtime/evidence/iteration-0365/README.md) · [E0607](native-game-runtime/evidence/iteration-0605/README.md) · [E0671](native-game-runtime/evidence/iteration-0669/README.md) · [E0717](native-game-runtime/evidence/iteration-0715/README.md) · [E0718](native-game-runtime/evidence/iteration-0716/README.md)

<a id="s-sound"></a>

### Звук · S_RegisterSound, алиасы и декодирование

[Клиентская часть](#group-client) · PARTIAL · MEDIUM · вес 2 · оценка 0632 · сверка 0728

F `++--` A `+---` I `+---` V `++--` P `????`

- **Подтверждено.** В игре загружены образцы, найдены алиасы, проверены отдельные MP3 и WAV.
- **Остаётся.** Сверить все правила выбора, кэширование, повторную загрузку и освобождение.
- **Ограничение.** Охват исходных вариантов банков и декодеров неполон.
- **Зависимости.** [Файловая система, PK3 и потоки](#s-fs), [Реестры ресурсов, precache и configstrings](#s-resources)
- **Исходники.** [snd_cod1_alias.h](../../src/client/snd_cod1_alias.h) · [snd_mem.c](../../src/client/snd_mem.c) · [snd_cod1_mp3.h](../../src/client/snd_cod1_mp3.h)
- **Материалы.** [audio](OPT_R56A1_SOUND_ALIAS_SCAN.md) · [E0143](native-game-runtime/evidence/iteration-0141/README.md) · [E0606](native-game-runtime/evidence/iteration-0604/README.md) · [E0607](native-game-runtime/evidence/iteration-0605/README.md) · [E0639](native-game-runtime/evidence/iteration-0637/README.md) · [E0649](native-game-runtime/evidence/iteration-0647/README.md) · [E0663](native-game-runtime/evidence/iteration-0661/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [E0692](native-game-runtime/evidence/iteration-0690/README.md) · [E0693](native-game-runtime/evidence/iteration-0691/README.md) · [E0706](native-game-runtime/evidence/iteration-0704/README.md) · [E0723](native-game-runtime/evidence/iteration-0721/README.md) · [E0730](native-game-runtime/evidence/iteration-0728/README.md)

<a id="s-mixer"></a>

### Микшер, пространственные каналы и вывод

[Клиентская часть](#group-client) · CANDIDATE · MEDIUM · вес 2 · оценка 0632 · сверка 0664

F `++--` A `+---` I `+---` V `++--` P `????`

- **Подтверждено.** В E0653 голос 178 удержан при 127 повторных пересечениях. Подтверждена ненулевая прибавка при смешивании до передачи на устройство.
- **Остаётся.** Сопоставить затухание, классы, фильтры, положение слушателя и аппаратный вывод.
- **Ограничение.** На A23 получено клиентское подтверждение STOP. Проверить сохранение фазы, переходы пустого окна и соседние конечные голоса в игре. Аппаратный вывод не проверен.
- **Зависимости.** [Звук · S_RegisterSound, алиасы и декодирование](#s-sound), [Клиент ENGINE · подключение и смена состояния](#s-client)
- **Исходники.** [snd_mix.c](../../src/client/snd_mix.c) · [snd_dma.c](../../src/client/snd_dma.c) · [snd_al_lab.inc](../../src/client/snd_al_lab.inc)
- **Материалы.** [E0171](native-game-runtime/evidence/iteration-0169/README.md) · [E0180](native-game-runtime/evidence/iteration-0178/README.md) · [E0184](native-game-runtime/evidence/iteration-0182/README.md) · [E0606](native-game-runtime/evidence/iteration-0604/README.md) · [E0607](native-game-runtime/evidence/iteration-0605/README.md) · [E0637](native-game-runtime/evidence/iteration-0635/README.md) · [E0639](native-game-runtime/evidence/iteration-0637/README.md) · [E0649](native-game-runtime/evidence/iteration-0647/README.md) · [E0653](native-game-runtime/evidence/iteration-0651/README.md) · [E0655](native-game-runtime/evidence/iteration-0653/README.md) · [E0663](native-game-runtime/evidence/iteration-0661/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md)

<a id="s-loops"></a>

### Циклический звук, окружение и музыка

[Клиентская часть](#group-client) · CANDIDATE · HIGH · вес 2 · оценка 0632 · сверка 0662

F `++--` A `+---` I `+---` V `++--` P `????`

- **Подтверждено.** Разделены образцы и потоки. WAV зацикливается в пределах данных. На участке Pathfinder в E0653 один голос дожил до STOP. В E0655 чистый ENGINE A23 принял STOP, клиент завершил слежение и сервер подтвердил команду 8.
- **Остаётся.** Проверить смену ресурса и сцены, конечных соседей, пустые окна на устройстве, повторный вход, музыку и другие карты.
- **Ограничение.** В чистом ENGINE нет наблюдателей смешивания. Внутреннюю фазу и слышимость нельзя восстановить по квитанциям.
- **Зависимости.** [Микшер, пространственные каналы и вывод](#s-mixer), [Серверный кадр и планировщик GAME](#s-server), [CGAME · кадр и построение сцены](#s-cgame)
- **Исходники.** [snd_cod1_loop_sound.inc](../../src/client/snd_cod1_loop_sound.inc) · [snd_cod1_ambient.inc](../../src/client/snd_cod1_ambient.inc) · [snd_cod1_music.inc](../../src/client/snd_cod1_music.inc) · [g_cod1_loop_delivery_host.inc](../../src/game/gsc_host/g_cod1_loop_delivery_host.inc) · [cg_cod1_loop_sound.inc](../../src/cgame/cg_cod1_loop_sound.inc)
- **Материалы.** [E0591](native-game-runtime/evidence/iteration-0589/README.md) · [E0606](native-game-runtime/evidence/iteration-0604/README.md) · [E0607](native-game-runtime/evidence/iteration-0605/README.md) · [E0637](native-game-runtime/evidence/iteration-0635/README.md) · [E0639](native-game-runtime/evidence/iteration-0637/README.md) · [E0641](native-game-runtime/evidence/iteration-0639/README.md) · [E0642](native-game-runtime/evidence/iteration-0640/README.md) · [E0649](native-game-runtime/evidence/iteration-0647/README.md) · [E0653](native-game-runtime/evidence/iteration-0651/README.md) · [E0655](native-game-runtime/evidence/iteration-0653/README.md) · [E0656](native-game-runtime/evidence/iteration-0654/README.md) · [E0659](native-game-runtime/evidence/iteration-0657/README.md) · [E0664](native-game-runtime/evidence/iteration-0662/README.md)

<a id="s-dialogue"></a>

### Диалоги, голос и sounddone

[Клиентская часть](#group-client) · CANDIDATE · HIGH · вес 2 · оценка 0632 · сверка 0721

F `++--` A `++--` I `+---` V `++--` P `????`

- **Подтверждено.** В естественном прохождении брифинга прослежены все 20 реплик до sounddone и пробуждения задачи. В Training подтверждены семь завершений Moody и два порядка запуска полосы относительно окончания первой реплики Elder. Последний запрос Moody остался открытым. В E0666 подтверждены 19 новых полных цепочек после закрытия шестой цели и 20 завершений реплик брифинга при вмешательстве старой очереди ввода. Для 174/563 видно только уведомление. В E0667 подтверждены обе цепочки Elder и начало движения во время второй. В брифинге 20 завершений без повтора очереди. В позднем окне Training для 174/669 видно только уведомление. E0671. Брифинг прошёл с 20 пробуждениями. В испытательном WolfSP нет двух отметок микшера. Полная проверка A74 и A86 отклонена.
- **Остаётся.** Проверить пропуск, конкурирующие реплики и прерывание при смене уровня.
- **Ограничение.** На прежнем варианте зафиксировано истечение ожидания. Нужна воспроизводимость по остальным ветвям.
- **Зависимости.** [Микшер, пространственные каналы и вывод](#s-mixer), [GSC · notify, waittill, endon и полезная нагрузка](#s-events), [CGAME · кадр и построение сцены](#s-cgame)
- **Исходники.** [snd_cod1_voice.inc](../../src/client/snd_cod1_voice.inc) · [cg_cod1_sound_notify.inc](../../src/cgame/cg_cod1_sound_notify.inc) · [g_cod1_script_sound_notify_host.inc](../../src/game/gsc_host/g_cod1_script_sound_notify_host.inc)
- **Материалы.** [E0338](native-game-runtime/evidence/iteration-0336/README.md) · [E0597](native-game-runtime/evidence/iteration-0595/README.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0663](native-game-runtime/evidence/iteration-0661/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [E0667](native-game-runtime/evidence/iteration-0665/README.md) · [E0669](native-game-runtime/evidence/iteration-0667/README.md) · [E0670](native-game-runtime/evidence/iteration-0668/README.md) · [E0671](native-game-runtime/evidence/iteration-0669/README.md) · [E0673](native-game-runtime/evidence/iteration-0671/README.md) · [E0674](native-game-runtime/evidence/iteration-0672/README.md) · [E0675](native-game-runtime/evidence/iteration-0673/README.md) · [E0676](native-game-runtime/evidence/iteration-0674/README.md) · [E0723](native-game-runtime/evidence/iteration-0721/README.md)

<a id="s-player"></a>

### Игрок · состояние и управление

[Игровые механики](#group-gameplay) · CANDIDATE · HIGH · вес 3 · оценка 0632 · сверка 0670

F `++--` A `+---` I `+---` V `++--` P `????`

- **Подтверждено.** Игрок проходит Training. Проверены жизнь объекта, запреты ввода и переход после привязки.
- **Остаётся.** Сопоставить все режимы управления, смерть, возрождение, переход через сохранение.
- **Ограничение.** Комбинации режимов и карт остаются открытыми.
- **Зависимости.** [Windows, клавиатура, мышь и usercmd](#s-input), [GAME · сущности и жизненный цикл уровня](#s-game)
- **Исходники.** [g_active.c](../../src/game/g_active.c) · [g_cod1_player_lifetime.inc](../../src/game/g_cod1_player_lifetime.inc)
- **Материалы.** [player](OPT_R57A2C_NATIVE_PLAYER_ADMISSION.md) · [E0438](native-game-runtime/evidence/iteration-0436/README.md) · [E0507](native-game-runtime/evidence/iteration-0505/README.md) · [E0593](native-game-runtime/evidence/iteration-0591/README.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0637](native-game-runtime/evidence/iteration-0635/README.md) · [E0639](native-game-runtime/evidence/iteration-0637/README.md) · [E0652](native-game-runtime/evidence/iteration-0650/README.md) · [E0653](native-game-runtime/evidence/iteration-0651/README.md) · [E0654](native-game-runtime/evidence/iteration-0652/README.md) · [E0656](native-game-runtime/evidence/iteration-0654/README.md) · [E0664](native-game-runtime/evidence/iteration-0662/README.md) · [E0672](native-game-runtime/evidence/iteration-0670/README.md)

<a id="s-pmove"></a>

### PMove · физика игрока, стойки и лестницы

[Игровые механики](#group-gameplay) · CANDIDATE · MEDIUM · вес 3 · оценка 0632 · сверка 0670

F `++--` A `+---` I `+---` V `++--` P `????`

- **Подтверждено.** Подтверждены отдельные переходы стоек, проверка пространства над игроком и состояние земли после спуска. В Pathfinder начальный Pmove выполнил два подшага с четырьмя обращениями к миру и пустым списком касаний.
- **Остаётся.** Сверить точные позиции, ускорения, лестницы, переходы и высоту глаз по командам.
- **Ограничение.** Нет полных пар траекторий.
- **Зависимости.** [Игрок · состояние и управление](#s-player), [CM и SV · формы, маски и трассировка](#s-collision)
- **Исходники.** [bg_pmove.c](../../src/game/bg_pmove.c) · [bg_cod1_stance_move.h](../../src/game/bg_cod1_stance_move.h)
- **Материалы.** [E0447](native-game-runtime/evidence/iteration-0445/README.md) · [E0448](native-game-runtime/evidence/iteration-0446/README.md) · [E0449](native-game-runtime/evidence/iteration-0447/README.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0607](native-game-runtime/evidence/iteration-0605/README.md) · [E0664](native-game-runtime/evidence/iteration-0662/README.md) · [E0672](native-game-runtime/evidence/iteration-0670/README.md)

<a id="s-player-link"></a>

### Связанный игрок, транспорт и история взгляда

[Игровые механики](#group-gameplay) · CANDIDATE · HIGH · вес 2 · оценка 0632 · сверка 0669

F `++--` A `++--` I `+---` V `++--` P `????`

- **Подтверждено.** Есть связанная поза, передача углов и снятие связи в Pathfinder. E0671. На 85/61 зарегистрированы снятие запрета, отсоединение и 350 наблюдений на земле без движения.
- **Остаётся.** Проверить историю глаз, коррекции при повторном входе и переходы между всеми родителями.
- **Ограничение.** Положение и углы камеры на клиенте не сопоставлены полностью.
- **Зависимости.** [Игрок · состояние и управление](#s-player), [Крепления, модели оружия и связи по тегам](#s-attachments), [Связи сущностей · linkto, unlink и обход дочерних объектов](#s-entity-link)
- **Исходники.** [g_cod1_player_body_angles.inc](../../src/game/g_cod1_player_body_angles.inc) · [cod1_player_view_angles14.h](../../src/qcommon/cod1_player_view_angles14.h)
- **Материалы.** [E0442](native-game-runtime/evidence/iteration-0440/README.md) · [E0443](native-game-runtime/evidence/iteration-0441/README.md) · [E0444](native-game-runtime/evidence/iteration-0442/README.md) · [E0450](native-game-runtime/evidence/iteration-0448/README.md) · [E0458](native-game-runtime/evidence/iteration-0456/README.md) · [E0607](native-game-runtime/evidence/iteration-0605/README.md) · [E0635](native-game-runtime/evidence/iteration-0633/README.md) · [E0636](native-game-runtime/evidence/iteration-0634/README.md) · [E0637](native-game-runtime/evidence/iteration-0635/README.md) · [E0671](native-game-runtime/evidence/iteration-0669/README.md)

<a id="s-weapon"></a>

### Оружие · определения, режимы и выбор

[Игровые механики](#group-gameplay) · PARTIAL · MEDIUM · вес 3 · оценка 0632 · сверка 0730

F `++--` A `+---` I `+---` V `++--` P `????`

- **Подтверждено.** Читаются описания оружия. В Training доступны выдача и применение оружия. В E0666 подтверждён расход для 12 выстрелов M1 и ещё 16 на целях 6–8, с выбором и повторным использованием винтовки 42.
- **Остаётся.** Свести все типы, режимы огня, переключения, ADS и длительности.
- **Ограничение.** Нет полной матрицы оригинального арсенала.
- **Зависимости.** [Реестры ресурсов, precache и configstrings](#s-resources), [Игрок · состояние и управление](#s-player)
- **Исходники.** [bg_cod1_weapondef.h](../../src/game/bg_cod1_weapondef.h) · [bg_cod1_weapon_io.h](../../src/game/bg_cod1_weapon_io.h) · [g_cod1_player_slot_weapon.inc](../../src/game/gsc_host/g_cod1_player_slot_weapon.inc)
- **Материалы.** [E0037](native-game-runtime/evidence/iteration-0035/README.md) · [E0083](native-game-runtime/evidence/iteration-0081/README.md) · [E0087](native-game-runtime/evidence/iteration-0085/README.md) · [E0525](native-game-runtime/evidence/iteration-0523/README.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0662](native-game-runtime/evidence/iteration-0660/README.md) · [E0663](native-game-runtime/evidence/iteration-0661/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [E0669](native-game-runtime/evidence/iteration-0667/README.md) · [E0715](native-game-runtime/evidence/iteration-0713/README.md) · [E0728](native-game-runtime/evidence/iteration-0726/README.md) · [E0729](native-game-runtime/evidence/iteration-0727/README.md) · [E0730](native-game-runtime/evidence/iteration-0728/README.md) · [E0731](native-game-runtime/evidence/iteration-0729/README.md) · [E0732](native-game-runtime/evidence/iteration-0730/README.md)

<a id="s-inventory"></a>

### Инвентарь, боезапас и предметы

[Игровые механики](#group-gameplay) · CANDIDATE · HIGH · вес 2 · оценка 0635 · сверка 0717

F `++--` A `+---` I `+---` V `++--` P `????`

- **Подтверждено.** Подтверждены отдельные операции инвентаря, выброса и создания сценарного предмета. В кандидате непосредственная выдача предмета сохраняет его в списке области, а NPC не вызывает для него проверку капсулой. Для M1 в Training подтверждены выдачи 15/75 и 15/165, затем перенос шести патронов из резерва в магазин. В E0666 смена пары на 36,42 предшествовала фактическому выбору 42 через H. Смена на 12,42 подтверждена отдельно.
- **Остаётся.** Сверить лимиты, повторный подбор, все варианты выпадения и сохранение.
- **Ограничение.** Отклонено удаление gun_on_ground. Предмет 547 наблюдался в области раньше, но целевой слот delete не записан. Открыты подбор и другие варианты создания.
- **Зависимости.** [Оружие · определения, режимы и выбор](#s-weapon), [GAME · сущности и жизненный цикл уровня](#s-game), [Связи сущностей · linkto, unlink и обход дочерних объектов](#s-entity-link), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](#s-entity-lifetime)
- **Исходники.** [bg_cod1_inventory.h](../../src/game/bg_cod1_inventory.h) · [g_cod1_item_lifecycle.inc](../../src/game/gsc_host/g_cod1_item_lifecycle.inc)
- **Материалы.** [E0513](native-game-runtime/evidence/iteration-0511/README.md) · [E0521](native-game-runtime/evidence/iteration-0519/README.md) · [E0602](native-game-runtime/evidence/iteration-0600/README.md) · [E0607](native-game-runtime/evidence/iteration-0605/README.md) · [E0635](native-game-runtime/evidence/iteration-0633/README.md) · [E0636](native-game-runtime/evidence/iteration-0634/README.md) · [E0637](native-game-runtime/evidence/iteration-0635/README.md) · [E0639](native-game-runtime/evidence/iteration-0637/README.md) · [E0662](native-game-runtime/evidence/iteration-0660/README.md) · [E0663](native-game-runtime/evidence/iteration-0661/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [DR.E0640](../deferred-research/cases/E0640/HANDOFF.md) · [E0669](native-game-runtime/evidence/iteration-0667/README.md) · [E0719](native-game-runtime/evidence/iteration-0717/README.md)

<a id="s-ballistics"></a>

### Баллистика, bullet trace и попадания

[Игровые механики](#group-gameplay) · CANDIDATE · MEDIUM · вес 3 · оценка 0632 · сверка 0713

F `+---` A `+---` I `+---` V `????` P `????`

- **Подтверждено.** Есть путь трассы и частная проверка физической позы модели.
- **Остаётся.** Сопоставить все материалы, баллистические ветви, зоны попадания и реакцию.
- **Ограничение.** Обычный выстрел в игре не подтверждает точность участков попадания.
- **Зависимости.** [Оружие · определения, режимы и выбор](#s-weapon), [CM и SV · формы, маски и трассировка](#s-collision), [DObj · скелет, кости и теги](#s-dobj), [Физические материалы · C1Surface14, surfacetype, groundType и wheelSurface](#s-surface)
- **Исходники.** [bg_cod1_bullet_trace14.h](../../src/game/bg_cod1_bullet_trace14.h) · [g_cod1_bullet_trace.inc](../../src/game/gsc_host/g_cod1_bullet_trace.inc)
- **Материалы.** [E0074](native-game-runtime/evidence/iteration-0072/README.md) · [E0355](native-game-runtime/evidence/iteration-0353/README.md) · [E0361](native-game-runtime/evidence/iteration-0359/README.md) · [E0362](native-game-runtime/evidence/iteration-0360/README.md) · [E0638](native-game-runtime/evidence/iteration-0636/README.md) · [E0715](native-game-runtime/evidence/iteration-0713/README.md)

<a id="s-grenades"></a>

### Гранаты, полёт, прогноз и подбор

[Игровые механики](#group-gameplay) · CANDIDATE · HIGH · вес 2 · оценка 0664 · сверка 0714

F `++--` A `++--` I `+---` V `++--` P `????`

- **Подтверждено.** Проверены отдельные стадии полёта, повторная трасса и вызовы Actor. В Training пройден учебный участок. В обычной GAME E0666 от шести подборов и пяти подтверждённых расходов прослежены три разных срабатывания R226 и выполнение цели 9. У последнего срабатывания awakened=0, завершение подтверждает состояние цели на снимке 1073. В E0667 до первого снимка с завершением цели 9 были два сообщения R226. Третье зарегистрировано после дополнительного броска при уже закрытой цели. История прямого контакта не установлена. E0715. В Pathfinder два прохода Lite до маяка начались с разных атак на часового. Исправлены бросок гранаты, урон от взрыва и переход от бега к гибели. В 365 после установки маяка первый десантник снизился до высоты 107,4.
- **Остаётся.** Проследить реальный бой, смену владельца, отскок и контакты на разных картах.
- **Ограничение.** Поддержаны отдельные вызовы, общая матрица боевого применения открыта.
- **Зависимости.** [CM и SV · формы, маски и трассировка](#s-collision), [Оружие · определения, режимы и выбор](#s-weapon), [NPC AI · стек состояний и контроллеры](#s-state)
- **Исходники.** [bg_cod1_grenade_math.h](../../src/game/bg_cod1_grenade_math.h) · [g_cod1_grenade.h](../../src/game/g_cod1_grenade.h) · [g_cod1_grenade_player_natives.inc](../../src/game/gsc_host/g_cod1_grenade_player_natives.inc)
- **Материалы.** [E0340](native-game-runtime/evidence/iteration-0338/README.md) · [E0364](native-game-runtime/evidence/iteration-0362/README.md) · [E0366](native-game-runtime/evidence/iteration-0364/README.md) · [E0388](native-game-runtime/evidence/iteration-0386/README.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [E0667](native-game-runtime/evidence/iteration-0665/README.md) · [E0669](native-game-runtime/evidence/iteration-0667/README.md) · [E0715](native-game-runtime/evidence/iteration-0713/README.md) · [E0716](native-game-runtime/evidence/iteration-0714/README.md)

<a id="s-damage"></a>

### Здоровье, урон и события попадания

[Игровые механики](#group-gameplay) · CANDIDATE · MEDIUM · вес 3 · оценка 0632 · сверка 0722

F `+---` A `+---` I `+---` V `????` P `????`

- **Подтверждено.** Реализованы случаи контактного урона и передачи источника в VM.
- **Остаётся.** Сверить все типы урона, броню при наличии, смерть, взрыв и причинные уведомления.
- **Ограничение.** Приёмка полного взаимодействия оружия и Actor отсутствует.
- **Зависимости.** [GAME · сущности и жизненный цикл уровня](#s-game), [GSC · notify, waittill, endon и полезная нагрузка](#s-events)
- **Исходники.** [g_combat.c](../../src/game/g_combat.c) · [g_cod1_damage_source.inc](../../src/game/gsc_host/g_cod1_damage_source.inc)
- **Материалы.** [E0298](native-game-runtime/evidence/iteration-0296/README.md) · [E0463](native-game-runtime/evidence/iteration-0461/README.md) · [E0466](native-game-runtime/evidence/iteration-0464/README.md) · [E0517](native-game-runtime/evidence/iteration-0515/README.md) · [E0714](native-game-runtime/evidence/iteration-0712/README.md) · [E0715](native-game-runtime/evidence/iteration-0713/README.md) · [E0716](native-game-runtime/evidence/iteration-0714/README.md) · [E0718](native-game-runtime/evidence/iteration-0716/README.md) · [E0719](native-game-runtime/evidence/iteration-0717/README.md) · [E0720](native-game-runtime/evidence/iteration-0718/README.md) · [E0721](native-game-runtime/evidence/iteration-0719/README.md) · [E0722](native-game-runtime/evidence/iteration-0720/README.md) · [E0723](native-game-runtime/evidence/iteration-0721/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md)

<a id="s-trigger"></a>

### Триггеры, области и активация

[Игровые механики](#group-gameplay) · CANDIDATE · HIGH · вес 3 · оценка 0632 · сверка 0726

F `++--` A `++--` I `+---` V `++--` P `????`

- **Подтверждено.** На Pathfinder подтверждены активации и 30 пар touch с моделями *33 и *32. E0672. R204 допускает штатное снятие связи триггера при удалении. На отдельной паре 85/61 в Pathfinder подтверждены поворот и движение до повторного animscripted. E0716. После взрыва завершена передача тела часового. В Pathfinder две командные зоны сработали по касанию. Боец отсоединился с активной анимацией. Следующая остановка на setgoalentity игрока в строке 1009.
- **Остаётся.** Завершить несколько контактов, обработчики, маски команд и trigger_friendlychain.
- **Ограничение.** При наличии предмета действуют оба уведомления для *32. Четыре trigger_friendlychain требуют отдельного конструктора.
- **Зависимости.** [GAME · сущности и жизненный цикл уровня](#s-game), [CM и SV · формы, маски и трассировка](#s-collision), [GSC · notify, waittill, endon и полезная нагрузка](#s-events), [Инвентарь, боезапас и предметы](#s-inventory)
- **Исходники.** [g_trigger.c](../../src/game/g_trigger.c) · [g_cod1_trigger_queue_host.inc](../../src/game/gsc_host/g_cod1_trigger_queue_host.inc)
- **Материалы.** [E0298](native-game-runtime/evidence/iteration-0296/README.md) · [E0600](native-game-runtime/evidence/iteration-0598/README.md) · [E0629](native-game-runtime/evidence/iteration-0627/README.md) · [E0630](native-game-runtime/evidence/iteration-0628/README.md) · [E0631](native-game-runtime/evidence/iteration-0629/README.md) · [E0635](native-game-runtime/evidence/iteration-0633/README.md) · [E0636](native-game-runtime/evidence/iteration-0634/README.md) · [E0637](native-game-runtime/evidence/iteration-0635/README.md) · [E0639](native-game-runtime/evidence/iteration-0637/README.md) · [E0664](native-game-runtime/evidence/iteration-0662/README.md) · [E0665](native-game-runtime/evidence/iteration-0663/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [DR.E0630](../deferred-research/cases/E0630/HANDOFF.md) · [E0669](native-game-runtime/evidence/iteration-0667/README.md) · [E0672](native-game-runtime/evidence/iteration-0670/README.md) · [E0674](native-game-runtime/evidence/iteration-0672/README.md) · [E0707](native-game-runtime/evidence/iteration-0705/README.md) · [E0708](native-game-runtime/evidence/iteration-0706/README.md) · [E0709](native-game-runtime/evidence/iteration-0707/README.md) · [E0710](native-game-runtime/evidence/iteration-0708/README.md) · [E0711](native-game-runtime/evidence/iteration-0709/README.md) · [E0712](native-game-runtime/evidence/iteration-0710/README.md) · [E0716](native-game-runtime/evidence/iteration-0714/README.md) · [E0717](native-game-runtime/evidence/iteration-0715/README.md) · [E0722](native-game-runtime/evidence/iteration-0720/README.md) · [E0723](native-game-runtime/evidence/iteration-0721/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md) · [E0728](native-game-runtime/evidence/iteration-0726/README.md)

<a id="s-use"></a>

### Интерактивные объекты и trigger_use

[Игровые механики](#group-gameplay) · CANDIDATE · MEDIUM · вес 2 · оценка 0632 · сверка 0667

F `+---` A `+---` I `+---` V `????` P `????`

- **Подтверждено.** Есть операции подсказки, группы и запроса клавиши. В E0663 два нажатия V с подсказками 26 и 27 привели к выбору 171 и 152. В E0666 проверены подбор оружия, боеприпасов и заряда, смена цели на стену и установка с последующим отходом.
- **Остаётся.** Связать выбор цели, приоритет, строку, команду use и сброс на всём наборе объектов.
- **Ограничение.** Нужна сквозная проверка общего пути за пределами Training.
- **Зависимости.** [Триггеры, области и активация](#s-trigger), [Игрок · состояние и управление](#s-player)
- **Исходники.** [g_cod1_entity_hints.inc](../../src/game/gsc_host/g_cod1_entity_hints.inc) · [g_trigger.c](../../src/game/g_trigger.c)
- **Материалы.** [E0462](native-game-runtime/evidence/iteration-0460/README.md) · [E0508](native-game-runtime/evidence/iteration-0506/README.md) · [E0566](native-game-runtime/evidence/iteration-0564/README.md) · [E0583](native-game-runtime/evidence/iteration-0581/README.md) · [E0662](native-game-runtime/evidence/iteration-0660/README.md) · [E0663](native-game-runtime/evidence/iteration-0661/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [E0669](native-game-runtime/evidence/iteration-0667/README.md)

<a id="s-turret"></a>

### Стационарное оружие и турели

[Игровые механики](#group-gameplay) · PARTIAL · MEDIUM · вес 2 · оценка 0632 · сверка 0720

F `++--` A `+---` I `+---` V `+---` P `????`

- **Подтверждено.** Есть установка, посадка, поза и события стрельбы, учебный участок пройден.
- **Остаётся.** Свести свободное, управляемое NPC и игровое состояния, обслуживание всех карт.
- **Ограничение.** Остаётся специализированное обслуживание части сценариев.
- **Зависимости.** [Оружие · определения, режимы и выбор](#s-weapon), [DObj · скелет, кости и теги](#s-dobj), [NPC AI · стек состояний и контроллеры](#s-state)
- **Исходники.** [bg_cod1_turret_mount.h](../../src/game/bg_cod1_turret_mount.h) · [g_cod1_turret_host.inc](../../src/game/gsc_host/g_cod1_turret_host.inc)
- **Материалы.** [actors](ACTOR_ARCHITECTURE_AUDIT.md) · [E0089](native-game-runtime/evidence/iteration-0087/README.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0721](native-game-runtime/evidence/iteration-0719/README.md) · [E0722](native-game-runtime/evidence/iteration-0720/README.md)

<a id="s-vehicles"></a>

### Транспорт · VehicleNode, движение и события

[Игровые механики](#group-gameplay) · CANDIDATE · HIGH · вес 2 · оценка 0632 · сверка 0720

F `++--` A `+---` I `+---` V `++--` P `????`

- **Подтверждено.** Есть граф и обновление транспорта. В игре событие reached_end_node разбудило ожидающую задачу. E0713. Самолёт получил animdone. После установки маяка и начала десантирования сценарий создал бойца с углами точки появления. Следующая остановка на запуске потока у нового получателя.
- **Остаётся.** Проверить разные классы, аварийное удаление, столкновения и управление.
- **Ограничение.** Не показано визуальное совпадение всего пути и всех моделей.
- **Зависимости.** [GAME · сущности и жизненный цикл уровня](#s-game), [GSC · notify, waittill, endon и полезная нагрузка](#s-events), [Крепления, модели оружия и связи по тегам](#s-attachments), [Физические материалы · C1Surface14, surfacetype, groundType и wheelSurface](#s-surface)
- **Исходники.** [bg_cod1_vehicle_graph14.h](../../src/game/bg_cod1_vehicle_graph14.h) · [g_cod1_vehicle_frame.inc](../../src/game/gsc_host/g_cod1_vehicle_frame.inc)
- **Материалы.** [E0268](native-game-runtime/evidence/iteration-0266/README.md) · [E0523](native-game-runtime/evidence/iteration-0521/README.md) · [E0524](native-game-runtime/evidence/iteration-0522/README.md) · [E0606](native-game-runtime/evidence/iteration-0604/README.md) · [E0638](native-game-runtime/evidence/iteration-0636/README.md) · [E0712](native-game-runtime/evidence/iteration-0710/README.md) · [E0713](native-game-runtime/evidence/iteration-0711/README.md) · [E0715](native-game-runtime/evidence/iteration-0713/README.md) · [E0717](native-game-runtime/evidence/iteration-0715/README.md) · [E0721](native-game-runtime/evidence/iteration-0719/README.md) · [E0722](native-game-runtime/evidence/iteration-0720/README.md)

<a id="s-objectives"></a>

### Цели миссии и сценарное продвижение

[Восстановление кампании](#group-campaign) · CANDIDATE · HIGH · вес 3 · оценка 0632 · сверка 0672

F `++--` A `+---` I `+---` V `++--` P `????`

- **Подтверждено.** В прежней композиции пройдены 11 целей Training. Исходная первая цель Pathfinder наблюдалась через CGAME. В обычной GAME E0663 на шаге 481 пятая цель завершена и шестая активна. В обычной GAME E0666 наблюдались все 11 выполненных целей Training на 681800 мс и затем запрос экрана победы. Для того же GAME в E0667 закрыты все 11 целей к снимку 1548 на 761150 мс. Последующая проба 1549 подтверждена.
- **Остаётся.** Сверить создание, изменение, снятие и восстановление целей на остальных картах.
- **Ограничение.** Подтверждена только часть кампании.
- **Зависимости.** [GSC · встроенные методы и поля объектов](#s-natives), [Триггеры, области и активация](#s-trigger)
- **Исходники.** [g_cod1_objective_host.inc](../../src/game/gsc_host/g_cod1_objective_host.inc) · [gsc_vm_objectives.inc](../../src/game/cod1_gsc/gsc_vm_objectives.inc)
- **Материалы.** [E0338](native-game-runtime/evidence/iteration-0336/README.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0607](native-game-runtime/evidence/iteration-0605/README.md) · [E0657](native-game-runtime/evidence/iteration-0655/README.md) · [E0658](native-game-runtime/evidence/iteration-0656/README.md) · [E0660](native-game-runtime/evidence/iteration-0658/README.md) · [E0661](native-game-runtime/evidence/iteration-0659/README.md) · [E0662](native-game-runtime/evidence/iteration-0660/README.md) · [E0663](native-game-runtime/evidence/iteration-0661/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [E0667](native-game-runtime/evidence/iteration-0665/README.md) · [E0669](native-game-runtime/evidence/iteration-0667/README.md) · [E0671](native-game-runtime/evidence/iteration-0669/README.md) · [E0674](native-game-runtime/evidence/iteration-0672/README.md)

<a id="s-transition"></a>

### Переходы между миссиями и старт карты

[Восстановление кампании](#group-campaign) · CANDIDATE · HIGH · вес 3 · оценка 0632 · сверка 0669

F `++--` A `+---` I `+---` V `++--` P `????`

- **Подтверждено.** В E0598 подтверждён путь Training → us_intro → запуск исходного Pathfinder в одном процессе. В E0607 отдельно пройдено приземление. В E0666 после выбора Next Level запущен us_intro. Повторный ввод ограничивает приёмку. На 802850 мс поставлена в очередь Pathfinder, в этом составе доступен только R78. В E0667 переход к us_intro выполнен без зарегистрированного повтора команд. Все 20 реплик завершены. Очередь Pathfinder на 882150 мс, затем только начальный туман R78. E0671. На отдельной паре 85/61 в одном процессе подтверждены 11 целей Training, все 20 реплик и запуск исходного Pathfinder до посадки. В 77/59 нет полной пары запуска.
- **Остаётся.** Повторить на согласованной сборке после правок NPC и расширить охват карт без подмены сценариев.
- **Ограничение.** После посадки E0639 прошёл step, затем R204 отклонил удаление в 21450 мс. Естественная цепочка E0598 относится к прежней сборке.
- **Зависимости.** [UI · меню, сложность и запуск миссии](#s-ui), [Владелец программы карты, session и INIT](#s-bootstrap), [Цели миссии и сценарное продвижение](#s-objectives)
- **Исходники.** [sv_init.c](../../src/server/sv_init.c) · [g_cod1_campaign_entry47.h](../../src/game/gsc_host/g_cod1_campaign_entry47.h)
- **Материалы.** [E0338](native-game-runtime/evidence/iteration-0336/README.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0607](native-game-runtime/evidence/iteration-0605/README.md) · [E0631](native-game-runtime/evidence/iteration-0629/README.md) · [E0635](native-game-runtime/evidence/iteration-0633/README.md) · [E0637](native-game-runtime/evidence/iteration-0635/README.md) · [E0639](native-game-runtime/evidence/iteration-0637/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [E0667](native-game-runtime/evidence/iteration-0665/README.md) · [DR.E0640](../deferred-research/cases/E0640/HANDOFF.md) · [E0669](native-game-runtime/evidence/iteration-0667/README.md) · [E0671](native-game-runtime/evidence/iteration-0669/README.md)

<a id="s-campaign-life"></a>

### Кампания · состояние между уровнями и главы

[Восстановление кампании](#group-campaign) · PARTIAL · MEDIUM · вес 3 · оценка 0632 · сверка 0669

F `+---` A `+---` I `+---` V `+---` P `????`

- **Подтверждено.** Подтверждён один маршрут вступления и загрузка следующей карты. E0671. В отдельном составе пройдены две последовательные смены карты вплоть до первой цели и посадки в Pathfinder.
- **Остаётся.** Учесть перенос инвентаря, статистику, доступные главы, завершение и смены кампаний.
- **Ограничение.** Нет приёмки всей последовательности миссий.
- **Зависимости.** [Переходы между миссиями и старт карты](#s-transition), [Игрок · состояние и управление](#s-player)
- **Исходники.** [g_cod1_campaign_lane47.h](../../src/game/gsc_host/g_cod1_campaign_lane47.h) · [g_cod1_campaign_api47.h](../../src/game/g_cod1_campaign_api47.h)
- **Материалы.** [campaignLane](OPT_R47E_CAMPAIGN_LANE.md) · [campaign](native-game-runtime/CAMPAIGN_STATUS.md) · [E0598](native-game-runtime/evidence/iteration-0596/README.md) · [E0641](native-game-runtime/evidence/iteration-0639/README.md) · [E0642](native-game-runtime/evidence/iteration-0640/README.md) · [E0667](native-game-runtime/evidence/iteration-0665/README.md) · [E0669](native-game-runtime/evidence/iteration-0667/README.md) · [E0671](native-game-runtime/evidence/iteration-0669/README.md)

<a id="s-save"></a>

### Сохранение, загрузка и автосохранение

[Восстановление кампании](#group-campaign) · BLOCKED · MEDIUM · вес 3 · оценка 0632 · сверка 0672

F `+---` A `+---` I `+---` V `----` P `????`

- **Подтверждено.** Имеются обработчик сохранения и отдельные поля состояния игрока и Actor.
- **Остаётся.** Восстановить граф VM, ожидания, ссылки, анимацию и владельцев, затем проверить save→load→продолжение.
- **Ограничение.** В E0607 зафиксированы три отказа. Нет рабочего полного восстановления состояния.
- **Зависимости.** [GAME · сущности и жизненный цикл уровня](#s-game), [GSC VM · задачи и кадры вызова](#s-vm), [Игрок · состояние и управление](#s-player)
- **Исходники.** [g_save.c](../../src/game/g_save.c) · [g_cod1_save_game_host.inc](../../src/game/gsc_host/g_cod1_save_game_host.inc) · [g_cod1_actor_save.h](../../src/game/g_cod1_actor_save.h)
- **Материалы.** [save](OPT_R57A2B_SAVE_STARTUP_OWNER.md) · [npc](native-npc-ai/NPC_AI_SYSTEM_INVENTORY.json) · [E0445](native-game-runtime/evidence/iteration-0443/README.md) · [E0607](native-game-runtime/evidence/iteration-0605/README.md) · [E0663](native-game-runtime/evidence/iteration-0661/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [E0667](native-game-runtime/evidence/iteration-0665/README.md) · [E0669](native-game-runtime/evidence/iteration-0667/README.md) · [E0671](native-game-runtime/evidence/iteration-0669/README.md) · [E0672](native-game-runtime/evidence/iteration-0670/README.md) · [E0674](native-game-runtime/evidence/iteration-0672/README.md)

<a id="s-legacy-ai"></a>

### RTCW · AI_Cast, AAS и Botlib

[Архитектурная самостоятельность от RTCW](#group-legacy) · PARTIAL · MEDIUM · вес 3 · оценка 0632 · сверка 0632

F `+---` A `+---` I `+---` V `????` P `????`

- **Подтверждено.** Для отдельных путей SP изменены условия запуска донорских служб. Сохранены потребители.
- **Остаётся.** Проверить каждое обращение на всех картах и вывести замещённые реализации.
- **Ограничение.** Отсутствие нужных потребителей не доказано.
- **Зависимости.** [NPC AI · стек состояний и контроллеры](#s-state), [PathNodes · граф, видимость и связи](#s-nodes)
- **Исходники.** [ai_cast.c](../../src/game/ai_cast.c) · [g_main.c](../../src/game/g_main.c) · [sv_bot.c](../../src/server/sv_bot.c) · [be_aas_main.c](../../src/botlib/be_aas_main.c)
- **Материалы.** [legacy](native-game-runtime/LEGACY_STATUS.md) · [aa](OPT_R57A2_AAS_BSP_LOAD.md) · [npc](native-npc-ai/NPC_AI_SYSTEM_INVENTORY.json)

<a id="s-legacy-game"></a>

### RTCW · структуры, игровые скрипты и сущности

[Архитектурная самостоятельность от RTCW](#group-legacy) · RESEARCH · MEDIUM · вес 3 · оценка 0632 · сверка 0632

F `????` A `????` I `????` V `????` P `????`

- **Подтверждено.** Учтены точки вызова прежних обработчиков и поля, связанные с ABI и сохранениями.
- **Остаётся.** Свести обращения, жизненный цикл и миграцию данных каждой категории.
- **Ограничение.** Удаление требует полноценного преемника и регрессионной проверки.
- **Зависимости.** [GAME · сущности и жизненный цикл уровня](#s-game), [GSC VM · задачи и кадры вызова](#s-vm)
- **Исходники.** [g_script.c](../../src/game/g_script.c) · [g_main.c](../../src/game/g_main.c) · [g_save.c](../../src/game/g_save.c)
- **Материалы.** [legacy](native-game-runtime/LEGACY_STATUS.md) · [abi](native-game-runtime/MODULE_ABI_STATUS.md)

<a id="s-legacy-client"></a>

### RTCW · клиент, передача данных и совместимость

[Архитектурная самостоятельность от RTCW](#group-legacy) · RESEARCH · MEDIUM · вес 2 · оценка 0632 · сверка 0632

F `????` A `????` I `????` V `????` P `????`

- **Подтверждено.** Выделены пути обмена и загрузки графических форматов, у которых остаются потребители.
- **Остаётся.** Сверить источники снимков, графические форматы и старые переменные по всей кампании.
- **Ограничение.** Нельзя исключать общий код id Tech 3 только по происхождению.
- **Зависимости.** [Серверные snapshots и передача состояния](#s-snapshot), [Клиент ENGINE · подключение и смена состояния](#s-client), [Рендеринг · сцена и геометрия мира](#s-render)
- **Исходники.** [cl_parse.c](../../src/client/cl_parse.c) · [sv_snapshot.c](../../src/server/sv_snapshot.c) · [tr_main.c](../../src/renderer/tr_main.c)
- **Материалы.** [legacy](native-game-runtime/LEGACY_STATUS.md) · [E0154](native-game-runtime/evidence/iteration-0152/README.md) · [client](native-game-runtime/CLIENT_STATUS.md)

<a id="s-entity-link"></a>

### Связи сущностей · linkto, unlink и обход дочерних объектов

[Игровые механики](#group-gameplay) · CANDIDATE · MEDIUM · вес 2 · оценка 0635 · сверка 0720

F `++--` A `++--` I `+---` V `++--` P `????`

- **Подтверждено.** Есть привязка без имени и по тегу, относительное смещение, обновление двух траекторий и снятие связи. Подтверждены постановка linkto у кисти и снятие именованной связи предмета 547 с 405 на исходном Pathfinder. На стенде проверены связи предмета до и после посещения родителя, в том числе по двум индексам кости.
- **Остаётся.** Сверить последовательность нескольких дочерних объектов, удаления и смены модели, прочие классы, повторы загрузок. Локальные углы игрока и состав модели оцениваются отдельно.
- **Ограничение.** Подтверждена проверка снятой связи при удалении одного предмета. Нужна сопоставимая проверка всего контракта в другом контексте.
- **Зависимости.** [GAME · сущности и жизненный цикл уровня](#s-game), [DObj · скелет, кости и теги](#s-dobj), [GSC · R237, ожидания и продолжение кадра](#s-scheduler), [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](#s-entity-lifetime)
- **Исходники.** [g_cod1_entity_links.inc](../../src/game/gsc_host/g_cod1_entity_links.inc) · [bg_cod1_entity_link_math.h](../../src/game/bg_cod1_entity_link_math.h) · [gsc_vm_entity_links.inc](../../src/game/cod1_gsc/gsc_vm_entity_links.inc) · [g_main.c](../../src/game/g_main.c)
- **Материалы.** [E0435](native-game-runtime/evidence/iteration-0433/README.md) · [E0439](native-game-runtime/evidence/iteration-0437/README.md) · [E0441](native-game-runtime/evidence/iteration-0439/README.md) · [E0581](native-game-runtime/evidence/iteration-0579/README.md) · [E0602](native-game-runtime/evidence/iteration-0600/README.md) · [E0635](native-game-runtime/evidence/iteration-0633/README.md) · [E0636](native-game-runtime/evidence/iteration-0634/README.md) · [E0637](native-game-runtime/evidence/iteration-0635/README.md) · [E0639](native-game-runtime/evidence/iteration-0637/README.md) · [E0640](native-game-runtime/evidence/iteration-0638/README.md) · [E0641](native-game-runtime/evidence/iteration-0639/README.md) · [E0659](native-game-runtime/evidence/iteration-0657/README.md) · [E0664](native-game-runtime/evidence/iteration-0662/README.md) · [DR.E0640](../deferred-research/cases/E0640/HANDOFF.md) · [E0716](native-game-runtime/evidence/iteration-0714/README.md) · [E0722](native-game-runtime/evidence/iteration-0720/README.md)

<a id="s-surface"></a>

### Физические материалы · C1Surface14, surfacetype, groundType и wheelSurface

[Игровые механики](#group-gameplay) · CANDIDATE · MEDIUM · вес 2 · оценка 0637 · сверка 0639

F `++--` A `++--` I `+---` V `+---` P `????`

- **Подтверждено.** C1Surface14 сопоставляет индексы с именами. В кандидате проверены запись при контакте актёра, передача wheelSurface и чтение groundType. У нулевого индекса различаются результаты для колеса и актёра. Действующий bulletTrace выдаёт surfacetype в VM и отличает промах.
- **Остаётся.** Сверить получение индекса на карте для актёров, колёс и попаданий, смену поверхности и выбор звуков и эффектов. Визуальные материалы renderer учтены отдельно.
- **Ограничение.** На клипе 912 у актёра 178 получен ноль. Не доказаны источник слова в геометрии карты, ненулевой случай на карте и какая из резервных ветвей выбрала step_run_dirt.
- **Зависимости.** [CM и SV · формы, маски и трассировка](#s-collision), [GAME · сущности и жизненный цикл уровня](#s-game)
- **Исходники.** [g_cod1_bullet_trace.inc](../../src/game/gsc_host/g_cod1_bullet_trace.inc) · [gsc_vm_bullet_trace.inc](../../src/game/cod1_gsc/gsc_vm_bullet_trace.inc) · [bg_cod1_bullet_trace14.h](../../src/game/bg_cod1_bullet_trace14.h)
- **Материалы.** [E0367](native-game-runtime/evidence/iteration-0365/README.md) · [E0534](native-game-runtime/evidence/iteration-0532/README.md) · [E0637](native-game-runtime/evidence/iteration-0635/README.md) · [E0638](native-game-runtime/evidence/iteration-0636/README.md) · [E0639](native-game-runtime/evidence/iteration-0637/README.md) · [E0641](native-game-runtime/evidence/iteration-0639/README.md)

<a id="s-entity-lifetime"></a>

### Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM

[Игровые механики](#group-gameplay) · CANDIDATE · MEDIUM · вес 3 · оценка 0639 · сверка 0731

F `++--` A `++--` I `+---` V `+++-` P `????`

- **Подтверждено.** R204 проверяет текущее выделение, death, освобождение и повторную выдачу слота. После освобождения снимаются корни полей. Отложенное освобождение дерева script_model и обычный путь Training дополнены двумя случаями в Pathfinder. Для 536 пройдены удаления поколений 1–49 с последующим выделением 50, для предмета 547 подтверждены захват связанного объекта и завершение после unlink.
- **Остаётся.** Проверить несколько зависимых связей, повторное выделение освобождённого предмета, прерывание и смену карты. Уход из состояния AI и освобождение конкретных ресурсов оцениваются отдельно.
- **Ограничение.** На E0640 с наблюдением R204 продолжен за прежнюю точку отказа. Нет подтверждения по всем классам объектов, повторной выдаче предмета и переходу карты.
- **Зависимости.** [GAME · сущности и жизненный цикл уровня](#s-game), [GSC · notify, waittill, endon и полезная нагрузка](#s-events), [GSC · значения, ссылки и массивы](#s-values)
- **Исходники.** [g_cod1_entity_delete.inc](../../src/game/gsc_host/g_cod1_entity_delete.inc) · [g_cod1_entity_delete_transaction.inc](../../src/game/gsc_host/g_cod1_entity_delete_transaction.inc) · [gsc_vm_delete_transactions.inc](../../src/game/cod1_gsc/gsc_vm_delete_transactions.inc) · [gsc_session_delete_transactions.inc](../../src/game/cod1_gsc/gsc_session_delete_transactions.inc) · [g_utils.c](../../src/game/g_utils.c)
- **Материалы.** [E0257](native-game-runtime/evidence/iteration-0255/README.md) · [E0336](native-game-runtime/evidence/iteration-0334/README.md) · [E0413](native-game-runtime/evidence/iteration-0411/README.md) · [E0639](native-game-runtime/evidence/iteration-0637/README.md) · [E0640](native-game-runtime/evidence/iteration-0638/README.md) · [E0641](native-game-runtime/evidence/iteration-0639/README.md) · [E0655](native-game-runtime/evidence/iteration-0653/README.md) · [E0656](native-game-runtime/evidence/iteration-0654/README.md) · [E0663](native-game-runtime/evidence/iteration-0661/README.md) · [E0666](native-game-runtime/evidence/iteration-0664/README.md) · [DR.M69](../deferred-research/cases/M69/HANDOFF.md) · [DR.E0640](../deferred-research/cases/E0640/HANDOFF.md) · [E0671](native-game-runtime/evidence/iteration-0669/README.md) · [E0672](native-game-runtime/evidence/iteration-0670/README.md) · [E0712](native-game-runtime/evidence/iteration-0710/README.md) · [E0713](native-game-runtime/evidence/iteration-0711/README.md) · [E0714](native-game-runtime/evidence/iteration-0712/README.md) · [E0715](native-game-runtime/evidence/iteration-0713/README.md) · [E0716](native-game-runtime/evidence/iteration-0714/README.md) · [E0717](native-game-runtime/evidence/iteration-0715/README.md) · [E0718](native-game-runtime/evidence/iteration-0716/README.md) · [E0719](native-game-runtime/evidence/iteration-0717/README.md) · [E0720](native-game-runtime/evidence/iteration-0718/README.md) · [E0723](native-game-runtime/evidence/iteration-0721/README.md) · [E0724](native-game-runtime/evidence/iteration-0722/README.md) · [E0725](native-game-runtime/evidence/iteration-0723/README.md) · [E0726](native-game-runtime/evidence/iteration-0724/README.md) · [E0727](native-game-runtime/evidence/iteration-0725/README.md) · [E0728](native-game-runtime/evidence/iteration-0726/README.md) · [E0729](native-game-runtime/evidence/iteration-0727/README.md) · [E0730](native-game-runtime/evidence/iteration-0728/README.md) · [E0731](native-game-runtime/evidence/iteration-0729/README.md) · [E0732](native-game-runtime/evidence/iteration-0730/README.md) · [E0733](native-game-runtime/evidence/iteration-0731/README.md)

## Порядок обновления

Включать три файла в основной технический коммит. Для затронутых систем сверять механизмы, критерии, связи и материалы. Сохранять прежние баллы при неизменных критериях. Снижение и новую область объяснять в истории. Отдельная итерация для пересчёта не нужна.

Последняя сверка зависимостей 0730. Следующая 0740, далее каждые десять технических итераций.

Из корня репозитория запустить `python -B docs/optimization/../deferred-research/readiness.py --check`. После правки исходных данных в JSON применить `--write`, затем повторить проверку.
