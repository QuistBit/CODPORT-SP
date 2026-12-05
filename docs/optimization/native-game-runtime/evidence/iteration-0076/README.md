# E0078 / итерация0076 — native-shot event scope

Принята компонентно проверенная production часть P1/B4C2. Parent `d2f66a06af79fc2f5207ad3ce1d6455af4326eb1`; base `be32540c857f6b099eade25f843065263eb19c6b`; src-tree `502c03e5288aa767181f8ac542e7b5e78df501e5`. Собственная ветка `optimization/native-game-runtime`, принятая вершина определяется Git.

## Причина и изменение

E0077 установил существующий producer `TurretShotInvoke → G_Damage` и запрет публичного scheduler/Session reentry. Реализован server-private VM → Session → GAME transport без изменения GscTurretHost/client ABI. Выбор включён только в существующем mode43/nativeThreads; старые конструкторы и остальные методы сохраняют прежний путь.

VM удерживает Task container/serial, Runtime/Program/time-root/frame/clock и копии map/caller certificates. Живой caller проходит прежнюю entity certificate validation. Только фактический endon_cancel primitive помечает собственную отмену, после которой операция использует map lifetime и независимые allocation checks. Статус DEAD после произвольного callback не создаёт разрешения. Невозобновляемый nonce не раскрывает адрес borrowed scope и отвергает сохранённые callbacks после возврата/в следующей операции.

Session сохраняет identity/runtime/logical clock/typed host/request; GAME сохраняет Session/id/map/physical time и неизменяемые services/request. HitBegin выполняется до дополнительного R234 final preflight. HitArm является чистым шагом непосредственно перед commit/G_Damage. Первый CombatCapture привязывает точный адрес ticket до чужих callbacks. Вложенный другой damage не заимствует scope. Только его реальные damage/death hooks передают committed take в private payload_deliver, не запускающий готовые потоки внутри native callback. Порядок C-tail/shot event сохранён; native continuation safety отделена от принятия события.

Повторная доставка, неправильные kind/order/reply, mutation, map/slot retirement и public reentry отвергаются. Уже совершённый C-эффект не откатывается. End закрывает scope; cleanup может завершиться после законного удаления victim, но дальнейший emit требует обе исходные allocations. Actor hits/world source/penetration не расширялись. Новая структура не является retail VM ABI или завершённым magicbullet.

## Достаточная проверка

Изменены private layouts, notify/end-on lifetime и production producer: выбраны компоненты обоих интерпретаторов, ASan и полная компиляция consumers. Дополнительная игровая граница сохранена pending; неизменный E0071 input blocker не воспроизводился.

| Проверка | Реальный результат |
|---|---|
| VM + actual Session transport | 14 modes × direct/Session × control/stack × plain/ASan =112 cases PASS |
| Caller certificate | Действующий entity certificate установлен fixture напрямую; до и после host используются настоящие VM validators. Это не genuine GAME bootstrap |
| Native lifetime | damage→death, own endon + два surviving waiters/no caller continuation; произвольная retirement во время waiter validation не принимается за own endon |
| Refusal/lifetime | Victim/attacker stale, map retired, public reentry, wrong reply, zero/no hit, duplicate/invalid event, request mutation, late committed failure, unfinished hit; expired/forged/retained nonce и overlapping service output PASS |
| GAME adapter | Actual production include с authored services/entities: ticket address, nested damage, prepare/arm/end, service/request mutation и owner-safe late refusal, plain/ASan PASS |
| E0077 baseline |16 cases plain/ASan PASS: старый public reentry/OWNER_RELEASED/invalid reply |
| Existing GSC compare | Control и stack plain/ASan PASS, включая E0076 rearm/end-on queue |
| Production modules | ENGINE/GAME/CGAME/UI Windows x86 PASS; compiled dependencies всех четырёх затронутых TU и13 source snapshots сверены |

Всего10 принятых native runs. Для native/GAME/baseline outputs plain/ASan побайтово совпадают. Whole GAME не ASan. GAME2090 warnings (включая прежние2070 C4102), в четырёх новых private файлах warnings нет. Initial authored test corrections: отсутствовавшие fog callback/Session typedef исправлены в тестах; защитные production guards не ослаблялись. Code review заменил вывод own-endon по status на наблюдение фактического cancellation primitive.

Все команды/CPU/wall/peak-memory/toolchain/source/module hashes в [validation-summary.json](validation-summary.json). Это функциональная диагностика, не A/B/ускорение/полный SV tick. Не измерялись software FPS или original parity.

## Воспроизведение

В MSVC HostX86/x86 terminal, из корня репозитория (вывод перенаправить в собственный build directory):

```text
cl /nologo /std:c11 /O2 /Gy /D_CRT_SECURE_NO_WARNINGS tools/tests/native_turret_events_test.c tools/tests/native_turret_session_bridge_test.c src/game/cod1_gsc/gsc_native_imports.c /Fe:native-shot.exe /link /OPT:REF /INCREMENTAL:NO /STACK:8388608
native-shot.exe
cl /nologo /std:c11 /O2 /Gy /D_CRT_SECURE_NO_WARNINGS tools/tests/native_turret_game_test.c /Fe:native-shot-game.exe
native-shot-game.exe
python tools/tests/run_gsc_stack_compare.py --rounds 1
python tools/build_windows.py --output build/native-game-runtime/repro-e78-windows-x86
```

Для ASan добавить `/fsanitize=address` и matching `clang_rt.asan_dynamic-i386.dll`. Полные baseline/compare commands сохранены в summary. Бинарники текущего прогона: `build/native-game-runtime/iteration-0076/accepted/windows-x86/bin/`. GAME `4025344B`, SHA256 `b89a002b8f0f96a1092a6c9190884e3a2d3527bfd2952a40ad94186e359ba34d`. Новый релиз ZIP для незавершённого интеграционного этапа не создавался.

Delta уже существующего selected profile: `+set g_cod1GscTest 1 +set g_cod1GscEntityTest 43 +set g_cod1GscNativeThreads 1 +set sv_fps 20`. Это не полный startup CFG и не обход resource/link blockers. Адресная будущая игра: настоящий nonactor/player hit и lethal hit, caller endon, surviving damage/death waiters и единственный shot event; продолжение native tail/Session и отсутствие ложной busy ошибки. Потом пакетная ordinary Training→us_intro после конкретного E0071 input fix. Не заменять address/game acceptance компонентным PASS.

## Не принятые границы и далее

GAME adapter component не исполняет настоящую ballistics/G_Damage; реальная Session инициализация fixture не выполняется. Полное Training/save-load/кампания/визуальная и численная original equivalence не приняты. Общий busy guard сохраняется для unrelated producers, no blanket native authority. Новые shared/client interfaces, GSC, master, Pathfinder, renderer,20Гц не менялись. Коммерческие ресурсы не читались/не публиковались.

Technical76/count12. Overdue window70–72 остаётся BLOCKED E0071, attempt69/passnull; E0048/GetFloat/postlink unchanged. Новое native lifetime изменение добавлено к накопленному integration batch, cadence не сброшена.

Следующий конкретный шаг: B4C2: отделить map-owned reserved world source от allocated entity refs на настоящей bullet/trigger границе, используя уже сохранённые E0074–75 доказательства. Реализовать вместе с конкретным потребителем; не создавать неиспользуемый API/фиктивную allocation и не повторять общий audit. До full magicbullet сохранять отдельными timer/filter/two-arg trigger/save/penetration gaps.
