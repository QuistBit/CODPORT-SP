# E0640 · Удаление сценарного предмета после снятия связи

**PARTIAL**. Есть отдельный проверяемый результат. Область вывода ограничена.

Предметы и жизненный цикл сущностей · E0640 /0638 · `lead`

## Цель и технический вопрос

Установить границу допустимого удаления предмета на этапе после приземления.

В E0639 в 21450 мс зафиксирован общий отказ R204 при удалении gun_on_ground. Слот и поколение конкретной цели в том сеансе отсутствуют.

## Что прервано

Автоматическая проверка среды остановила сессию из-за возможного киберриска. Конкретный вызвавший её материал и фактическая опасность не установлены.

Задание начато 2026-12-17 08:21:11 UTC. Запись о завершении сессии — 2026-12-17 12:39:04 UTC. Более поздний результат зарегистрирован 2026-12-17 14:13:33 UTC. Состояние задания Codex — `failed`. Это не код завершения компилятора, игры или теста.

Сопоставление по времени артефакта, предыдущей и следующей публикациям. Уведомление относится к сессии. Отнесение его к конкретной операции не доказано.

|Момент UTC|Операция или артефакт|Состояние|Код|
|---|---|---|---|
|2026-12-17 12:38:26|Артефакт prepare_vm.py|OBSERVED|UNKNOWN|

## Граница подтверждённого

Перед прерыванием сохранена подготовка компонента. Позднее ведущий опубликовал проверки E0640.

Последний проверенный коммит — [`391a1d6fe2e235753b15d2e5afc446769cdfe9bf`](https://github.com/QuistBit/CODPORT-SP/commit/391a1d6fe2e235753b15d2e5afc446769cdfe9bf).

База на момент прерывания — `b695020c1acee2de3b54f01d1243bab1c375637a`. Снимка статуса Git на момент уведомления нет. Привязка опирается на локальную отметку и соседние коммиты.

**Подтверждено.** Подтверждено различие уже завершившегося освобождения и подмены после фиксации. Повторная выдача слота проверялась отдельно. Последующие наблюдения не восстанавливают отсутствующие поля E0639.

**Остаётся открытым.** Точная причина исходного отказа и номер цели, приёмка на всех классах предметов. Более поздний проход прежней точки не восполняет утраченное наблюдение.

## Архитектурные зависимости

- Ссылка VM на предмет
- Связь с миром
- Поколение при повторном использовании

Связано с продолжением Pathfinder после приземления и обработкой предметов.

[Инвентарь, боезапас и предметы](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-inventory) · [Жизненный цикл gentity_t · delete, G_FreeEntity и освобождение данных VM](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-entity-lifetime) · [Связи сущностей · linkto, unlink и обход дочерних объектов](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-entity-link) · [Переходы между миссиями и старт карты](../../../optimization/ENGINE_SYSTEMS_READINESS.md#s-transition)

## Исходники и сохранённые результаты

- [`docs/optimization/native-game-runtime/evidence/iteration-0638/g_cod1_entity_delete_item.inc`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0638/g_cod1_entity_delete_item.inc#L13) · `DeleteItemCapture`, строка 13
- [`docs/optimization/native-game-runtime/evidence/iteration-0638/g_cod1_entity_delete_item.inc`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0638/g_cod1_entity_delete_item.inc#L43) · `DeleteItemDetached`, строка 43

- [`docs/optimization/native-game-runtime/evidence/iteration-0638/QUESTION.txt`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0638/QUESTION.txt) — Исходная формулировка вопроса до получения результата.
- [`docs/optimization/native-game-runtime/evidence/iteration-0638/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/391a1d6fe2e235753b15d2e5afc446769cdfe9bf/docs/optimization/native-game-runtime/evidence/iteration-0638/README.md) — Публикация после остановки. Само продолжение не является приёмкой в составе движка.
- [`docs/optimization/native-game-runtime/evidence/iteration-0637/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0637/README.md) — Материал E0639. Контекст исследования, сам по себе не подтверждает техническую приёмку.
- [`docs/optimization/native-game-runtime/evidence/iteration-0639/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0639/README.md) — Материал E0641. Контекст исследования, сам по себе не подтверждает техническую приёмку.
- [`docs/optimization/native-game-runtime/evidence/iteration-0665/README.md`](https://github.com/QuistBit/CODPORT-SP/blob/6f6fb90292e7eacb4079e243cd036807c41bdff9/docs/optimization/native-game-runtime/evidence/iteration-0665/README.md) — Материал E0667. Контекст исследования, сам по себе не подтверждает техническую приёмку.

Связанные работы — `E0639` · `E0641` · `E0667`.

[Все материалы, их доступность и хеши](REFERENCES.md) · [Структурированные результаты](evidence/FINDINGS.json) · [Снимок состояния](CHECKPOINT.json)

## Вопросы независимой оценки

- Как отделить известный отказ от гипотезы о конкретном предмете и последующей успешной работе другого состава?

## Условия принятия

- Раздельно подтверждены исходный владелец, завершение снятия связи и отсутствие влияния на новую сущность.
- Есть совместимый результат прохождения и регрессий без неподтверждённой атрибуции исходного слота.

## Пределы и возврат результата

Только оценка сохранённых свидетельств под контролем пользователя. Передача не разрешает возобновление остановленного действия, обход ограничений, публикацию приватных материалов или автоматическое включение изменений.

Провести документальную сверку границ доказательства под контролем пользователя. Как отделить известный отказ от гипотезы о конкретном предмете и последующей успешной работе другого состава?

Заключение по [шаблону](../../HANDOFF_TEMPLATE.md) поступает в [очередь интеграции](../../../coordination/INTEGRATION_QUEUE.md). Ведущий отдельно проверяет совместимость, зависимости и регрессии. Сам факт передачи не меняет готовность.

[К реестру](../../README.md)
