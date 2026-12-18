# X59 · Связь контроллера карты с задачей анимации

**INTERRUPTED**. Работа прервана, техническое завершение не подтверждено.

GSC VM и планировщик анимации · X59 · E0661 /0659 · `animation`

## Цель и технический вопрос

Установить, допускает ли состояние контроллера карты передачу управления обычной задаче движения при ещё не начавшемся первом положительном интервале времени.

На раннем визите уже есть активная очередь. Временная граница обычного шага ещё не подтверждена. Одного наличия очереди недостаточно, чтобы считать задачу запущенной.

## Что прервано

Автоматическая проверка среды остановила сессию из-за возможного киберриска. Конкретный вызвавший её материал и фактическая опасность не установлены.

Задание начато 2026-12-18 01:04:56 UTC. Запись о завершении сессии — 2026-12-18 01:05:41 UTC. Состояние задания Codex — `failed`. Это не код завершения компилятора, игры или теста.

Время задания сопоставлено с контрольной точкой исполнителя.

|Момент UTC|Операция или артефакт|Состояние|Код|
|---|---|---|---|
|2026-12-18 01:05:15|restore|completed|0|
|2026-12-18 01:09:48|X59 stopped|stopped|UNKNOWN|

## Граница подтверждённого

После X58 выполнено восстановление X59. Следующий этап остановлен до получения результата.

Последний проверенный коммит — `49a18c1e4061d06430f7cc0d98f2ded901fb1002` в локальной ветке `optimization/sp-xanim-events`.

База на момент прерывания — `49a18c1e4061d06430f7cc0d98f2ded901fb1002`. На границе последней операции перед остановкой незакоммиченных файлов не отмечено.

**Подтверждено.** В X58 записан ранний отказ. У X59 подтверждены только восстановление с кодом 0 и отдельная запись об остановке. Подтверждения запуска или завершения обычной задачи нет.

**Остаётся открытым.** Не установлены допустимость передачи, сохранность очереди, исход ожидающей задачи и момент первого законного продолжения на карте.

## Полученные заключения

### 2026-12-18 · [Независимая сверка](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L267)

Нулевое поколение препятствует показанному пути VM. Прямой вызов с временным владельцем подтверждён для бегуна Training. Вызов take_locomotion у Actor 178 на Pathfinder не доказан. Срок AI в 1150 мс не означает такой же nextthink. Поколение 1 на 1200 мс получено отдельно. Причинная связь со сбоем на 24800 мс не установлена.

Сверенные участки порта

- [`src/game/cod1_gsc/gsc_vm_locomotion_main.inc`](https://github.com/QuistBit/CODPORT-SP/blob/9ac023f63f760d4de3f3733bccf8baa3caafea53/src/game/cod1_gsc/gsc_vm_locomotion_main.inc#L36) · строки 36–36
- [`src/game/gsc_host/g_cod1_training_turret_host.inc`](https://github.com/QuistBit/CODPORT-SP/blob/9ac023f63f760d4de3f3733bccf8baa3caafea53/src/game/gsc_host/g_cod1_training_turret_host.inc#L777) · строки 777–793
- [`docs/optimization/native-game-runtime/evidence/iteration-0662/ENTRY.json`](https://github.com/QuistBit/CODPORT-SP/blob/9ac023f63f760d4de3f3733bccf8baa3caafea53/docs/optimization/native-game-runtime/evidence/iteration-0662/ENTRY.json#L121) · строки 121–178
- [`docs/optimization/native-game-runtime/evidence/iteration-0662/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/9ac023f63f760d4de3f3733bccf8baa3caafea53/docs/optimization/native-game-runtime/evidence/iteration-0662/README.md#L25) · строки 25–25
- [`docs/optimization/native-game-runtime/evidence/iteration-0653/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/9ac023f63f760d4de3f3733bccf8baa3caafea53/docs/optimization/native-game-runtime/evidence/iteration-0653/README.md#L9) · строки 9–13

**Критерий из заключения.** Один владелец от первого срока до первого положительного интервала. Доказать сохранность решения и число стартов.

Сверка относится к исходникам и сохранённым данным. Нового игрового испытания по этой карточке не проводилось. Решение о статусе принимается отдельно. [Свидетельства](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Evidence_9ac023f6.json) · [Проверка ведущего](../../../optimization/native-game-runtime/evidence/iteration-0667/REPORT_CHECK.json)

## Архитектурные зависимости

- Владение контроллером MAP и срок его жизни
- Номер поколения Session и время VM
- Очередь событий и переход между сценарным действием и обычным Think

Без подтверждённой передачи нельзя считать принятым первое самостоятельное решение Actor на Pathfinder.

[GSC VM · задачи и кадры вызова](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-vm) · [GSC · R237, ожидания и продолжение кадра](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-scheduler) · [Сценарная анимация · animscripted и MAIN](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-scripted) · [NPC AI · Think и порядок обработки](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-think)

## Исходники и сохранённые результаты

- [`src/game/cod1_gsc/gsc_session_r243_controller.inc`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/src/game/cod1_gsc/gsc_session_r243_controller.inc#L212) · `gsc_session_take_locomotion`, строка 212
- [`src/game/cod1_gsc/gsc_vm_r237_frame_buckets.inc`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/src/game/cod1_gsc/gsc_vm_r237_frame_buckets.inc#L224) · `r237_frame_time_root`, строка 224

- [`docs/coordination/BLOCKERS.md`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/coordination/BLOCKERS.md) — Ограничение зафиксировано ведущим. Остановка сохраняется.
- [`docs/optimization/native-game-runtime/evidence/iteration-0657/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0657/README.md) — Материал E0659. Контекст исследования, сам по себе не подтверждает техническую приёмку.
- [`docs/optimization/native-game-runtime/evidence/iteration-0659/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0659/README.md) — Материал E0661. Контекст исследования, сам по себе не подтверждает техническую приёмку.
- [`docs/optimization/native-game-runtime/evidence/iteration-0662/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0662/README.md) — Материал E0664. Контекст исследования, сам по себе не подтверждает техническую приёмку.

Связанные работы — `X58` · [X38](../../cases/X38/HANDOFF.md) · [X40](../../cases/X40/HANDOFF.md) · `E0659` · `E0661`.

[Все материалы, их доступность и хеши](REFERENCES.md) · [Структурированные результаты](evidence/FINDINGS.json) · [Снимок состояния](CHECKPOINT.json)

## Вопросы независимой оценки

- Различены ли в имеющихся материалах готовность очереди и наступление положительного интервала?
- Какие выводы относятся к X58 и где заканчивается доказательство для X59?

## Условия принятия

- Отражено решение пользователя по имеющимся материалам и пределам дальнейшей проверки.
- Для технической приёмки нужны независимые допустимые свидетельства общего владельца, времени, результата передачи и отсутствия потери либо повторной доставки. Отдельная проверка регрессий обязательна.

## Пределы и возврат результата

Только оценка сохранённых свидетельств под контролем пользователя. Передача не разрешает возобновление остановленного действия, обход ограничений, публикацию приватных материалов или автоматическое включение изменений.

Провести документальную сверку границ доказательства под контролем пользователя. Различены ли в имеющихся материалах готовность очереди и наступление положительного интервала?

Заключение по [шаблону](../../HANDOFF_TEMPLATE.md) поступает в [очередь интеграции](../../../coordination/INTEGRATION_QUEUE.md). Ведущий отдельно проверяет совместимость, зависимости и регрессии. Сам факт передачи не меняет готовность.

[К реестру](../../README.md)
