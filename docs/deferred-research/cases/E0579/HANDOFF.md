# E0579 · Первый запрос animscripted в очереди карты

**PARTIAL**. Есть отдельный проверяемый результат. Область вывода ограничена.

Очередь сценарных действий Actor · E0579 /0577 · `lead`

## Цель и технический вопрос

Проверить приём первого сценарного запроса и его связь с инициализацией Actor.

Положительный ответ очереди не устанавливает начало клипа, физическое представление и событие триггера.

## Что прервано

Автоматическая проверка среды остановила сессию из-за возможного киберриска. Конкретный вызвавший её материал и фактическая опасность не установлены.

Задание начато 2026-12-16 03:37:49 UTC. Запись о завершении сессии — 2026-12-16 06:39:56 UTC. Более поздний результат зарегистрирован 2026-12-16 08:21:00 UTC. Состояние задания Codex — `failed`. Это не код завершения компилятора, игры или теста.

Сопоставление по времени артефакта, предыдущей и следующей публикациям. Уведомление относится к сессии. Отнесение его к конкретной операции не доказано.

|Момент UTC|Операция или артефакт|Состояние|Код|
|---|---|---|---|
|2026-12-16 06:38:36|Артефакт map.c|OBSERVED|UNKNOWN|

## Граница подтверждённого

На момент прерывания сохранены подготовленные тексты компонента. Контрольные журналы и публикация E0579 относятся к последующему периоду.

Последний проверенный коммит — [`29e5095ba8721e00f2e0a5600b835db1dddfe5ea`](https://github.com/QuistBit/CODPORT-SP/commit/29e5095ba8721e00f2e0a5600b835db1dddfe5ea).

База на момент прерывания — `39af3ce34fab210072d587bbb8a519d15f509090`. Снимка статуса Git на момент уведомления нет. Привязка опирается на локальную отметку и соседние коммиты.

**Подтверждено.** Для двух актёров позже зафиксированы выбор листьев 927 и 918 и положительный ответ очереди. Наличие проверки потока триггера не доказывает его срабатывание.

**Остаётся открытым.** Полная последовательность от принятия запроса до наблюдаемого движения и уведомления на той же карте.

## Полученные заключения

### 2026-12-18 · [Независимая сверка](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L272)

Принятие очередью, отказ и возврат init различимы. Первый запрос, фактическое воспроизведение и завершение на той же регистрации пока не связаны. Результат отдельного испытания жестов к этому случаю напрямую не переносится.

Сверенные участки порта

- [`src/game/gsc_host/g_cod1_actor_scripted_prefix.inc`](https://github.com/QuistBit/CODPORT-SP/blob/9ac023f63f760d4de3f3733bccf8baa3caafea53/src/game/gsc_host/g_cod1_actor_scripted_prefix.inc#L218) · строки 218–234
- [`docs/optimization/native-game-runtime/evidence/iteration-0577/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/9ac023f63f760d4de3f3733bccf8baa3caafea53/docs/optimization/native-game-runtime/evidence/iteration-0577/README.md#L33) · строки 33–35

**Критерий из заключения.** Одна непрерывная цепочка от команды до результата и уведомления с проверкой замены.

Сверка относится к исходникам и сохранённым данным. Нового игрового испытания по этой карточке не проводилось. Решение о статусе принимается отдельно. [Свидетельства](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Evidence_9ac023f6.json) · [Проверка ведущего](../../../optimization/native-game-runtime/evidence/iteration-0667/REPORT_CHECK.json)

## Архитектурные зависимости

- Идентичность Actor
- Очередь VM
- Дерево и события XAnim

От этого контракта зависит переход от сценарного действия к следующему решению NPC.

[Сценарная анимация · animscripted и MAIN](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-scripted) · [NPC AI · стек состояний и контроллеры](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-state) · [GSC · notify, waittill, endon и полезная нагрузка](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-events) · [XAnim · банк, дерево и часы](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-xanim)

## Исходники и сохранённые результаты

- [`docs/optimization/native-game-runtime/evidence/iteration-0577/prefix.inc`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0577/prefix.inc#L64) · `ActorMapPrefixCheck`, строка 64
- [`docs/optimization/native-game-runtime/evidence/iteration-0577/prepare.py`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0577/prepare.py#L57) · `session_map_prefix_invoke`, строка 57

- [`docs/optimization/native-game-runtime/evidence/iteration-0577/QUESTION.txt`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0577/QUESTION.txt) — Исходная формулировка вопроса до получения результата.
- [`docs/optimization/native-game-runtime/evidence/iteration-0577/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/29e5095ba8721e00f2e0a5600b835db1dddfe5ea/docs/optimization/native-game-runtime/evidence/iteration-0577/README.md) — Публикация после остановки. Само продолжение не является приёмкой в составе движка.
- [`docs/optimization/native-game-runtime/evidence/iteration-0576/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0576/README.md) — Материал E0578. Контекст исследования, сам по себе не подтверждает техническую приёмку.
- [`docs/optimization/native-game-runtime/evidence/iteration-0659/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0659/README.md) — Материал E0661. Контекст исследования, сам по себе не подтверждает техническую приёмку.

Связанные работы — `E0578` · `E0661`.

[Все материалы, их доступность и хеши](REFERENCES.md) · [Структурированные результаты](evidence/FINDINGS.json) · [Снимок состояния](CHECKPOINT.json)

## Вопросы независимой оценки

- Подтверждён ли на одном владельце путь от приёма до завершения без повторного старта?

## Условия принятия

- Разделены постановка, замена, реальное исполнение и уведомление.
- Проверена связь с состоянием Actor и отказ при смене владельца.

## Пределы и возврат результата

Только оценка сохранённых свидетельств под контролем пользователя. Передача не разрешает возобновление остановленного действия, обход ограничений, публикацию приватных материалов или автоматическое включение изменений.

Провести документальную сверку границ доказательства под контролем пользователя. Подтверждён ли на одном владельце путь от приёма до завершения без повторного старта?

Заключение по [шаблону](../../HANDOFF_TEMPLATE.md) поступает в [очередь интеграции](../../../coordination/INTEGRATION_QUEUE.md). Ведущий отдельно проверяет совместимость, зависимости и регрессии. Сам факт передачи не меняет готовность.

[К реестру](../../README.md)
