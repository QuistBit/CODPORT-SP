# E0075 / итерация0073 — native trigger producer, filter и think

Продолжение B4C2 по двум неизвестным E0074: `0x20043DD0` и `0x20043810`. Parent `f179b8ca032bcad18dc4768ca7815e34675d7a7f`, production src-tree `1f24b412b4365fd91b48bc26db9966e15ab1f69e` неизменен. Принят статический контракт, не производственная реализация magicbullet.

## Новый результат

`0x20043DD0` — фильтр по entity spawnflags`+0x130` и native damage mod. Установлены все три встроенные switch lookup/target таблицы; их data не считались инструкциями. Единица означает допуск, ноль — отказ. Несколько установленных битов объединяют запреты:

| Бит flags | Отклоняемые native mod |
|---|---|
| 1 | 1 |
| 2 | 2 |
| 4 | 3–6 |
| 8 | 9,10,13,14,15,24 |
| 16 | 4,6,10,14 |
| 32 | 7 |
| 64 | 18 |
| 256 | 0,11,12,16,17,19–23 |

Прочие биты непосредственно этим фильтром не проверяются. Отрицательный sentinel−1 проходит его unsigned range guards. Таблица относится к исходным mod, не числам RTCW `meansOfDeath_t`; без отображения enum подставлять портированные числа нельзя.

`0x20043810` — producer общей очереди, а не произвольный target callback. После gate-like ENGINE import с аргументом1 сохраняется запись12B: receiver WORD, source WORD, stamp receiver DWORD, stamp source DWORD. Stamps берутся из entity`+0x98`. Очередь имеет256 записей; при count==256 выполняется непосредственный notify-like вызов с одним source entity аргументом, без перезаписи очереди. При false gate ничего не добавляется. Назначение gate пока не восстановлено полностью.

Это связывает новый producer с уже описанной [стадией0–1 оригинала](../../../ACTOR_ARCHITECTURE_AUDIT.md): проверяются stamps обоих участников, для receiver допускается одно уведомление за wave, повторный receiver сохраняется на следующую wave. Обработанные/устаревшие записи удаляются заменой последней; FIFO-порядок из этого не следует. Между waves вызывается текущая VM, что допускает изменения/новые записи из GSC. При partial budget стадия может уступить управление. Контракт scheduler переиспользован; полные прежние tick/frame-input опыты не повторялись. Узкие xrefs/срезы подтвердили связь с найденным producer.

Дополнительные queue xrefs оказались записью/чтением count и count*12B records в archive-пути. Поэтому будущее состояние очереди нельзя безусловно очищать при save/restore. Точные callsite spans сохранены; полноценная семантика архива и save/load этим не принята.

## Think и знак ожидания

Сохранённый scheduler audit уже определяет `+0x1A4` как nextthink и `+0x1A8` как индекс таблицы. Matching readback подтвердил границу `0 < nextthink <= level.time`, обнуление срока и dispatch через`0x200A5978`. Targeted entries:15→`0x20043970` сбрасывает nextthink;9→`0x20046200` — retirement/free family;25→`0x20045770` — отдельный периодический обработчик, его полная семантика не восстановлена.

Снята неопределённость E0074: binary32 по`0x2009A200` равен **−1000**, по`0x2009A204` — **1/32768**. Поэтому наблюдаемое `leveltime − converted_value` в positive-wait ветке означает будущий срок для обычного положительного интервала. Выражение перед conversion helper: `((CRTdraw/32768*2−1)*random + wait) * (−1000)`. CRT draw выполняется и при random0. Для wait0.5/random0 математический срок — now+500; blanket-утверждение о противоположном знаке cooldown было бы ошибкой.

Закрыт conversion helper`[0x20084140,0x200841B5)`: x87 FISTP/коррекция, возвращаемые low/high слова. Это не динамическое доказательство всего FP/exception/overflow диапазона; нельзя заменять его `ceil(wait*1000)` или заявлять универсальную float эквивалентность. При wait<=0 activation ставит nextthink now+100/think9; ветка не равна мгновенному повторному trigger. Состояние25 имеет отдельную ветку, которую необходимо сохранить.

## Производственная граница и следующее изменение

Существующий `g_cod1_trigger_damage.inc` немедленно отправляет `trigger` с двумя payload values и ведёт отдельный ceil deadline. В оригинале сегментный bullet root сначала делает отдельный двухаргументный notify-like вызов, затем activation ставит одноаргументную запись общей очереди. Логический порядок двух damage arguments остаётся открытым. Опубликованная ранее формулировка о единственном `trigger(attacker,damage)` не является полным native контрактом.

`G_Cod1GscTestEntityEventWithPayload` при `gscTestBusy` останавливает Session; текущая VM payload delivery уже резервирует локальные значения/ready queues и отменяет endon до возобновления. Поэтому механически добавить FIFO перед прежним API или ослабить busy/ownership guard нельзя: нужны реальный producer и штатный current-VM consumer между waves, сохранение epoch/generation, count256 overflow и reentry. `g_cod1_rng_owner.inc` владеет GSC RNG; mounted-shot CRT state отдельное. Нельзя смешать их для нового trigger timer.

**B4C2 остаётся IN_PROGRESS. Следующий шаг — производственная реконструкция общей trigger activation queue с существующим GAME producer и current-frame consumer**, по сохранённому scheduler, с явной границей native notification во время busy VM. Сохранять one-receiver-per-wave, swap-remove, endon/wait readiness, partial resume, deletion/reuse и overflow. Не добавлять ещё один неиспользуемый helper или отдельный тестовый GAME. Timer/filter/world-source и полный magicbullet host интегрировать самостоятельными проверяемыми частями; неизвестный ENGINE coercion/двухаргументный notify не угадывать. Новая оригинальная дисассемблировка нужна только при конкретном незакрытом вопросе реализации.

## Проверки и пределы

[static-review.json](static-review.json): original/tool/source hashes, private output pins, шесть закрытых функций, три lookup/target набора, две float-константы, три think table entries; cache-independent overlap/RET/direct-branch/table/callsite assertions PASS. Исходный retail GAME SHA27930aa3…1577 сохранён. Полные оригинальные инструкции/байты/ресурсы не опубликованы. Unicorn в используемом Python отсутствует; новые зависимости/эмулятор не устанавливались, native execution не заявляется.

Выбран статический уровень: GAME/ABI/инструменты не менялись, поэтому production compile, прежние компоненты, игра и A/B не запускались. Сохраняется E0072 four-module build; нет gameplay, save/load, полного magicbullet или performance acceptance. Technical73/count9, due Training70–72 остаётся blocked неизменным E0071 до карты, last attempt69/passnull. Отсутствие нового GUI запуска не сбрасывает overdue приёмку и не блокирует независимый P1.
