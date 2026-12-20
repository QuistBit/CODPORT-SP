# Сопоставление независимого заключения с действующей веткой · E0671

Основание решения — [заключение](../../../../deferred-research/CODPORT-SP_Architecture_9ac023f6.md) и [проверяемые данные](../../../../deferred-research/CODPORT-SP_Evidence_9ac023f6.json) из коммита e78edc6ccea414e986c9bced12bdbcd97fad24bf. Материалы относятся к исходникам 9ac023f63f760d4de3f3733bccf8baa3caafea53. Для E0671 сверены текущее дерево src dcc17d5ce92a5a5c0fa4021db9c4eee4188646ec и проверенные версии инструментов.

Сохранена [проверка 135 ссылок и 95 диапазонов](../iteration-0667/REPORT_CHECK.json). Исходные свидетельства повторно не извлекались. Все 38 фрагментов сопоставлены с решениями по шести разделам. Ссылки на строки отчёта ведут на исходную ревизию. Привязка действующих файлов по Git blob и полная разбивка доступны в [JSON](ARCHITECTURE_REVIEW.json).

**Изменение в исходниках.** В [реестре Actor](../../../../../src/game/gsc_host/g_cod1_actor_registry.inc) очищаются зависимые ссылки при снятии владельца. Сохранены геометрия, непричастные поколения и хвост данных наблюдения. В [проверке M75](M75.json) отделены успешное удаление и отмена. Установка всех полей в игровом сценарии остаётся открытой.

Зафиксирован запуск сценария Pathfinder на отдельной согласованной сборке. Он не подтверждает игровой результат у каждого изученного пути. Прерванные X59, M69 и M50 остаются открытыми. Состояние [реестра](../../../../deferred-research/README.md) и показатели готовности не повышались из-за рассмотрения заключения.

## 1. GSC VM, планировщик анимации и Actor Runtime

### 1.1 · GAME / Actor

Срок сущности, визит и повтор состояния внутри Think различны.

**Новизна.** Уточнение границ E0476. **Подтверждение.** Высокая для переходов, порядок на карте открыт.

**Реализация.** G_RunThink и отдельный сценарный проход читают разное состояние. Срок AI сам по себе не доказывает вызов обработчика 2. **Нужное изменение.** Согласовать порядок обхода и передачу срока. Удерживать единственный внешний визит.

**Решение ведущего.** Принять различие. Синтетический первый кадр исключён.

Строки отчёта [57](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L57), [67–69](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L67-L69), [234](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L234). Фрагменты F08, F09, F10, F11, F12, F13, S03. [Участок порта](../../../../../src/game/cod1_gsc/gsc_vm_locomotion_main.inc).

### 1.2 · Actor / GSC

Отказ записи команды допускает обработку прежнего клипа и вызов scripted INIT.

**Новизна.** Подтверждение E0405 и E0579. **Подтверждение.** Высокая для проверенного пути.

**Реализация.** FreshPrefixInvoke раздельно сообщает успех вызова и admitted, использует копию прежнего клипа. **Нужное изменение.** Сохранить два результата, отдельно учитывать начало и завершение воспроизведения.

**Решение ведущего.** Сохранить реализацию. Статус очереди недостаточен для приёмки анимации.

Строки отчёта [59](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L59), [65](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L65), [78](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L78). Фрагменты S01, S02. [Участок порта](../../../../../src/game/gsc_host/g_cod1_actor_scripted_prefix.inc).

### 1.3 · Session / VM

Однократная выдача запроса происходит раньше проверки готовности VM.

**Новизна.** Новое объяснение ограничения X59. **Подтверждение.** Высокая по коду.

**Реализация.** gsc_session_take_locomotion меняет claimed во временном контексте. Внешний контекст восстанавливается после вызова. **Нужное изменение.** Судьбу выбора AI учитывать отдельно от выдачи запроса.

**Решение ведущего.** Принять условие. Потеря команды и потребность автоматического повтора остаются UNKNOWN.

Строки отчёта [66–68](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L66-L68), [71](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L71). [Участок порта](../../../../../src/game/cod1_gsc/gsc_session_r243_controller.inc).

### 1.4 · GSC / R237

Generation 0 исключает запуск обычного MAIN через показанный вход.

**Новизна.** Новое следствие условий готовности. **Подтверждение.** Высокая по коду, средняя для связи с первым Think.

**Реализация.** locomotion_vm_execute требует закрытого кадра, совпадения времени и положительного поколения. При SAME штатное продвижение пропускается. **Нужное изменение.** При согласовании часов сохранить проверку поколения и различие SAME и первого продвижения.

**Решение ведущего.** Принять. Данные 1150 и 1200 мс относятся к разным сеансам. Допуск VM не расширять.

