# E0027 — независимый финальный аудит

**PASS в границах эксперимента.** Production src-tree остаётся `f0c1edaf5900c40a11e7094f2b9f03e78fa92554`; изменений production нет. Reviewer использовал чтение retained artifacts и pure validators, native jobs не запускал.

Проверены 12 сборок: шесть primary final-v2 и шесть supplementary edges, с canonical/CPU-quiet/MSVC x86 ASan на каждой стороне. Хеши бинарников, manifests, final compiler fragments и 2484 compiler-input entries совпали. Actual Acquire после удаления прозрачного observer идентичен производственному body; существующие metadata helper/Retire/Notify consumers сохранены. Все 12 normalized→CRLF parent hash bridges и fixture reverse proofs замкнуты. Старый partial final-v1 не является приёмкой final-v2.

[Primary](components.json): все18 semantic/consumer/state dictionaries совпали в12 свежих процессах; дополнительно12 tiny children и12 CLI refusals прошли строгие checks. [Edges](edges.json): четыре случая совпали ещё в12 процессах. Подтверждены отдельные границы:

- Record MAX−1 успешно переходит в MAX; следующий Look отказывает без изменений. Действительный текущий Acquire сохраняет прежний успех.
- Native tree.revision MAX не получает metadata forwarding: Look может завершиться, последующий Acquire сохраняет контрольный отказ.
- Current возвращает0 на callback1/2: forwarding отсутствует, плотное и sparse состояния сохранены.
- Cold/stale/unchecked/identity/lease/false-closure/false-command и lifecycle cases сохраняют fallback либо отказ. Реальные отрицательные certificates не повышены до true. Callback publication меняет owner snapshot и блокирует forwarding.
- Pending NotifyDrain возвращает тот же результат, три Current + одно delivery, trace `CCDC` и тот же packet hash. Это проверка фактических NamedActive/Pending/NotifyDrain, не всего native frame/VM orchestration.

Counted N128 на1/32 owners подтвердил: один actual Acquire на операцию на обеих сторонах; control выполняет один import/2078 rows, warmed experiment — ноль imports и один forwarding. Explicit copy ledger —12491 calls/67680 B против23/17808 B. Дополнительные12468 control calls — шесть четырёхбайтовых Finite inspections на каждой valid row. Это interposed requests, не весь memory traffic и не CPU attribution. Heap snapshots3/17088 B, validation2078 и два Look Current сохранены.

[Калибровка](calibration.json) и retained pilot: N50000, четыре children, minimum CPU1,421875с. Formal сохранил тот же N:32 children/1600000 операций, восемь AB/BA пар каждой cell, без изменения workload. Независимо пересчитаны порядок, CPU user+kernel, paired ratios, wall и process peaks.

| Owners | Paired median CPU delta | Wins | Median CPU control→experiment, мкс/op |
|---|---:|---:|---:|
|1|−67,633229%|8/8|92,96875 →30,78125|
|32|−66,328089%|8/8|109,84375 →38,59375|

Дельта — медиана восьми парных ratios, не отношение двух сводных медиан. Minimum formal child CPU —1,34375с. Paired wall deltas —−68,026011%/−66,392278%. Максимальные working-set/pagefile peaks experiment для1 owner на4096 B выше control; для32 owners равны. Ни CPU, ни memory не выведены из counted timing.

Измеряется весь direct child:48 private resource inputs (ATR, пять clips и42 bank clips), setup/prime, Look→Acquire loop, request/checksum, полный final dense/sparse oracle и cleanup; PK3 extraction вне child. Control не вызывает экспериментальные capture/postvalidation; experiment оплачивает их и helper. Allocation addresses нормализованы только в объявленном cross-process digest; tree revision/serial/pose counters, row generations/edges и server/client clocks не нормализованы.

**Ограничение вывода:** это стоимость конкретного same-source вне-Core wrapper workload, а не принятое production ускорение или частота imports в gameplay. Descriptor privacy/lifetime будущего callsite, более широкие certificates, source broker/outer LookInvoke/VM/Session, controller/pose consumers, полный тик и campaign этим результатом не приняты. Record/tree MAX проверены раздельно, не объявлена полная Cartesian matrix всех повреждённых состояний. Production integration требует отдельного решения по [certificate boundaries](metadata-certificate-boundaries.md); глобальная policy существующих Face callers не изменена.
