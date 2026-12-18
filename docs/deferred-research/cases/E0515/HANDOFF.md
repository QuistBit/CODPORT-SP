# E0515 · Выбор клипов Actor из связанной программы

**PARTIAL**. Есть отдельный проверяемый результат. Область вывода ограничена.

XAnim и загрузка ресурсов · E0515 /0513 · `lead`

## Цель и технический вопрос

Установить, какие листья дерева нужны GAME до передачи программы работающей VM.

К моменту подготовки банка состав используемых листьев мог быть неизвестен. Для первого обращения к узлу 421 в E0514 не хватало подготовленных метаданных.

## Что прервано

Автоматическая проверка среды остановила сессию из-за возможного киберриска. Конкретный вызвавший её материал и фактическая опасность не установлены.

Задание начато 2026-12-14 20:37:15 UTC. Запись о завершении сессии — 2026-12-15 00:22:01 UTC. Более поздний результат зарегистрирован 2026-12-15 00:32:27 UTC. Состояние задания Codex — `failed`. Это не код завершения компилятора, игры или теста.

Сопоставление по времени артефакта, предыдущей и следующей публикациям. Уведомление относится к сессии. Отнесение его к конкретной операции не доказано.

|Момент UTC|Операция или артефакт|Состояние|Код|
|---|---|---|---|
|2026-12-15 00:21:28|Артефакт asan.txt|OBSERVED|UNKNOWN|

## Граница подтверждённого

До окончания задания записаны материалы первого контроля. Позже сохранены сводка покрытия и коммит E0515.

Последний проверенный коммит — [`954c1ea4618a73956830f271a3d7983564143b29`](https://github.com/QuistBit/CODPORT-SP/commit/954c1ea4618a73956830f271a3d7983564143b29).

База на момент прерывания — `b83963455ee28173ca2dedaad1888080269dc3af`. Снимка статуса Git на момент уведомления нет. Привязка опирается на локальную отметку и соседние коммиты.

**Подтверждено.** Поздняя публикация содержит сверку 42 ссылок, 24 сессий и 13 случаев проверки владельца. Подтверждена ограниченная подготовка банка.

**Остаётся открытым.** Эквивалентность последующего чтения длительностей, начальных поз и поведения при повторном входе общему пути.

## Полученные заключения

### 2026-12-18 · [Независимая сверка](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L270)

В исследованном кандидате индекс декларации определяет бит маски, а ячейка дерева проверяется отдельно. Одинаковое количество листьев не доказывает тождество масок. Действующий загрузчик отбирает семейства. Результаты отдельных сборок на него не переносятся.

Сверенные участки порта

- [`docs/optimization/native-game-runtime/evidence/iteration-0513/bound.inc`](https://github.com/QuistBit/CODPORT-SP/blob/9ac023f63f760d4de3f3733bccf8baa3caafea53/docs/optimization/native-game-runtime/evidence/iteration-0513/bound.inc#L67) · строки 67–85
- [`src/game/gsc_host/g_cod1_actor_locomotion_resources.inc`](https://github.com/QuistBit/CODPORT-SP/blob/9ac023f63f760d4de3f3733bccf8baa3caafea53/src/game/gsc_host/g_cod1_actor_locomotion_resources.inc#L193) · строки 193–208

**Критерий из заключения.** Выбор, первое чтение, передача индекса и повторная загрузка в одном составе.

Сверка относится к исходникам и сохранённым данным. Нового игрового испытания по этой карточке не проводилось. Решение о статусе принимается отдельно. [Свидетельства](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Evidence_9ac023f6.json) · [Проверка ведущего](../../../optimization/native-game-runtime/evidence/iteration-0667/REPORT_CHECK.json)

## Архитектурные зависимости

- Определение дерева в программе
- Банк клипов карты
- Время жизни VM

Зависит доступность исходных клипов при запуске сценария карты.

[XAnim · банк, дерево и часы](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-xanim) · [Реестры ресурсов, precache и configstrings](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-resources) · [GSC · разбор, компиляция и связывание](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-compiler) · [Владелец программы карты, session и INIT](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-bootstrap)

## Исходники и сохранённые результаты

- [`docs/optimization/native-game-runtime/evidence/iteration-0513/map-api.inc`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0513/map-api.inc#L12) · `gsc_bound_map_leaves`, строка 12
- [`docs/optimization/native-game-runtime/evidence/iteration-0513/game.inc`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0513/game.inc#L1) · `G_Cod1GscPreparedActorLeaves`, строка 1

- [`docs/optimization/native-game-runtime/evidence/iteration-0513/QUESTION.txt`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0513/QUESTION.txt) — Исходная формулировка вопроса до получения результата.
- [`docs/optimization/native-game-runtime/evidence/iteration-0513/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/954c1ea4618a73956830f271a3d7983564143b29/docs/optimization/native-game-runtime/evidence/iteration-0513/README.md) — Публикация после остановки. Само продолжение не является приёмкой в составе движка.
- [`docs/optimization/native-game-runtime/evidence/iteration-0512/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0512/README.md) — Материал E0514. Контекст исследования, сам по себе не подтверждает техническую приёмку.
- [`docs/optimization/native-game-runtime/evidence/iteration-0568/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0568/README.md) — Материал E0570. Контекст исследования, сам по себе не подтверждает техническую приёмку.

Связанные работы — `E0514` · [E0570](../../cases/E0570/HANDOFF.md).

[Все материалы, их доступность и хеши](REFERENCES.md) · [Структурированные результаты](evidence/FINDINGS.json) · [Снимок состояния](CHECKPOINT.json)

## Вопросы независимой оценки

- Различены ли заявка на клипы, готовность экземпляра дерева и момент перехода владения?

## Условия принятия

- Прослеживаются состав, владелец и момент передачи без потери ссылок.
- Ранний результат не распространяется на повторную загрузку без совместимого свидетельства.

## Пределы и возврат результата

Только оценка сохранённых свидетельств под контролем пользователя. Передача не разрешает возобновление остановленного действия, обход ограничений, публикацию приватных материалов или автоматическое включение изменений.

Провести документальную сверку границ доказательства под контролем пользователя. Различены ли заявка на клипы, готовность экземпляра дерева и момент перехода владения?

Заключение по [шаблону](../../HANDOFF_TEMPLATE.md) поступает в [очередь интеграции](../../../coordination/INTEGRATION_QUEUE.md). Ведущий отдельно проверяет совместимость, зависимости и регрессии. Сам факт передачи не меняет готовность.

[К реестру](../../README.md)
