# E0074 / итерация0072 — оригинальный контракт magicbullet

Принят ограниченный результат исследования: восстановлена оркестрация matching retail GAME `magicbullet`, а не сам обработчик порта. Производственный src-tree `1f24b412b4365fd91b48bc26db9966e15ab1f69e` не изменён. Родитель — `83a103fce1dcd03069128ee87f6eee79b2086cb7`. Одновременно уточнён регламент испытаний по указанию пользователя; административное уточнение отдельно не увеличивает счётчик разработки.

## Методика и проверка

Повторно использованы семь stock call witnesses, таблица и entry decode E0039 из [iteration-0037](../iteration-0037/original-native-boundary.md). Новый общий census, поиск той же таблицы и повторный decode уже принятого entry не проводились. Продолжение тела и непосредственно нужные GAME helpers исследованы установленным MSVC `dumpbin /disasm:nobytes /range:START,END` на локальном оригинальном `gamex86.dll`.

[static-review.json](static-review.json) содержит SHA/размер оригинала и инструмента, диапазоны и SHA исходных байтов десяти закрытых функций, адреса прямых вызовов, targeted descriptor/constants и hashes текущих исходников. Проверены совпадение сохранённого entry с бинарником, согласованность перекрытий, конечные RET, внутренние прямые переходы, выбранные callsites, три descriptor и шесть float-констант. Частичные завершающие строки dumpbin и соседние функции исключены. Это статическая проверка выбранных диапазонов и ручного register/stack вывода, не полная верификация CFG/всех путей и не исполнение оригинала. Raw disassembly, игровые строки и байты остаются приватными.

## Контракт вызова

- Закрытое тело: `[0x20032090,0x200321F6)`. Проверяется ровно три аргумента; затем weapon index, затем два vector-like обращения с индексами1 и2. Lookup/error по оружию предшествуют обоим векторам. ENGINE imports пока имеют inferred roles: их coercion и nonlocal error не восстановлены. После error-like вызова тело предполагает прекращение ошибочного исполнения; обычного возврата провайдера недостаточно.
- Из destination−start вычисляется нормализованное направление. Destination задаёт направление, а не конец трассировки: endpoint использует дальность8192. Нулевая длина оставляет нулевой вектор; явного отказа caller нет. Нормализация и оба vector fetch выполняются до type dispatch.
- Descriptor `weaponType` указывает offset`+0x70`: type0 выполняет выстрел, type1 вызывает error-like service, прочие возвращаются без shot effects. Существующий original-backed enum даёт labels bullet/grenade/projectile; blanket-отказ всех небаллистических типов не соответствует найденной ветке. Damage берётся из`+0x1C0`.
- Backend получает восемь C-аргументов: source number2046, entity pointer`0x202934F0`, start, вычисленный end, damage, recursion0, params,2046. Проверено `0x2012FA80 + 2046 * 712 == 0x202934F0`. Это world-source тракт; подстановка GSC self/player не обоснована.
- После backend caller создаёт событие`0x9F` в source position через`0x20046530`, затем записывает weapon index в byte`+3` возвращённой сущности. Конструктор уже выделяет/публикует сущность; реализация требует реального lifetime/generation контракта при callback, а не записи в потенциально переиспользованный slot. AddValue/result service в caller не обнаружен; указатель EAX нельзя выдавать за GSC result.

## Endpoint и случайные числа

`0x20048AC0` безусловно вызывает `0x2000DB80`, в том числе при spread`+0.0`. Последний делает две CRT-выборки через`0x20074D05`: состояние по context offset`+0x14`, recurrence `state*0x343FD+0x269EC3`, результат `(state>>16)&0x7FFF`. Это не GSC randomfloat с отдельным global и shift17. Ровно две выборки относятся к endpoint stage; activation/callback могут расходовать дополнительные. Поздний отказ не разрешает откатить уже потреблённые выборки.

Существующий `bg_cod1_turret_bullet.h` уже содержит original-aligned endpoint math с явным seed; повторять его законченный math-аудит не требуется. Его finite-domain контракт не даёт полномочий trace/damage/event или произвольного native host. Caller не инициализирует right/up scratch, которые читает original endpoint даже при zero spread. Поэтому finite математическая формула не доказывает raw-stack/NaN/signed-zero/x87 эквивалентность; воспроизводить неинициализированную C-память нельзя. Точная специализация zero spread требует отдельного обоснования при сохранении RNG и порядка операций.

## Общий bullet backend и триггеры

В `[0x20048BD0,0x2004930C)` установлены recursion cap12, native trace dispatcher command`0x3B` с mask`0x0280E031`, rifle flag descriptor`+0x2C0` и соответствующие mod1/2 / flags0/0x40. До impact/damage вызывается `0x20044170`; присутствуют actor/team/content ветки, события, рекурсивные продолжения и rifle penetration с уменьшением damage. Native damage вызывает `0x20018800` по адресу`0x200492B2`. First-hit-only bulletTrace/radiusDamage не реализует эту цепь.

Bullet-trigger root `[0x20044170,0x200442C2)` запрашивает segment bounds через dispatcher`0x44`, mask`0x400000`, capacity`0x800`; contact выполняется через`0x36`. Затем наблюдается push entity-like service, push integer-like damage, notify-like service с argc2 и вызов общего activation`0x20043EB0`. Логический порядок GSC notify args этим не установлен — нельзя объявлять текущие `[player,damage]` эквивалентными только по push order.

Activation `[0x20043EB0,0x20043FC8)` содержит threshold/state gates, filter`0x20043DD0`, callback`0x20043810`, source pointer storage и собственные timer/state branches. Положительная ветка wait/randomization использует CRT draw и запись `leveltime − converted duration`; другие ветки пишут leveltime+100/state9. Значения полей`+0x1A4/+0x1A8` пока не названы доказанно. Подстановка текущего положительного ceil(wait*1000) cooldown без дальнейшей реконструкции не разрешена.

## Решение для порта и следующий шаг

Прямой wrapper вокруг RTCW `Bullet_Fire_Extended` отклонён по различиям scaling/mask/AI/trigger/impact/penetration. Существующий carbine trigger helper требует живого player и отсекает native world-source; mounted MG host имеет другие ownership/trace domain guards. Их механическое расширение либо no-op создало бы ложную реализацию. Сохранены hashes семи относящихся исходников и конкретные пробелы в static-review; общий клиентский ABI не менялся.

**NGR-0117B4C1 DONE bounded; B4C остаётся IN_PROGRESS. Следующий B4C2:** исследовать только filter`0x20043DD0` и callback`0x20043810`, назначение state/timer полей и native world-source/notify staging; затем сформировать реальный общий server bullet/trigger lifecycle с существующим потребителем. Новые проверки должны покрывать этот механизм, а не расширять стенд без необходимости. Не повторять закрытые caller/endpoint/table/census диапазоны без изменённой зависимости. Это доступная внутренняя реконструкция, а не внешний блокер всего проекта.

Компиляция и компонентные suites не запускались: производственный код не менялся, проверялся конкретный static result. Сохранён E0072 four-module build; игровых запусков, новых performance A/B и полной Training приёмки нет. Итерация72/count8, полное окно70–72 остаётся due/blocked неизменным E0071 input до карты, last attempt69/passnull. Этот блокер не повторялся и не сбрасывал счётчик. E0048/GetFloat и pending postlink integration сохранены отдельно. Нет заявления о восстановленном magicbullet, полном прохождении или ускорении.