Строки отчёта [67–71](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L67-L71), [75–76](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L75-L76). [Участок порта](../../../../../src/game/cod1_gsc/gsc_vm_locomotion_main.inc).

### 1.5 · Session / Actor

Существующий MAIN может продолжиться без создания новой задачи.

**Новизна.** Подтверждение. **Подтверждение.** Высокая по коду.

**Реализация.** Session сверяет владельца, serial, ожидание или сон и last_frame. **Нужное изменение.** Сохранить владение и запрет повторного старта на том же кадре.

**Решение ведущего.** Сохранить проверки. Один факт INIT не подтверждает MAIN.

Строки отчёта [67–69](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L67-L69), [78](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L78), [84](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L84). [Участок порта](../../../../../src/game/cod1_gsc/gsc_vm_locomotion_main.inc).

### 1.6 · Pathfinder / Actor

Связь первого визита со сбоем в 24 800 мс остаётся открытой.

**Новизна.** Уточнение E0655, E0659 и E0664. **Подтверждение.** Наблюдения раздельны, причинность UNKNOWN.

**Реализация.** В отдельной диагностике contactRc=47 получен раньше точки выбора. В E0671 в другом составе зафиксирован возврат init с ordinal 914. **Нужное изменение.** Общий порядок требует проверки в разрешённых границах. Не смешивать 927 и 918 с цепочкой 914, 913, 912.

**Решение ведущего.** Сохранить X59 и E0579 открытыми. Исключить пропуск Think и принудительный переход.

Строки отчёта [75–82](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L75-L82). [Участок порта](../../../../../src/game/gsc_host/g_cod1_actor_scripted_controller.inc).

## 2. Удаление NPC и судьба зависимых объектов

### 2.1 · GAME / DObj

Освобождение удаляет связи, освобождает компоненты и меняет идентичность.

**Новизна.** Подтверждение E0413 и M75. **Подтверждение.** Высокая для отдельных операций.

**Реализация.** G_FreeEntity снимает связи до unlink. G_Cod1EntityFree снимает DObj, движение и Actor. **Нужное изменение.** Общий путь сохраняет собственную проверку прежней идентичности.

**Решение ведущего.** Сохранить порядок и сверять завершение транзакции.

Строки отчёта [94](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L94), [106](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L106). Фрагменты D01, D02. [Участок порта](../../../../../src/game/gsc_host/g_cod1_entity_delete_transaction.inc).

### 2.2 · Actor / тело / XAnim

Преобразование тела меняет тип и владельца дерева при сохранении сущности.

**Новизна.** Уточнение E0479. **Подтверждение.** Высокая по маршруту, полное покрытие карты открыто.

**Реализация.** Транзакция удаления в порте описывает другой исход. Эквивалентность переноса дерева для всех типов не подтверждена. **Нужное изменение.** Отдельно проверять нового владельца и шаг следующего кадра.

**Решение ведущего.** Принять разделение. Не освобождать переданное дерево как при окончательном удалении.

Строки отчёта [95](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L95), [196–198](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L196-L198). Фрагменты F13, D05, D06, D07. [Участок порта](../../../../../src/game/gsc_host/g_cod1_entity_delete_transaction.inc).

### 2.3 · Actor / Sentient

Снятие источника очищает время, источник и friendly во всех совпавших строках. Обычное истечение оставляет источник.

**Новизна.** Новая связь D04 с E0379. **Подтверждение.** Высокая для полей, проверено на компоненте.

**Реализация.** В исходной ветке очищались первое слово наблюдения и привязка. Комплект E0607 уже содержал четыре плоскости. В E0671 обработка учитывает в том числе истёкшие строки. **Нужное изменение.** Очищать только ссылки точной аллокации, сохранять геометрию, хвост наблюдения и посторонние строки.

**Решение ведущего.** Реализовано в ActorThreatRelease. Проверены 16 масок в составе 512 сочетаний. Достижимость всех состояний на карте не установлена.

Строки отчёта [96](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L96), [98–100](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L98-L100), [108](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L108). Фрагменты D03, D04, S04, S05. [Участок порта](../../../../../src/game/gsc_host/g_cod1_actor_observation.inc).

### 2.4 · Восприятие / выбор угрозы

При равных временных метках сохранённый источник изменяет последующий выбор строки.

**Новизна.** Новое условное следствие. **Подтверждение.** Высокая по условиям выбора.

**Реализация.** Проверка E0671 различает старое поколение, слот и эпоху и подтверждает сохранность несовпавших записей. **Нужное изменение.** Оставить приоритет совпавшего источника перед самым старым при переносе потребителя.

**Решение ведущего.** Принять семантику очистки. Решение следующего Think в игре остаётся непроверенным.

Строки отчёта [98–102](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L98-L102), [108](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L108). Фрагменты S05, D04, P06. [Участок порта](../../../../../src/game/gsc_host/g_cod1_actor_registry.inc).

