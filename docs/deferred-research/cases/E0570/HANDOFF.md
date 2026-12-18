# E0570 · Регистрация трёх узлов взгляда на дереве карты

**PARTIAL**. Есть отдельный проверяемый результат. Область вывода ограничена.

Управление взглядом Actor · E0570 /0568 · `lead`

## Цель и технический вопрос

Установить применимость регистрации взгляда к действующему дереву персонажа.

Ранняя регистрация и наблюдаемый поворот относятся к разным этапам. Завершение управляющей сессии приходится на этот опыт.

## Что прервано

Автоматическая проверка среды остановила сессию из-за возможного киберриска. Конкретный вызвавший её материал и фактическая опасность не установлены.

Задание начато 2026-12-15 13:13:16 UTC. Запись о завершении сессии — 2026-12-15 19:15:22 UTC. Более поздний результат зарегистрирован 2026-12-16 03:43:43 UTC. Состояние задания Codex — `failed`. Это не код завершения компилятора, игры или теста.

Сопоставление по времени артефакта, предыдущей и следующей публикациям. Уведомление относится к сессии. Отнесение его к конкретной операции не доказано.

|Момент UTC|Операция или артефакт|Состояние|Код|
|---|---|---|---|
|2026-12-15 19:14:31|Артефакт LIVE_QUESTION.txt|OBSERVED|UNKNOWN|

## Граница подтверждённого

Перед остановкой зафиксирован вопрос игрового опыта. В позднем отчёте E0570 есть отдельное завершение контроллера по его пределу 900 секунд.

Последний проверенный коммит — [`4e9fc11974c542295f554c4253636f39562c0def`](https://github.com/QuistBit/CODPORT-SP/commit/4e9fc11974c542295f554c4253636f39562c0def).

База на момент прерывания — `ab618f0222812530676db7474105c9f651ee2e78`. Снимка статуса Git на момент уведомления нет. Привязка опирается на локальную отметку и соседние коммиты.

**Подтверждено.** По опубликованной проверке принят 99-й вызов и пройдена прежняя граница строки 18. Затем чтение поля модели 536 завершилось отказом. Предел времени контроллера отделён от остановки чата.

**Остаётся открытым.** Видимый результат и полная приёмка управления взглядом на всех деревьях. Поздние продвижения не доказывают, что именно делала проверка среды.

## Полученные заключения

### 2026-12-18 · [Независимая сверка](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L271)

В E0569 контролируемая постановка показала порядок назначения, а Pathfinder остановился на регистрации. В E0570 в отдельном составе пройдена прежняя граница. Настройка узлов не доказывает фактического поворота головы и не определяет итоговую матрицу.

Сверенные участки порта

- [`docs/optimization/native-game-runtime/evidence/iteration-0567/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/9ac023f63f760d4de3f3733bccf8baa3caafea53/docs/optimization/native-game-runtime/evidence/iteration-0567/README.md#L13) · строки 13–17
- [`docs/optimization/native-game-runtime/evidence/iteration-0568/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/9ac023f63f760d4de3f3733bccf8baa3caafea53/docs/optimization/native-game-runtime/evidence/iteration-0568/README.md#L27) · строки 27–29

**Критерий из заключения.** Получить итоговый угол и матрицу после шага, включая повторное назначение на другом дереве.

Сверка относится к исходникам и сохранённым данным. Нового игрового испытания по этой карточке не проводилось. Решение о статусе принимается отдельно. [Свидетельства](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Evidence_9ac023f6.json) · [Проверка ведущего](../../../optimization/native-game-runtime/evidence/iteration-0667/REPORT_CHECK.json)

## Архитектурные зависимости

- Регистрация узлов
- Модель и поза
- Момент обращения VM

От корректности регистрации зависит прохождение ранних обращений сценария Pathfinder.

[Взгляд, поворот корпуса и ориентация](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-look) · [XAnim · банк, дерево и часы](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-xanim) · [DObj · скелет, кости и теги](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-dobj) · [Actor · создание, привязка и INIT](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-actor)

## Исходники и сохранённые результаты

- [`docs/optimization/native-game-runtime/evidence/iteration-0568/prepare.py`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0568/prepare.py#L61) · `map_look_nodes_current`, строка 61
- [`docs/optimization/native-game-runtime/evidence/iteration-0568/prepare.py`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0568/prepare.py#L61) · `R232MapLookCaller`, строка 61

- [`docs/optimization/native-game-runtime/evidence/iteration-0568/QUESTION.txt`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0568/QUESTION.txt) — Исходная формулировка вопроса до получения результата.
- [`docs/optimization/native-game-runtime/evidence/iteration-0568/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/4e9fc11974c542295f554c4253636f39562c0def/docs/optimization/native-game-runtime/evidence/iteration-0568/README.md) — Публикация после остановки. Само продолжение не является приёмкой в составе движка.
- [`docs/optimization/native-game-runtime/evidence/iteration-0567/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0567/README.md) — Материал E0569. Контекст исследования, сам по себе не подтверждает техническую приёмку.
- [`docs/optimization/native-game-runtime/evidence/iteration-0576/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0576/README.md) — Материал E0578. Контекст исследования, сам по себе не подтверждает техническую приёмку.

Связанные работы — `E0569` · `E0578`.

[Все материалы, их доступность и хеши](REFERENCES.md) · [Структурированные результаты](evidence/FINDINGS.json) · [Снимок состояния](CHECKPOINT.json)

## Вопросы независимой оценки

- Где результаты регистрации заканчиваются и начинается оценка фактического поворота?

## Условия принятия

- Согласованы владельцы дерева и модели при каждой регистрации.
- Есть отдельное подтверждение движения головы, корректного срока и отсутствия регрессий при замене модели.

## Пределы и возврат результата

Только оценка сохранённых свидетельств под контролем пользователя. Передача не разрешает возобновление остановленного действия, обход ограничений, публикацию приватных материалов или автоматическое включение изменений.

Провести документальную сверку границ доказательства под контролем пользователя. Где результаты регистрации заканчиваются и начинается оценка фактического поворота?

Заключение по [шаблону](../../HANDOFF_TEMPLATE.md) поступает в [очередь интеграции](../../../coordination/INTEGRATION_QUEUE.md). Ведущий отдельно проверяет совместимость, зависимости и регрессии. Сам факт передачи не меняет готовность.

[К реестру](../../README.md)
