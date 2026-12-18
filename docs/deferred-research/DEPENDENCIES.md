# Зависимости и готовность

Связи по [карте движка](../optimization/ENGINE_SYSTEMS_READINESS.md) и [исходным данным](../optimization/ENGINE_SYSTEMS_READINESS.json) учитывают все незакрытые случаи. Передача на проверку не закрывает критерий. Итоговый статус COMPLETE для затронутой системы требует разрешения открытых связей.

[Блокеры](../coordination/BLOCKERS.md) · [Задачи](../coordination/TASK_QUEUE.md) · [Координация](../coordination/DEPENDENCIES.md) · [Возврат](../coordination/INTEGRATION_QUEUE.md)

## По подсистемам

- [CM и SV · формы, маски и трассировка](../optimization/ENGINE_SYSTEMS_READINESS.md#s-collision) — [E0630](cases/E0630/HANDOFF.md)
- [Реестры ресурсов, precache и configstrings](../optimization/ENGINE_SYSTEMS_READINESS.md#s-resources) — [E0515](cases/E0515/HANDOFF.md)
- [Actor · создание, привязка и INIT](../optimization/ENGINE_SYSTEMS_READINESS.md#s-actor) — [M50](cases/M50/HANDOFF.md) · [E0570](cases/E0570/HANDOFF.md) · [E0630](cases/E0630/HANDOFF.md)
- [NPC AI · Think и порядок обработки](../optimization/ENGINE_SYSTEMS_READINESS.md#s-think) — [X59](cases/X59/HANDOFF.md) · [M69](cases/M69/HANDOFF.md) · [X40](cases/X40/HANDOFF.md)
- [NPC AI · стек состояний и контроллеры](../optimization/ENGINE_SYSTEMS_READINESS.md#s-state) — [E0579](cases/E0579/HANDOFF.md) · [E0630](cases/E0630/HANDOFF.md)
- [Восприятие · глаза, сектор и видимость](../optimization/ENGINE_SYSTEMS_READINESS.md#s-vision) — [M50](cases/M50/HANDOFF.md)
- [Смерть, удаление и повторная выдача Actor](../optimization/ENGINE_SYSTEMS_READINESS.md#s-retire) — [M69](cases/M69/HANDOFF.md)
- [GSC · разбор, компиляция и связывание](../optimization/ENGINE_SYSTEMS_READINESS.md#s-compiler) — [E0515](cases/E0515/HANDOFF.md)
- [GSC VM · задачи и кадры вызова](../optimization/ENGINE_SYSTEMS_READINESS.md#s-vm) — [X59](cases/X59/HANDOFF.md)
- [GSC · R237, ожидания и продолжение кадра](../optimization/ENGINE_SYSTEMS_READINESS.md#s-scheduler) — [X59](cases/X59/HANDOFF.md) · [M69](cases/M69/HANDOFF.md) · [X38](cases/X38/HANDOFF.md) · [X40](cases/X40/HANDOFF.md)
- [GSC · notify, waittill, endon и полезная нагрузка](../optimization/ENGINE_SYSTEMS_READINESS.md#s-events) — [E0579](cases/E0579/HANDOFF.md) · [X38](cases/X38/HANDOFF.md) · [X40](cases/X40/HANDOFF.md)
- [Владелец программы карты, session и INIT](../optimization/ENGINE_SYSTEMS_READINESS.md#s-bootstrap) — [E0515](cases/E0515/HANDOFF.md)
- [XAnim · банк, дерево и часы](../optimization/ENGINE_SYSTEMS_READINESS.md#s-xanim) — [E0515](cases/E0515/HANDOFF.md) · [E0570](cases/E0570/HANDOFF.md) · [E0579](cases/E0579/HANDOFF.md) · [X38](cases/X38/HANDOFF.md)
- [DObj · скелет, кости и теги](../optimization/ENGINE_SYSTEMS_READINESS.md#s-dobj) — [M50](cases/M50/HANDOFF.md) · [E0570](cases/E0570/HANDOFF.md)
- [Сценарная анимация · animscripted и MAIN](../optimization/ENGINE_SYSTEMS_READINESS.md#s-scripted) — [X59](cases/X59/HANDOFF.md) · [E0579](cases/E0579/HANDOFF.md)
- [Notetrack · регистрация, доставка и продолжение](../optimization/ENGINE_SYSTEMS_READINESS.md#s-notes) — [X38](cases/X38/HANDOFF.md) · [X40](cases/X40/HANDOFF.md)
- [Клиентская поза и синхронизация анимации](../optimization/ENGINE_SYSTEMS_READINESS.md#s-pose-client) — [M50](cases/M50/HANDOFF.md)
- [Взгляд, поворот корпуса и ориентация](../optimization/ENGINE_SYSTEMS_READINESS.md#s-look) — [E0570](cases/E0570/HANDOFF.md)
- [Инвентарь, боезапас и предметы](../optimization/ENGINE_SYSTEMS_READINESS.md#s-inventory) — [E0640](cases/E0640/HANDOFF.md)
- [Триггеры, области и активация](../optimization/ENGINE_SYSTEMS_READINESS.md#s-trigger) — [E0630](cases/E0630/HANDOFF.md)
- [Переходы между миссиями и старт карты](../optimization/ENGINE_SYSTEMS_READINESS.md#s-transition) — [E0640](cases/E0640/HANDOFF.md)
- [Связи сущностей · linkto, unlink и обход дочерних объектов](../optimization/ENGINE_SYSTEMS_READINESS.md#s-entity-link) — [E0640](cases/E0640/HANDOFF.md)
- [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](../optimization/ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime) — [M69](cases/M69/HANDOFF.md) · [E0640](cases/E0640/HANDOFF.md)

## По исследованиям

### [X59](cases/X59/HANDOFF.md)

Без подтверждённой передачи нельзя считать принятым первое самостоятельное решение Actor на Pathfinder.

- Владение контроллером MAP и срок его жизни
- Номер поколения Session и время VM
- Очередь событий и переход между сценарным действием и обычным Think

[GSC VM · задачи и кадры вызова](../optimization/ENGINE_SYSTEMS_READINESS.md#s-vm) · [GSC · R237, ожидания и продолжение кадра](../optimization/ENGINE_SYSTEMS_READINESS.md#s-scheduler) · [Сценарная анимация · animscripted и MAIN](../optimization/ENGINE_SYSTEMS_READINESS.md#s-scripted) · [NPC AI · Think и порядок обработки](../optimization/ENGINE_SYSTEMS_READINESS.md#s-think)

### [M69](cases/M69/HANDOFF.md)

Касается завершения этапов Training и корректности последующего обхода персонажей. Прохождение одной сборки не подтверждает поздний путь.

- Поколение сущности и право владения Actor
- Курсор кадрового обхода и специализированные часы инструктора
- Регистрация задач и повторная выдача слота

[Смерть, удаление и повторная выдача Actor](../optimization/ENGINE_SYSTEMS_READINESS.md#s-retire) · [GSC · R237, ожидания и продолжение кадра](../optimization/ENGINE_SYSTEMS_READINESS.md#s-scheduler) · [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](../optimization/ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime) · [NPC AI · Think и порядок обработки](../optimization/ENGINE_SYSTEMS_READINESS.md#s-think)

### [M50](cases/M50/HANDOFF.md)

От этого вывода зависит достоверность раннего восприятия при старте Pathfinder. Причинная связь с конкретной остановкой кампании не доказана.

- Первое посещение Actor и идентичность кадра
- Актуальная модель, DObj и происхождение позы
- Граница серверного наблюдения и клиентского представления

[Восприятие · глаза, сектор и видимость](../optimization/ENGINE_SYSTEMS_READINESS.md#s-vision) · [Actor · создание, привязка и INIT](../optimization/ENGINE_SYSTEMS_READINESS.md#s-actor) · [Клиентская поза и синхронизация анимации](../optimization/ENGINE_SYSTEMS_READINESS.md#s-pose-client) · [DObj · скелет, кости и теги](../optimization/ENGINE_SYSTEMS_READINESS.md#s-dobj)

### [E0515](cases/E0515/HANDOFF.md)

Зависит доступность исходных клипов при запуске сценария карты.

- Определение дерева в программе
- Банк клипов карты
- Время жизни VM

[XAnim · банк, дерево и часы](../optimization/ENGINE_SYSTEMS_READINESS.md#s-xanim) · [Реестры ресурсов, precache и configstrings](../optimization/ENGINE_SYSTEMS_READINESS.md#s-resources) · [GSC · разбор, компиляция и связывание](../optimization/ENGINE_SYSTEMS_READINESS.md#s-compiler) · [Владелец программы карты, session и INIT](../optimization/ENGINE_SYSTEMS_READINESS.md#s-bootstrap)

### [E0570](cases/E0570/HANDOFF.md)

От корректности регистрации зависит прохождение ранних обращений сценария Pathfinder.

- Регистрация узлов
- Модель и поза
- Момент обращения VM

[Взгляд, поворот корпуса и ориентация](../optimization/ENGINE_SYSTEMS_READINESS.md#s-look) · [XAnim · банк, дерево и часы](../optimization/ENGINE_SYSTEMS_READINESS.md#s-xanim) · [DObj · скелет, кости и теги](../optimization/ENGINE_SYSTEMS_READINESS.md#s-dobj) · [Actor · создание, привязка и INIT](../optimization/ENGINE_SYSTEMS_READINESS.md#s-actor)

### [E0579](cases/E0579/HANDOFF.md)

От этого контракта зависит переход от сценарного действия к следующему решению NPC.

- Идентичность Actor
- Очередь VM
- Дерево и события XAnim

[Сценарная анимация · animscripted и MAIN](../optimization/ENGINE_SYSTEMS_READINESS.md#s-scripted) · [NPC AI · стек состояний и контроллеры](../optimization/ENGINE_SYSTEMS_READINESS.md#s-state) · [GSC · notify, waittill, endon и полезная нагрузка](../optimization/ENGINE_SYSTEMS_READINESS.md#s-events) · [XAnim · банк, дерево и часы](../optimization/ENGINE_SYSTEMS_READINESS.md#s-xanim)

### [E0630](cases/E0630/HANDOFF.md)

Полнота контактов влияет на выполнение сценарных условий при движении персонажей.

- Пространственная связь
- Физическая и командная маски
- Поколение задачи и сущности

[Триггеры, области и активация](../optimization/ENGINE_SYSTEMS_READINESS.md#s-trigger) · [CM и SV · формы, маски и трассировка](../optimization/ENGINE_SYSTEMS_READINESS.md#s-collision) · [Actor · создание, привязка и INIT](../optimization/ENGINE_SYSTEMS_READINESS.md#s-actor) · [NPC AI · стек состояний и контроллеры](../optimization/ENGINE_SYSTEMS_READINESS.md#s-state)

### [E0640](cases/E0640/HANDOFF.md)

Связано с продолжением Pathfinder после приземления и обработкой предметов.

- Ссылка VM на предмет
- Связь с миром
- Поколение при повторном использовании

[Инвентарь, боезапас и предметы](../optimization/ENGINE_SYSTEMS_READINESS.md#s-inventory) · [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](../optimization/ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime) · [Связи сущностей · linkto, unlink и обход дочерних объектов](../optimization/ENGINE_SYSTEMS_READINESS.md#s-entity-link) · [Переходы между миссиями и старт карты](../optimization/ENGINE_SYSTEMS_READINESS.md#s-transition)

### [X38](cases/X38/HANDOFF.md)

Порядок доставки влияет на повторное исполнение задач. Отдельное препятствие прохождению кампании этой записью не установлено.

- Поколение регистрации и подписка задачи
- Срок VM и порядок доставки уведомлений
- Срок жизни сохранённой задачи

[GSC · notify, waittill, endon и полезная нагрузка](../optimization/ENGINE_SYSTEMS_READINESS.md#s-events) · [Notetrack · регистрация, доставка и продолжение](../optimization/ENGINE_SYSTEMS_READINESS.md#s-notes) · [XAnim · банк, дерево и часы](../optimization/ENGINE_SYSTEMS_READINESS.md#s-xanim) · [GSC · R237, ожидания и продолжение кадра](../optimization/ENGINE_SYSTEMS_READINESS.md#s-scheduler)

### [X40](cases/X40/HANDOFF.md)

Влияет на сопоставление команд анимации с реальными ожиданиями NPC. Исход общей игровой приёмки открыт.

- Соответствие подписки и имени события
- Первый и повторный визиты в одном логическом кадре
- Архив и обычный стек задач

[GSC · notify, waittill, endon и полезная нагрузка](../optimization/ENGINE_SYSTEMS_READINESS.md#s-events) · [GSC · R237, ожидания и продолжение кадра](../optimization/ENGINE_SYSTEMS_READINESS.md#s-scheduler) · [Notetrack · регистрация, доставка и продолжение](../optimization/ENGINE_SYSTEMS_READINESS.md#s-notes) · [NPC AI · Think и порядок обработки](../optimization/ENGINE_SYSTEMS_READINESS.md#s-think)