### 2.5 · AI / зрение

Текущий и предпочтительный враги сбрасываются независимо. Срок и счётчик связаны с текущим врагом.

**Новизна.** Дополнение к E0575. **Подтверждение.** Высокая по коду и проверке связанного соседа.

**Реализация.** До E0671 очистка ActorThreatRelease и ActorThreatTimer присутствовала в E0607. В основной GAME удаление не обслуживало обе ссылки на врага. Заполнение всех полей в игровом сценарии отдельно не доказано. **Нужное изменение.** Перенести очистку и обновление timer34 для команды 2 с нижним пределом GAME + 500 мс и защитой ревизии.

**Решение ведущего.** Реализовано. Проверены сохранение более позднего срока, переполнение ревизии, счётчик и независимость предпочитаемой цели. Влияние на видимость открыто.

Строки отчёта [96](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L96), [102](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L102), [108](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L108). Фрагменты D03, D04, P06. [Участок порта](../../../../../src/game/gsc_host/g_cod1_actor_registry.inc).

### 2.6 · GAME / Session

Уведомление о смерти допускает последующий отказ. Ранний уход и продолжение текущей корзины проверяются раздельно.

**Новизна.** Уточнение M69, M75 и M79. **Подтверждение.** Высокая для транзакции, поздний путь UNKNOWN.

**Реализация.** DeleteTransactionInvoke помечает notified до вызова. FoleyBucketPost53 и курсор проверяют прежнюю аренду в разных точках. **Нужное изменение.** Считать завершённым только подтверждённое снятие, не закрывать чужой кадр VM.

**Решение ведущего.** Четыре отказа с зависимым Actor сохранены. Девять прежних снятий не закрывают M69.

Строки отчёта [106](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L106), [110–112](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L110-L112). [Участок порта](../../../../../src/game/gsc_host/g_cod1_entity_delete_transaction.inc).

### 2.7 · Предметы / карта

Успешное удаление в одной сборке не восстанавливает историческую аллокацию.

**Новизна.** Уточнение E0640 и E0641. **Подтверждение.** Высокая для 547/1, E0639 UNKNOWN.

**Реализация.** EntityDeleteEligible ограничивает ветку. В отдельном составе проверены unlink и 468 сочетаний классов, форм и состояний. **Нужное изменение.** Сохранять привязку к родителю, поколению и моменту unlink.

**Решение ведущего.** Оставить E0640 открытым. Результат на NPC имеет отдельные границы.

Строки отчёта [114](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L114), [118–120](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L118-L120). [Участок порта](../../../../../src/game/gsc_host/g_cod1_entity_delete.inc).

## 3. Пространственные данные, поза и направление взгляда

### 3.1 · Восприятие

Строка наблюдения содержит текущие позиции обоих участников, время и данные цели.

**Новизна.** Подтверждение. **Подтверждение.** Высокая для указанного пути.

**Реализация.** ActorObservationCurrentPose читает r.currentOrigin. ActorObservationWriteBody проверяет идентичность, затем записывает память. **Нужное изменение.** Сохранить отдельные поля наблюдателя и цели.

**Решение ведущего.** Сохранить чтение. В E0671 уточнён комментарий о привязке после снятия.

Строки отчёта [130](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L130), [151](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L151). Фрагменты P01. [Участок порта](../../../../../src/game/gsc_host/g_cod1_actor_observation.inc).

### 3.2 · Actor / кэш глаз

Один обновитель заполняет XYZ и горизонтальную ось. Время ставится до поиска кости.

**Новизна.** Новое расхождение полноты кэша. **Подтверждение.** Высокая для полей, смешанная поза остаётся гипотезой.

**Реализация.** ActorEyeInvoke хранит позицию, время и личность. Доказательства единого снимка с осью в этой структуре нет. **Нужное изменение.** Согласовать позицию и ось по одной версии позы. Исключить чтение незавершённой записи.

**Решение ведущего.** Принять требование к снимку. Сохранять текущую проверку перед публикацией.

Строки отчёта [131](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L131), [138](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L138), [155](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L155). Фрагменты P02, P03, P10. [Участок порта](../../../../../src/game/gsc_host/g_cod1_actor_look_host.inc).

### 3.3 · DObj / скелет

Готовность кости, построение матрицы и получение мирового тега разделены.

**Новизна.** Подтверждение границы. **Подтверждение.** Высокая для порядка.

**Реализация.** Порт имеет расчёт позы DObj и чтение тегов. Разные времена готовности нельзя свести к одному флагу. **Нужное изменение.** Сверять матрицу, позу, местоположение и углы на момент потребления.

**Решение ведущего.** Сохранить раздельные проверки.

Строки отчёта [132](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L132), [138–139](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L138-L139). Фрагменты P04, P05. [Участок порта](../../../../../src/qcommon/cod1_actor_dobj_pose14.h).

