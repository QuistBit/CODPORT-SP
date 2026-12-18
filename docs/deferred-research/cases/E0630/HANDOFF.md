# E0630 · Один trigger_damage при исполнении состояния 9

**PARTIAL**. Есть отдельный проверяемый результат. Область вывода ограничена.

Контакты Actor и триггеры · E0630 /0628 · `lead`

## Цель и технический вопрос

Согласовать физический контакт с доставкой парных уведомлений действующей сущности.

Две маски и принадлежность кисти определяют разные условия доставки. Одна форма не устанавливает общий порядок взаимодействий.

## Что прервано

Автоматическая проверка среды остановила сессию из-за возможного киберриска. Конкретный вызвавший её материал и фактическая опасность не установлены.

Задание начато 2026-12-16 08:10:25 UTC. Запись о завершении сессии — 2026-12-17 08:09:52 UTC. Более поздний результат зарегистрирован 2026-12-17 08:26:11 UTC. Состояние задания Codex — `failed`. Это не код завершения компилятора, игры или теста.

Сопоставление по времени артефакта, предыдущей и следующей публикациям. Уведомление относится к сессии. Отнесение его к конкретной операции не доказано.

|Момент UTC|Операция или артефакт|Состояние|Код|
|---|---|---|---|
|2026-12-17 08:07:07|Артефакт touch.inc|OBSERVED|UNKNOWN|

## Граница подтверждённого

Файлы стенда зафиксированы до окончания задания. Сводка проверок и публикация E0630 появились позже.

Последний проверенный коммит — [`055068a9deb06b40efca6bfb6298cb448fb65563`](https://github.com/QuistBit/CODPORT-SP/commit/055068a9deb06b40efca6bfb6298cb448fb65563).

База на момент прерывания — `646cdc363fad63694d99ce4fb415105267d9f573`. Снимка статуса Git на момент уведомления нет. Привязка опирается на локальную отметку и соседние коммиты.

**Подтверждено.** Стенд с одной активной кистью и нулевыми spawnflags включает 36 целевых отказов и шесть замен сущности в прежнем слоте.

**Остаётся открытым.** Несколько одновременно действующих областей, остальные флаги, динамические формы и общий игровой результат.

## Полученные заключения

### 2026-12-18 · [Независимая сверка](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L273)

На стенде одной кисти порядок уведомлений touch и порядок исполнения продолжений через 50 мс противоположны. Для 160 пар из 240 на сборку ожидающих задач не было. Вывод ограничен проверенной геометрией, нулевыми флагами и составом стенда.

Сверенные участки порта

- [`docs/optimization/native-game-runtime/evidence/iteration-0628/gsc_vm_map_touch.inc`](https://github.com/QuistBit/CODPORT-SP/blob/9ac023f63f760d4de3f3733bccf8baa3caafea53/docs/optimization/native-game-runtime/evidence/iteration-0628/gsc_vm_map_touch.inc#L43) · строки 43–53
- [`docs/optimization/native-game-runtime/evidence/iteration-0628/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/9ac023f63f760d4de3f3733bccf8baa3caafea53/docs/optimization/native-game-runtime/evidence/iteration-0628/README.md#L15) · строки 15–17

**Критерий из заключения.** Несколько одновременных контактов, смена поколения, исходный порядок и допустимые флаги.

Сверка относится к исходникам и сохранённым данным. Нового игрового испытания по этой карточке не проводилось. Решение о статусе принимается отдельно. [Свидетельства](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Evidence_9ac023f6.json) · [Проверка ведущего](../../../optimization/native-game-runtime/evidence/iteration-0667/REPORT_CHECK.json)

## Архитектурные зависимости

- Пространственная связь
- Физическая и командная маски
- Поколение задачи и сущности

Полнота контактов влияет на выполнение сценарных условий при движении персонажей.

[Триггеры, области и активация](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-trigger) · [CM и SV · формы, маски и трассировка](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-collision) · [Actor · создание, привязка и INIT](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-actor) · [NPC AI · стек состояний и контроллеры](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-state)

## Исходники и сохранённые результаты

- [`docs/optimization/native-game-runtime/evidence/iteration-0628/g_cod1_actor_map_touch.inc`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0628/g_cod1_actor_map_touch.inc#L6) · `ActorMapTouchSend`, строка 6
- [`docs/optimization/native-game-runtime/evidence/iteration-0628/g_cod1_contact_damage.inc`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0628/g_cod1_contact_damage.inc#L6) · `Cod1ContactDamage`, строка 6

- [`docs/optimization/native-game-runtime/evidence/iteration-0628/QUESTION.txt`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0628/QUESTION.txt) — Исходная формулировка вопроса до получения результата.
- [`docs/optimization/native-game-runtime/evidence/iteration-0628/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/055068a9deb06b40efca6bfb6298cb448fb65563/docs/optimization/native-game-runtime/evidence/iteration-0628/README.md) — Публикация после остановки. Само продолжение не является приёмкой в составе движка.
- [`docs/optimization/native-game-runtime/evidence/iteration-0627/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0627/README.md) — Материал E0629. Контекст исследования, сам по себе не подтверждает техническую приёмку.
- [`docs/optimization/native-game-runtime/evidence/iteration-0662/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0662/README.md) — Материал E0664. Контекст исследования, сам по себе не подтверждает техническую приёмку.

Связанные работы — `E0629` · `E0664`.

[Все материалы, их доступность и хеши](REFERENCES.md) · [Структурированные результаты](evidence/FINDINGS.json) · [Снимок состояния](CHECKPOINT.json)

## Вопросы независимой оценки

- Подтверждается ли однократная доставка нужным поколениям при нескольких допустимых пересечениях?

## Условия принятия

- Показано соответствие обеих масок и реального контакта.
- Разделены получатели и исключена доставка новому поколению при повторной выдаче номера.

## Пределы и возврат результата

Только оценка сохранённых свидетельств под контролем пользователя. Передача не разрешает возобновление остановленного действия, обход ограничений, публикацию приватных материалов или автоматическое включение изменений.

Провести документальную сверку границ доказательства под контролем пользователя. Подтверждается ли однократная доставка нужным поколениям при нескольких допустимых пересечениях?

Заключение по [шаблону](../../HANDOFF_TEMPLATE.md) поступает в [очередь интеграции](../../../coordination/INTEGRATION_QUEUE.md). Ведущий отдельно проверяет совместимость, зависимости и регрессии. Сам факт передачи не меняет готовность.

[К реестру](../../README.md)
