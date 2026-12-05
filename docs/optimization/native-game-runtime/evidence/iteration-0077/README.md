# E0079 / итерация0077 — native world-source identity

Принята ограниченная production часть B4C2: native GAME теперь сохраняет различие map-owned WORLD, allocated ENTITY и фактического NONE/null source. Parent `46f2bd968006430c25fc55850e94ad40acaaa4ec`, base `be32540c857f6b099eade25f843065263eb19c6b`; src-tree `730f35a0cce5e837a270740c46b93f67ce4e0d9e`. Это не восстановленный VM world value или magicbullet.

## Основание и реализация

Сохранённый E0074 устанавливает world-source2046/backend pointer для оригинального magicbullet. В порте `SP_worldspawn` создаёт reserved object с s.number/classname, без allocation birth/inuse/generation; `G_Damage` перед CombatCapture канонизирует null attacker в адрес native world. Прежний capture сводил этот объект и настоящий null к одному undefined payload. Эти source anchors закреплены в summary; новая оригинальная дисассемблировка не требовалась.

Восемь production файлов:

- Private `cod1DamageSource_t` и actual entity-host implementation: WORLD хранит только map epoch, ENTITY — точную allocation ref, NONE — нулевую identity. WORLD не выдаётся за выделенную сущность, не получает фиктивную generation и не зависит от level.num_entities/inuse reserved object.
- В существующем mode43/nativeThreads `GscCombatEventTicket` сохраняет typed source при настоящем CombatCapture. Более ранние конструкторы сохраняют прежний путь. Capture/dispatch выделены в два private includes без замены GAME; их фактические тела используются компонентом.
- Idle combat publication и действующая deferred blast queue проверяют captured source. Очередь сохраняет WORLD epoch после удаления borrowed engine addresses. Устаревший источник отклоняет событие, но native victim continuation safety остаётся отдельной проверкой owner allocation.
- Existing native-shot exact-ticket scope E0078 и unrelated busy/Session guards не расширялись. Source validation не даёт нового допуска в busy VM. Selected queue использует один pure allocation proof на границе; legacy projection не повторяет тот же check без intervening callback. Проверки через foreign callbacks сохраняются.

**Граница:** внешняя VM по-прежнему получает прежний undefined для WORLD/NONE. Внутреннее различие сохранено для настоящего потребителя; не добавлен неиспользуемый API. Полноценное script world value требует узкого ENGINE object-type контракта. Новый tag/EntityRef с придуманной generation либо расширение player-only trigger без timer/filter/notify доказательств отклонены. World-source first part завершена только в native combat/queue; полный bullet/trigger тракт открыт.

## Проверки

| Проверка | Результат |
|---|---|
| Actual source/capture/queue/dispatcher includes |26 cases plain +26 ASan PASS: unallocated world/no allocation callback, null≠world, epoch/ready/spawn/restart/class/number invalidation, entity reuse, output-on-refusal, legacy selection, real dispatcher busy refusal, idle revalidation after callback, queue capture/end/flush and owner-safe late refusal |
| E0078 actual GAME binding include | Plain/ASan rebuilt after private ticket layout change PASS; exact ticket/nested/preflight/end/native tail guards retained |
| VM/Session suites | E0078 results reused: their244/120 compiled source closure files are byte-identical; changed GAME ticket/header is outside these include sets |
| Production modules | Final ENGINE/GAME/CGAME/UI Windows x86 PASS;3affected TU dependencies;7source snapshots byte-identical,1differs only by removed empty EOF line |
| DLL exports | GAME E0078/E0079 exports remain dllEntry/vmMain; это не новая retail ABI приёмка |

Всего4 принятых native runs, не четыре игровые сессии. Source/adapter stdout plain/ASan совпадают, stderr пустой. Whole GAME не ASan. GAME2090 inherited warnings/2070C4102, новых warnings в source/capture/events files нет.

Первый стандартный build прошёл до consolidation одного pure source check в blast include. После review source/queue/dispatcher suite и весь стандартный build повторены на финальном src-tree. Native-shot component не включает изменённый blast файл; его успешный результат после layout change переиспользован. Only-diff/reuse proof в summary. Первые source runs не считаются результатом финальной queue версии. Частный validation wrapper сначала отфильтровал steps по совпадению имени каталога; исправлен фильтр basename, production не затрагивался.

Компоненты достаточны для этой части native identity; реальная G_Damage/world/Session инициализация остаётся отдельной интеграционной границей. Игра и original/port comparison не запускались: нет новой неизвестной игровой семантики для сохранения identity, unchanged E0071 input до карты не повторяется. Full Training70–72 остаётся overdue/BLOCKED, attempt69/passnull; technical77/count13. E0048/GetFloat/postlink unchanged.

## Воспроизведение и сборка

В MSVC HostX86/x86 developer terminal из корня:

```text
cl /nologo /std:c11 /O2 /Gy /D_CRT_SECURE_NO_WARNINGS tools/tests/native_damage_source_test.c /Fe:damage-source.exe /link /OPT:REF /INCREMENTAL:NO /STACK:8388608
damage-source.exe
cl /nologo /std:c11 /O2 /Gy /D_CRT_SECURE_NO_WARNINGS tools/tests/native_turret_game_test.c /Fe:native-shot-game.exe
native-shot-game.exe
python tools/build_windows.py --output build/native-game-runtime/repro-e79-windows-x86
```

Для ASan добавить `/fsanitize=address` и matching `clang_rt.asan_dynamic-i386.dll`. Pinned commands/toolchain/CPU/wall/peak-memory/source/dependency/module hashes в [validation-summary.json](validation-summary.json). Это функциональная диагностика процессов, не A/B/ускорение/full SV tick.

Финальные бинарники: `build/native-game-runtime/iteration-0077/final/windows-x86/bin/`. GAME `4026880B`, SHA256 `4054c37e5bb71f1a9dd950fd4840a169c126c76f088b8464329cb44979008bbc`. Нового release ZIP для незавершённого этапа нет. Existing profile delta: `+set g_cod1GscTest 1 +set g_cod1GscEntityTest 43 +set g_cod1GscNativeThreads 1 +set sv_fps 20`; не полный startup CFG/обход прежних blockers. Нужна будущая адресная проверка настоящего world/environment damage и queue retirement/native tail в этом профиле, затем пакетная Training→us_intro после конкретного input fix.

Original GSC/resources, master, Pathfinder, client/renderer и20Гц не менялись. Source tag — внутреннее представление порта, не заявленный retail layout. Save/load, full campaign, VM world argument semantics, two-arg bullet trigger, timer/filter/penetration и полный magicbullet не приняты. [Private interface](SERVER_INTERFACE.md).

Следующий конкретный шаг: B4C2V: по saved E0074 entity-like push в bullet-trigger root 0x20044170 пройти только соответствующий GAME wrapper/dispatcher slot до matching ENGINE implementation. Установить представление world2046 как VM entity/object и его map lifetime/порядок payload arguments. Не угадывать новый V_WORLD tag, не повторять closed caller/backend/filter/census или GetFloat audit. После конкретного контракта реализовать VM/consumer часть вместе; native source identity E0079 уже готова.

Форматирование после проверок: удалена ровно одна пустая EOF строка в combat_events include, после последней функции. Compiled production src-tree `c9ad4644b5dcbddbccf9c83517ad0c9cd2a31192`, финальный source-tree `730f35a0cce5e837a270740c46b93f67ce4e0d9e`; byte-delta proof в summary. C/preprocessor tokens и значения source-location macros не изменились; повтор сборки/испытаний для этой правки не выполнялся. Это единственное отличие финальных исходников от compiled snapshots.