### 3.4 · Actor / голова

При отсутствующей кости есть отдельная ветвь с высотой 64 и исходным направлением.

**Новизна.** Новое ограничение применимости. **Подтверждение.** Высокая для ветвления, применение на первом INIT неизвестно.

**Реализация.** Действующая проверка не доказывает тождество отсутствующей кости, ошибки композиции и отсутствия клипа. **Нужное изменение.** Отделить результат поиска кости от ошибок подготовки и просроченного владения.

**Решение ведущего.** Сохранить отказ при недостоверной позе. Подставлять фиксированную высоту при ошибке загрузки нельзя.

Строки отчёта [131](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L131), [139](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L139), [157](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L157). Фрагменты P02, P10. [Участок порта](../../../../../src/game/gsc_host/g_cod1_actor_look_host.inc).

### 3.5 · Видимость / противник

Отрицательная проекция при активном фильтре допускает ранний выход до трассировки.

**Новизна.** Уточнение E0574, E0659 и E0664. **Подтверждение.** Высокая для условия, конкретная мировая поза UNKNOWN.

**Реализация.** В отдельном составе отрицательная проекция около −1612,115. Данные подготовки X77 не определяют итоговую матрицу. **Нужное изменение.** Учитывать текущую и предпочтительную цель при выборе аргумента фильтра.

**Решение ведущего.** Оставить M50 открытым. Ранний выход сам по себе не доказывает неисправность трассы.

Строки отчёта [133](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L133), [144](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L144), [153](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L153). Фрагменты P06, P07. [Участок порта](../../../../../src/game/gsc_host/g_cod1_actor_look_host.inc).

### 3.6 · XAnim / взгляд

Назначение трёх индексов, команды 97, 97, 109 и последующее чтение TAG_EYE разделены.

**Новизна.** Уточнение E0569 и E0570. **Подтверждение.** Высокая для вызовов, результат вращения открыт.

**Реализация.** ActorLookApply дополнительно сверяет три имени у именованной регистрации. Доказательства правила во внутренних службах оригинала нет. **Нужное изменение.** Уточнить контракт индексов до изменения ограничителя. Сохранить привязку к владельцу.

**Решение ведущего.** Текущую проверку оставить. Назначение узла не закрывает E0570.

Строки отчёта [134](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L134), [140](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L140). Фрагменты P08, P09. [Участок порта](../../../../../src/game/gsc_host/g_cod1_actor_look_host.inc).

### 3.7 · Actor / подавление

Обычное истечение срабатывает на 300 мс для friendly или на пороге suppressionwait. Сбрасывается также байт ближайшего узла наблюдателя.

**Новизна.** Новая связь со смыслом маски 0x80. **Подтверждение.** Высокая для условий, эффект на карте открыт.

**Реализация.** Ветка содержит suppressionwait и observation58. E0671 обрабатывает уход источника. Полного общего обслуживания истечения этим изменением не добавлено. **Нужное изменение.** Разделять запись нуля, изменение значения, актуальность узла и кэш глаз.

**Решение ведущего.** Сохранить отдельную проверку срока. Нулевые входы не доказывают изменение состояния при записи нулей.

Строки отчёта [146–153](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L146-L153). Фрагменты F12, F14, S04, P01. [Участок порта](../../../../../src/game/gsc_host/g_cod1_actor_script_fields.inc).

## 4. Доставка XAnim в GSC VM

### 4.1 · XAnim / часы

Имя регистрации является событием, пересечённая метка передаётся параметром. Конец и частичное продвижение различны.

**Новизна.** Подтверждение R237. **Подтверждение.** Высокая для эталонного клипа.

**Реализация.** Часы тела и лица формируют сообщения с собственной копией строк и состоянием продолжения. **Нужное изменение.** Сохранять различие события и параметра, время end и поправку 0,001 с в соответствующей операции.

**Решение ведущего.** Сохранить контракт. Проверять порядок 141, 142, затем 143 и end на исходном примере.

Строки отчёта [165](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L165), [176](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L176). Фрагменты F04. [Участок порта](../../../../../src/game/gsc_host/g_cod1_actor_face_frame.inc).

### 4.2 · GAME / VM

Частичный шаг обслуживает текущую VM. При полном шаге специального входа здесь нет.

**Новизна.** Подтверждение и уточнение. **Подтверждение.** Высокая для условия.

**Реализация.** CourseClockStep46 и Drain передают события. FoleyDispatchFrameSliceCore вызывает Bucket при resume. **Нужное изменение.** Сохранять индекс и единственную подготовку при исчерпании бюджета.

**Решение ведущего.** Не добавлять вызов VM после каждого end.

Строки отчёта [169–170](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L169-L170), [176](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L176). Фрагменты F03, F04. [Участок порта](../../../../../src/game/gsc_host/g_cod1_actor_face_frame.inc).

