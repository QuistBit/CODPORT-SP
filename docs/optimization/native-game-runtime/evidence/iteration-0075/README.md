# E0077 / итерация0075 — native event authority boundary

Parent `1047a02da557ab20157a94fc2ff7063653e42a5c`, production src-tree `54d5d0b447746e27f10a052ef4de7c02476625c8` неизменен. Принят диагностический результат и конкретный контракт следующего server-private изменения. Новый производственный notification API не добавлялся.

## Установленная причина

Проверен конкретный путь: VM `turret_invoke` → Session turret lease → GAME logical/physical clock wrapper → `TurretShotInvoke` → conditional real `G_Damage` → `GscTestCombatEvent`. В существующем busy combat entry разрешён только собственный Begin/End scope script blast. Поэтому источник для следующего этапа уже есть — допущенный R234 native shot; это не основание объявлять задачу BLOCKED отсутствием производителя. Фактический hit в игре этим чтением не наблюдался.

Controller phase6 string-notify и animation tick имеют другие authority/lifetime условия. Первый привязан к собственному actor step; второй требует отсутствия executing/advancing VM. Их receipt нельзя использовать как общий native-shot token. Сам `R232TurretLease` требует живой Task, что недостаточно после законной endon-отмены caller.

Нужное разделение уже существует в R204 delete transaction: скопированная map/operation lease и точная allocation validation продолжают native tail после отмены Task, сохраняя запрет для посторонних методов. Исследование зафиксировало12 точечных source boundaries; это не новый whole-program/campaign census. Оригинальные диапазоны E0074–75 и прежние scheduler эксперименты не повторялись.

## Реальная VM диагностика

[native-event-boundary.c](native-event-boundary.c) использует публичные parser/linker, настоящую R232 method binding и VM, с authored host callback. Это не GAME/G_Damage и не исполнение оригинального бинарника. Каждый сценарий выполнен на control и stack, в plain и ASan:16 cases /2native processes, результаты совпали.

| Сценарий | Наблюдение |
|---|---|
| Обычный typed SHOOT/VOID | current=1, host callback принят, следующий script effect9 выполнен |
| Public entity payload notify из этого native host | current=1 до вызова, затем штатный sticky `reentrant scheduler call`; script continuation не исполняется |
| Typed STOP_USE → OWNER_RELEASED | Собственный VM primitive публикует turretownerchange; endon отменяет caller, watcher получает7, effect99 отсутствует, активных потоков0 |
| Неправильный typed reply SHOOT/BOOL | Штатный invalid-reply отказ, script continuation не исполняется |

Host effect counter1 в ошибочных случаях — только авторский счётчик внутри диагностического callback. Он не подтверждает реальный урон. У errored VM остаётся Task record до `gsc_runtime_free`; это не новый игровой процесс/поток. Все Runtime/Program освобождены driver, native processes завершены, ASan сообщений нет. OWNER_RELEASED case имеет настоящий map certificate этой VM, но не GAME entity execution certificate. R204 certified-caller continuation здесь подтверждён исходниками, а не новым динамическим опытом.

[validation-summary.json](validation-summary.json) содержит compiler/linker/source/binary hashes, commands, results, source anchors и direct-child diagnostics. Первый link driver не имел standalone G_Printf sink; исправлен только собственный driver, production guards/handlers не менялись.

## Решение

Не ослаблять public Session/VM entry и не добавлять notify по одному признаку busy. Реализовать branded native-shot services по [конкретному контракту](NATIVE_EVENT_SCOPE.md), адаптируя механизм R204 к реальному R234 damage span. Обязательны фактические victim/attacker/ticket, map/time-root/Session identity, независимый срок операции после endon, настоящий payload scheduler и защита late failure/reuse. Не заменять immediate native delivery старой after-advance blast очередью без доказательства её временной семантики.

Следующий B4C2 — production patch этого private VM/Session/GAME protocol с реальным producer и consumer вместе; source-level схема готова, общий аудит и новый стенд не требуются. Damage/trigger — различные события; логический порядок двух native bullet-trigger args, world representation, timer/filter/full magicbullet и save queue остаются отдельно открытыми.

## Воспроизведение и приёмка

MSVC x86 developer terminal, из корня репозитория; output directory должен быть новым:

```powershell
New-Item -ItemType Directory build/native-game-runtime/repro-e77
cl /nologo /std:c11 /O2 /Gy /D_CRT_SECURE_NO_WARNINGS docs/optimization/native-game-runtime/evidence/iteration-0075/native-event-boundary.c src/game/cod1_gsc/gsc_fixture.c src/game/cod1_gsc/gsc_session.c src/game/cod1_gsc/gsc_native_imports.c /Fo:build/native-game-runtime/repro-e77/ /Fe:build/native-game-runtime/repro-e77/native-event-boundary.exe /link /OPT:REF /STACK:8388608
& build/native-game-runtime/repro-e77/native-event-boundary.exe
```

Для ASan использовать отдельный новый output, добавить `/fsanitize=address` и matching runtime DLL; точные принятые команды в summary. Steam/resources не нужны. Compiler/linker совпадают с pinned MSVC14.52 HostX86 reference.

GAME и остальные модули не пересобирались: production sources не менялись. E0076 GAME4009984B/SHAecfc570fdd911bf015b5e1cc3aa6edc7e637a42b9bbc06edf157073b7652d162 сверена и остаётся reference. Игра/A-B не запускались; нет native-combat/gameplay/full Training/performance grant. Technical75/count11, due70–72 остаётся BLOCKED неизменным E0071 input, lastfullattempt69/passnull. Новый диагностический guard refusal не является попыткой полной игровой регрессии.
