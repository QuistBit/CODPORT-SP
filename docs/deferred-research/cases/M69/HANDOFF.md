# M69 · Позднее удаление инструктора в Training

**INTERRUPTED**. Работа прервана, техническое завершение не подтверждено.

Жизненный цикл Actor и часы курса · M69 · E0661 /0659 · `motion`

## Цель и технический вопрос

Выяснить, можно ли завершать обслуживание инструктора, когда удаление приходится на более позднюю часть того же логического шага.

Принятый ранний случай и предполагаемое позднее удаление различаются положением относительно обхода актёров. Завершение сценарной анимации само по себе не подтверждает освобождение владельца.

## Что прервано

Автоматическая проверка среды остановила сессию из-за возможного киберриска. Конкретный вызвавший её материал и фактическая опасность не установлены.

Задание начато 2026-12-18 01:44:51 UTC. Запись о завершении сессии — 2026-12-18 01:45:45 UTC. Состояние задания Codex — `failed`. Это не код завершения компилятора, игры или теста.

Время задания сопоставлено с контрольной точкой исполнителя.

|Момент UTC|Операция или артефакт|Состояние|Код|
|---|---|---|---|
|2026-12-18 01:45:27|recover|completed|0|

## Граница подтверждённого

M68 фиксирует различие двух случаев. В M69 завершено восстановление состояния, техническая проверка прервана.

Последний проверенный коммит — `54f06f3c5bbc24a79b29b11d5e73158fcf6345b5` в локальной ветке `optimization/sp-actor-goals`.

База на момент прерывания — `54f06f3c5bbc24a79b29b11d5e73158fcf6345b5`. Уже существовал незарегистрированный каталог M50. Изменений по M69 не зафиксировано.

**Подтверждено.** Код 0 относится к восстановлению. Ведущий зафиксировал отсутствие нового доказательства. Более поздние материалы обычной GAME о раннем удалении не устанавливают исход позднего случая.

**Остаётся открытым.** Не подтверждены момент окончательного удаления после ранней проверки, допустимость завершения часов и судьба уже назначенного обслуживания прежнего поколения.

## Полученные заключения

### 2026-12-18 · [Независимая сверка](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L268)

Подтверждена ранняя транзакция снятия инструктора 199/228. Для продолжения после снятия важны точка проверки и наличие самой ссылки. Условие стадии 4 при несовпадении личности переданного инструктора не распространяется на случай, где раннее снятие уже подтверждено и ссылки нет. Поздний уход остаётся без доказательства.

Сверенные участки порта

- [`src/game/gsc_host/g_cod1_turret_host.inc`](https://github.com/QuistBit/CODPORT-SP/blob/9ac023f63f760d4de3f3733bccf8baa3caafea53/src/game/gsc_host/g_cod1_turret_host.inc#L795) · строки 795–806
- [`docs/optimization/native-game-runtime/evidence/iteration-0665/candidate/ENTRY.json`](https://github.com/QuistBit/CODPORT-SP/blob/9ac023f63f760d4de3f3733bccf8baa3caafea53/docs/optimization/native-game-runtime/evidence/iteration-0665/candidate/ENTRY.json#L435) · строки 435–452

**Критерий из заключения.** Удаление после ранней проверки, точная стадия курсора, отсутствие повторного обслуживания прежнего владельца и судьба оставшихся.

Сверка относится к исходникам и сохранённым данным. Нового игрового испытания по этой карточке не проводилось. Решение о статусе принимается отдельно. [Свидетельства](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Evidence_9ac023f6.json) · [Проверка ведущего](../../../optimization/native-game-runtime/evidence/iteration-0667/REPORT_CHECK.json)

## Архитектурные зависимости

- Поколение сущности и право владения Actor
- Курсор кадрового обхода и специализированные часы инструктора
- Регистрация задач и повторная выдача слота

Касается завершения этапов Training и корректности последующего обхода персонажей. Прохождение одной сборки не подтверждает поздний путь.

[Смерть, удаление и повторная выдача Actor](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-retire) · [GSC · R237, ожидания и продолжение кадра](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-scheduler) · [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime) · [NPC AI · Think и порядок обработки](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-think)

## Исходники и сохранённые результаты

- [`src/game/gsc_host/g_cod1_actor_scripted_lifecycle.inc`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/src/game/gsc_host/g_cod1_actor_scripted_lifecycle.inc#L7) · `ActorNormalRetire`, строка 7
- [`src/game/gsc_host/g_cod1_native_thread_frame.inc`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/src/game/gsc_host/g_cod1_native_thread_frame.inc#L113) · `GscTestNativeFrameAdvance`, строка 113

- [`docs/coordination/BLOCKERS.md`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/coordination/BLOCKERS.md) — Ограничение зафиксировано ведущим. Остановка сохраняется.
- [`docs/optimization/native-game-runtime/evidence/iteration-0334/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0334/README.md) — Материал E0336. Контекст исследования, сам по себе не подтверждает техническую приёмку.
- [`docs/optimization/native-game-runtime/evidence/iteration-0659/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0659/README.md) — Материал E0661. Контекст исследования, сам по себе не подтверждает техническую приёмку.
- [`docs/optimization/native-game-runtime/evidence/iteration-0661/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0661/README.md) — Материал E0663. Контекст исследования, сам по себе не подтверждает техническую приёмку.
- [`docs/optimization/native-game-runtime/evidence/iteration-0665/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0665/README.md) — Материал E0667. Контекст исследования, сам по себе не подтверждает техническую приёмку.

Связанные работы — `M68` · `M74` · `M75` · `M79` · `M80` · `E0336` · `E0661` · `E0663`.

[Все материалы, их доступность и хеши](REFERENCES.md) · [Структурированные результаты](evidence/FINDINGS.json) · [Снимок состояния](CHECKPOINT.json)

## Вопросы независимой оценки

- К какой фазе относится каждое из имеющихся свидетельств об удалении?
- Исключено ли ошибочное отождествление законченного состояния анимации и окончательного ухода Actor?

## Условия принятия

- В заключении отдельно учтены ранний и поздний случаи, повторное назначение номера и граница достоверных выводов.
- Техническое принятие требует допустимого свидетельства о единственной обработке соответствующего владельца без пропусков остальных актёров и без влияния на нового владельца.

## Пределы и возврат результата

Только оценка сохранённых свидетельств под контролем пользователя. Передача не разрешает возобновление остановленного действия, обход ограничений, публикацию приватных материалов или автоматическое включение изменений.

Провести документальную сверку границ доказательства под контролем пользователя. К какой фазе относится каждое из имеющихся свидетельств об удалении?

Заключение по [шаблону](../../HANDOFF_TEMPLATE.md) поступает в [очередь интеграции](../../../coordination/INTEGRATION_QUEUE.md). Ведущий отдельно проверяет совместимость, зависимости и регрессии. Сам факт передачи не меняет готовность.

[К реестру](../../README.md)