### 4.3 · XAnim / очередь

Момент постановки относительно фиксации дерева различается.

**Новизна.** Новое ограничение наблюдаемости. **Подтверждение.** Средняя для эффекта.

**Реализация.** В порте публикация дерева предшествует Drain. Повторный вход в этом промежутке не доказан. **Нужное изменение.** Сверять видимость фазы у первого потребителя. Не переставлять запись без проверки отката.

**Решение ведущего.** Порядок зафиксирован как открытое расхождение.

Строки отчёта [165](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L165), [176](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L176), [182](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L182). [Участок порта](../../../../../src/game/gsc_host/g_cod1_actor_face_frame.inc).

### 4.4 · Session / GSC

Успешная доставка возможна без пробуждений. Выбор задачи зависит от фильтра, endon и порядка вставки.

**Новизна.** Подтверждение X40 и E0476. **Подтверждение.** Высокая по коду.

**Реализация.** FoleySessionQueueFrameNote допускает ноль. payload_deliver и R237 управляют переходом и выбором задачи. **Нужное изменение.** Различать подписку, согласование, очередь и выполнение. Сохранить отмену.

**Решение ведущего.** Сохранить правила. Отдельно проверять порядок 4,1,2,3 и 4,1,3 с отменой.

Строки отчёта [177](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L177), [186](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L186). [Участок порта](../../../../../src/game/gsc_host/g_cod1_training_turret_host.inc).

### 4.5 · XAnim / регистрация

Регистрация, отделённый пакет и продолжение VM имеют разные сроки жизни.

**Новизна.** Уточнение X38. **Подтверждение.** Высокая для раздельных хранилищ.

**Реализация.** ActorGenericNamedCancelCell сбрасывает локальные данные. E0670 использует его при очистке поддерева. Доставка дополнительно проверяет поколение. **Нужное изменение.** Не удалять принятую задачу только при сбросе регистрации. Сохранять обработку endon и ухода владельца.

**Решение ведущего.** Принять границы. Совпадение строки не подтверждает личность получателя.

Строки отчёта [176–178](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L176-L178), [184](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L184). [Участок порта](../../../../../src/game/gsc_host/g_cod1_actor_face_frame.inc).

### 4.6 · Actor / GSC

Задача A после полного шага может выполняться при частичном шаге B.

**Новизна.** Новая гипотеза. **Подтверждение.** Средняя для возможности, конкретный случай UNKNOWN.

**Реализация.** Отдельные точки VM допускают разное происхождение события и владельца текущего обхода. **Нужное изменение.** В разрешённой проверке различать источник и обслуживаемый слот, повторно сверять владение после VM.

**Решение ведущего.** X38 и X40 остаются открытыми. Смена владельца в конкретном кадре не доказана.

Строки отчёта [169–170](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L169-L170), [180–184](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L180-L184). Фрагменты F04. [Участок порта](../../../../../src/game/cod1_gsc/gsc_vm_r237_frame_buckets.inc).

### 4.7 · CGAME / звук

Клиентская обработка noteTrackSoundA…D отделена от серверной доставки.

**Новизна.** Подтверждение разграничения. **Подтверждение.** Высокая для указанного обхода.

**Реализация.** Клиентское наблюдение, микшер и пробуждение GSC дают разные свидетельства. В E0671 прошли все 20 цепочек GAME и CGAME брифинга. Отметки запуска и окончания каждого голоса в микшере отсутствуют. **Нужное изменение.** Не использовать слышимость или PCM как достаточное доказательство серверной ноты.

**Решение ведущего.** Сохранить раздельную приёмку. Выводов о физическом устройстве нет.

Строки отчёта [172](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L172). Фрагменты C01. [Участок порта](../../../../../src/cgame/cg_cod1_sound_notify.inc).

## 5. Подготовка анимационных ресурсов и срок жизни деревьев

### 5.1 · ATR / банк клипов

Состав узлов зависит от ссылок и режима связывания. Один ATR давал 2, 3 и 16 узлов.

**Новизна.** Подтверждение E0410. **Подтверждение.** Высокая на указанном примере.

**Реализация.** Загрузчик отбирает семейства и ordinal 892. В E0515 определение создаёт связанная программа. **Нужное изменение.** Сводить отбор к результату связывания с отдельным учётом обязательных ресурсов. Соблюдать порядок детей.

**Решение ведущего.** Оставить E0515 открытым. Равенство каталога не означает одинаковый выбор.

Строки отчёта [194](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L194), [202–204](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L202-L204). [Участок порта](../../../../../src/game/gsc_host/g_cod1_actor_locomotion_resources.inc).

### 5.2 · XAnim / GSC

Бит маски принадлежит декларации ordinal−1. Проверка динамической ячейки и её родителя отдельна.

**Новизна.** Новая формализация границы. **Подтверждение.** Высокая по коду E0515.

**Реализация.** В кандидате E0515 gsc_bound_map_leaves разделяет проверяемый узел и номер бита. В основном дереве такой функции нет. Составы на 263 и 286 клипов различаются. **Нужное изменение.** Различать типы индексов. Проверять соответствие, границы 31/32 и 63/64 и первое чтение.

**Решение ведущего.** Принять правило индексации. Количество листьев недостаточно для переноса.

Строки отчёта [204–206](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L204-L206), [219](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L219). [Участок порта](../../../../../src/game/gsc_host/g_cod1_actor_locomotion_resources.inc).

### 5.3 · XAnim / тело

Источники дерева различаются у Actor, тела и обычного объекта.

**Новизна.** Уточнение E0479. **Подтверждение.** Высокая для показанных маршрутов.

**Реализация.** Раздельное хранение и выдача ссылок в порте ещё не покрывают весь переход типа. **Нужное изменение.** Передавать право изменения при смене владельца отдельно от снятия записи.

**Решение ведущего.** Не вводить универсальное немедленное освобождение.

Строки отчёта [196–198](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L196-L198), [212](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L212). Фрагменты D01, D05, D06, D07. [Участок порта](../../../../../src/game/gsc_host/g_cod1_actor_dobj.inc).

### 5.4 · DObj / клиент

Снятие серверного объекта и прекращение использования клиентом могут расходиться во времени.

**Новизна.** Подтверждение E0413. **Подтверждение.** Высокая на script_model, средняя для полного цикла.

**Реализация.** Серверные проверки владения и клиентская замена раздельны. Прохождение повторной загрузки для всех типов открыто. **Нужное изменение.** Отделять снятие, последнюю ссылку клиента и возврат памяти.

**Решение ведущего.** Принять критерий. Требуется регрессия на замене и смене карты.

Строки отчёта [198](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L198), [210–215](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L210-L215). Фрагменты D01, D07. [Участок порта](../../../../../src/game/gsc_host/g_cod1_shared_dobj.inc).

### 5.5 · VM / ресурсы

Определение программы передаётся однократно. Заимствованные root и body живут до последнего потребителя.

**Новизна.** Синтез существующих ограничений. **Подтверждение.** Средняя для всех ветвей завершения.

**Реализация.** Освобождение в загрузчике различает собственные и заимствованные ресурсы. Один полный цикл до повторной карты не доказан. **Нужное изменение.** Сверять отмену до передачи, уничтожение после передачи и первый реальный клип.

**Решение ведущего.** Сохранить текущие гарантии. Приёмку банка по одному имени исключить.

Строки отчёта [202](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L202), [210–219](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L210-L219). [Участок порта](../../../../../src/game/gsc_host/g_cod1_actor_locomotion_resources.inc).

## 6. Серверный игровой кадр и его продолжение

### 6.1 · Сервер / GAME

Повторный вход в открытый кадр сохраняет его время.

**Новизна.** Подтверждение. **Подтверждение.** Высокая.

**Реализация.** G_OpenFrame сохраняет открытый кадр с временем сервера. **Нужное изменение.** Контролировать номер, фазу и индекс до повторного входа.

**Решение ведущего.** Сохранить 20 Гц и отсутствие второго открытия при паузе.

Строки отчёта [229](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L229), [247](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L247). Фрагменты F01. [Участок порта](../../../../../src/game/g_main.c).

### 6.2 · GAME / триггеры

Повтор получателя отделён волной. Важны поколения, перестановка с последней записью и текущая VM.

**Новизна.** Подтверждение с ограничением профиля. **Подтверждение.** Высокая для механизма.

**Реализация.** C1TQ_Drain имеет волны и перестановку. Реальный выбор службы зависит от профиля. **Нужное изменение.** Сохранять семантику обслуживания и на пустом входе.

**Решение ведущего.** Сохранить проверенный алгоритм. Факт использования учитывать отдельно.

Строки отчёта [230](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L230). Фрагменты F02. [Участок порта](../../../../../src/game/g_cod1_trigger_queue.h).

### 6.3 · XAnim / обход

Проход подготовки и проход шага начинаются с индекса 4. При паузах их индексы меняются по-разному.

**Новизна.** Уточнение механизма паузы. **Подтверждение.** Высокая для границ.

**Реализация.** Хост имеет стадии разных владельцев, есть продолжение внутри текущего Actor. **Нужное изменение.** Согласовать порядок всех слотов. Различать переход после подготовки и возврат на тот же частичный шаг.

**Решение ведущего.** Уточнить прежний вывод о паузе только между Actor. Единство обхода карты пока открыто.

Строки отчёта [231–232](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L231-L232), [257](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L257). Фрагменты F03, F04. [Участок порта](../../../../../src/game/gsc_host/g_cod1_native_thread_frame.inc).

### 6.4 · R237 / серверное время

Продвижение до цели оставляет её корзину. Обслуживание CURRENT имеет отдельную причину.

**Новизна.** Подтверждение. **Подтверждение.** Высокая для семантики.

**Реализация.** R237 сохраняет правую границу. Хост также вызывает CURRENT. **Нужное изменение.** Отмечать причину обслуживания при сравнении сроков.

**Решение ведущего.** Не объединять запись срока и фактический запуск.

Строки отчёта [233](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L233), [245](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L245). Фрагменты F05. [Участок порта](../../../../../src/game/cod1_gsc/gsc_vm_r237_frame_buckets.inc).

### 6.5 · GAME / SV

Родитель обрабатывается раньше связанной сущности. Штамп ставится до срока. Подготовка публикации отличается от отправки.

**Новизна.** Уточнение сопоставления стадий. **Подтверждение.** Высокая для фрагментов, общая эквивалентность открыта.

**Реализация.** GSC_FRAME_ACTORS предшествует общему циклу. SV_FrameWithBudget и SV_PublishFrame отделяют готовность и отправку. **Нужное изменение.** Контролировать повтор визита, обход родителя и единственность публикации.

**Решение ведущего.** Оставить открытым порядок общей фазы Actor. Не считать итоговый снимок достаточным.

Строки отчёта [234–235](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L234-L235). Фрагменты F06, F07, F08, F09, F10. [Участок порта](../../../../../src/game/gsc_host/g_cod1_gsc_test.c).

### 6.6 · XAnim / возврат VM

Живой владелец с 0x10000 после частичного шага пропускает остаток слота на показанном пути.

**Новизна.** Новое конкретное расхождение. **Подтверждение.** Высокая для ветвления, достижимость на карте UNKNOWN.

**Реализация.** FoleyDispatchFrameSliceCore отказывает до сохранения продолжения. Доказаны пути сброса бита, установка в нужном окне не установлена. **Нужное изменение.** Согласовать судьбу открытого дерева и повторную проверку после паузы. Условие владения сохраняется.

**Решение ведущего.** Не заменять отказ успехом. В очередь отдельная проверка частичного шага и следующего слота.

Строки отчёта [239–241](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L239-L241). Фрагменты F04. [Участок порта](../../../../../src/game/gsc_host/g_cod1_turret_host.inc).

### 6.7 · GSC / ожидание

Для первого подходящего wait в jumpers прибавляется 50 мс. Признак общий для экземпляра VM.

**Новизна.** Новая оценка области действия прежней поправки. **Подтверждение.** Высокая по коду, участие в данном сеансе UNKNOWN.

**Реализация.** training_tower_bootstrap_wait в общем R237 проверяет конкретный модуль, функцию и аргумент. Оба исполнителя используют общий расчёт. **Нужное изменение.** Заменить зависимость от имени общей привязкой к созданию потока только после подтверждения сроков и регрессии Training.

**Решение ведущего.** Зафиксировать долг. Новые исключения по имени карты не вводить.

Строки отчёта [243–245](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L243-L245). Фрагменты F05. [Участок порта](../../../../../src/game/cod1_gsc/gsc_vm_r237_frame_buckets.inc).

### 6.8 · SV / GAME / XAnim

При передаче карты возможны 150 мс между соседними временами GAME при шаге XAnim 50 мс.

**Новизна.** Уточнение нескольких шкал. **Подтверждение.** Высокая для кода, реальный интервал зависит от фазы.

**Реализация.** В sv_init выполняются подготовительные вызовы. ActorFrameCadence разрешает особые интервалы при проверке соседства и владельца. **Нужное изменение.** Различать фактическое время сервера, логические корзины и фиксированное dt анимации.

**Решение ведущего.** Сохранить контроль соседства и поколений, не масштабировать dt по общей разнице.

Строки отчёта [247](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L247). Фрагменты F01, F03, F04, F05. [Участок порта](../../../../../src/server/sv_init.c).

### 6.9 · Контакт / VM

Уведомления touch переданы кисти и Actor по порядку, продолжения могут исполниться в обратном порядке.

**Новизна.** Уточнение E0629 и E0630. **Подтверждение.** Высокая для одной кисти, обобщение UNKNOWN.

**Реализация.** В отдельном составе без флагов подтверждён разный порядок. Для 160 из 240 пар в каждой сборке не было ожиданий. **Нужное изменение.** Отделять порядок отправки от очереди задач и собственного обработчика.

**Решение ведущего.** Сохранить E0630 открытым для нескольких объектов и флагов.

Строки отчёта [249–253](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L249-L253). Фрагменты T01. [Участок порта](../../../../../src/game/g_cod1_trigger_queue.h).

### 6.10 · Интеграция / переносимость

Владельцем времени и возобновления должен быть один игровой кадр.

**Новизна.** Сводное требование приёмки. **Подтверждение.** Архитектурный критерий.

**Реализация.** Состояние распределено между сервером, открытым GAME, курсорами Actor и VM. **Нужное изменение.** Сверять одинаковые входы без пауз и с паузами по фазе, индексу, поколению, событиям, позе и снятию владельца. Адреса x86 не переносить в интерфейсы.

**Решение ведущего.** Принять порядок проверки. Совпадение маршрута кампании не заменяет проверку эквивалентности.

Строки отчёта [255–257](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L255-L257), [280–297](https://github.com/QuistBit/CODPORT-SP/blob/e78edc6ccea414e986c9bced12bdbcd97fad24bf/docs/deferred-research/CODPORT-SP_Architecture_9ac023f6.md#L280-L297). Фрагменты F01, F02, F03, F04, F05, F06, F07. [Участок порта](../../../../../src/game/g_main.c).

## Ограничения и открытые вопросы

**[X59](../../../../deferred-research/cases/X59/HANDOFF.md) · INTERRUPTED**

Нулевое поколение препятствует показанному пути VM. Прямой вызов с временным владельцем подтверждён для бегуна Training. Вызов take_locomotion у Actor 178 на Pathfinder не доказан. Срок AI в 1150 мс не означает такой же nextthink. Поколение 1 на 1200 мс получено отдельно. Причинная связь со сбоем на 24800 мс не установлена.

**[M69](../../../../deferred-research/cases/M69/HANDOFF.md) · INTERRUPTED**

Подтверждена ранняя транзакция снятия инструктора 199/228. Для продолжения после снятия важны точка проверки и наличие самой ссылки. Условие стадии 4 при несовпадении личности переданного инструктора не распространяется на случай, где раннее снятие уже подтверждено и ссылки нет. Поздний уход остаётся без доказательства.

**[M50](../../../../deferred-research/cases/M50/HANDOFF.md) · INTERRUPTED**

Проекция направления, положение цели в памяти и восстановление позы головы проверяются раздельно. Данные первого визита допускают отрицательный результат геометрической проверки без трассы. Из них нельзя установить одну фактически опубликованную позу. Восемь файлов подготовки не подтверждают выполнения опыта.

**[E0515](../../../../deferred-research/cases/E0515/HANDOFF.md) · PARTIAL**

В исследованном кандидате индекс декларации определяет бит маски, а ячейка дерева проверяется отдельно. Одинаковое количество листьев не доказывает тождество масок. Действующий загрузчик отбирает семейства. Результаты отдельных сборок на него не переносятся.

**[E0570](../../../../deferred-research/cases/E0570/HANDOFF.md) · PARTIAL**

В E0569 контролируемая постановка показала порядок назначения, а Pathfinder остановился на регистрации. В E0570 в отдельном составе пройдена прежняя граница. Настройка узлов не доказывает фактического поворота головы и не определяет итоговую матрицу.

**[E0579](../../../../deferred-research/cases/E0579/HANDOFF.md) · PARTIAL**

Принятие очередью, отказ и возврат init различимы. Первый запрос, фактическое воспроизведение и завершение на той же регистрации пока не связаны. Результат отдельного испытания жестов к этому случаю напрямую не переносится.

**[E0630](../../../../deferred-research/cases/E0630/HANDOFF.md) · PARTIAL**

На стенде одной кисти порядок уведомлений touch и порядок исполнения продолжений через 50 мс противоположны. Для 160 пар из 240 на сборку ожидающих задач не было. Вывод ограничен проверенной геометрией, нулевыми флагами и составом стенда.

**[E0640](../../../../deferred-research/cases/E0640/HANDOFF.md) · PARTIAL**

В отдельном кандидате уже проверены 26 классов предметов, три формы и шесть состояний. Новая сверка должна учитывать имеющиеся 468 сочетаний. Успех E0641 не позволяет восстановить исторические слот и поколение E0639. Их значение остаётся UNKNOWN.

**[X38](../../../../deferred-research/cases/X38/HANDOFF.md) · PARTIAL**

Копия сообщения сохраняет строки. Доставка Foley дополнительно зависит от совпадения поколения регистрации до и после постановки. Время жизни копии не удостоверяет действительность получателя и момент исполнения.

**[X40](../../../../deferred-research/cases/X40/HANDOFF.md) · PARTIAL**

Приём уведомления с нулём пробуждений допустим. Отдельно нужны подписка, фильтр, постановка и фактическое исполнение. Обработка задачи одного владельца при обслуживании другого остаётся гипотезой.

Дальнейшие изменения проходят через [общую очередь](../../../../coordination/INTEGRATION_QUEUE.md). Уточнения независимого анализа не заменяют проверку потребителей и регрессию.
