# E0011: запуск production ENGINE/GAME без GPU

Исходный HEAD до итерации: `0d9776522aef0bc9b3c65344792e0e3ed02aef1c`.
Принятая сборка из итерации 0003 соответствует неизменённому production src-tree
`71dd23a5739b0fa92ab70769e419c9c3cc7c20d4`. Два необходимых binary SHA-256,
полный список PK3 SHA-256 и отдельные map/root/default entry hashes находятся в
[input-manifest.json](input-manifest.json). Сборка воспроизводится по
[build manifest](../iteration-0003/build-manifest.json). Новая компиляция C/C++
в этой итерации не требовалась: изменены только driver и документация/evidence.

Команды выполняются из корня репозитория. При автоматическом запуске сначала
удерживать общий mutex по [регламенту](../../AUTOMATION.md). `--output` должен
указывать на новый каталог вне оригинальной установки и bin. Не перезаписывать
каталог прежнего запуска.

```powershell
python tools/tests/run_native_game_probe.py --runtime build/native-game-runtime/iteration-0003/windows-x86/bin --game 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty' --output build/native-game-runtime/iteration-0009/reproduce --timeout 120
```

Driver использует hidden Windows startup, `dedicated=1`, native `vm_game=0`,
isolated `fs_basepath`/`fs_homepath` и read-only VFS ресурсный путь `fs_cdpath`.
Неизменённый `main/training_player.cfg` копируется только в isolated profile;
после него устанавливаются GraphStartup2, ClientStartup0 и `sv_fps=20`.
Полный список `+set`, generated config и рабочий каталог сохранены в
[graph-probe.json](graph-probe.json). Renderer/client init не требуются.
`wait 10` ограничивает command-buffer ожидание; это не десять серверных тиков.

Ожидаемый bounded результат: `GRAPH_PUBLISHED_CONTINUATION_REFUSED`, exit 0,
receipt 1, nodes 199, links 2234, BeginRefs 20; до continue target_status 2.
Продолжение stock root отказывает в `maps/_load::main` на line 51:
`state field/script receiver requires an entity or level`. Session не получает
started receipt, после continue нет действительного graph check. Это успешная
проверка pre-player publication и воспроизведённая граница дальнейшего старта.
Уменьшать проверки или создавать player для получения другого результата не следует.

Реальный watchdog проверен отдельно (ожидаются exit 1 и WATCHDOG_TERMINATED):

```powershell
python tools/tests/run_native_game_probe.py --runtime build/native-game-runtime/iteration-0003/windows-x86/bin --game 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty' --output build/native-game-runtime/iteration-0009/reproduce-watchdog --timeout 1
```

Driver завершает только собственный child и дожидается его выхода; process
query handle закрывается в finally. Остаточных WolfSP процессов после проверок
не обнаружено. Семь отрицательных/положительных protocol cases записаны в
[protocol-checks.json](protocol-checks.json): exit 0 и handled command сами по
себе не дают PASS, неполный log/nonzero exit/watchdog отвергаются, отсутствие
started без явного start failed классифицируется как unconfirmed.

[engine-logs.json](engine-logs.json) содержит сгенерированные console diagnostics
трёх запусков и watchdog. Первые два запуска относятся к exploratory версиям
driver; окончательный accepted-run и watchdog совпадают с опубликованным runner
SHA-256. Их timings не объединяются в performance sample.

Accepted whole-process CPU 76,46875 с, wall 78,2119586 с, peak working set
434081792 байта. Это загрузка ресурсов, подготовка и конструкторы, попытка
continue и shutdown. В конце `opened=0` в frame-smoothing receipt. Стоимость
активного полного тика, ускорение, traversal grant и прохождение кампании не
подтверждены. Botlib сообщает отсутствие RTCW AAS, spawn point 156 сообщает
native placement unavailable; эти diagnostics сохранены, причинная связь с
конкретным GSC отказом не заявляется. Отдельная pose route заблокирована
отсутствующим authored diagnostic `r236_turret_pose_probe.gsc`.

Оригинальные PK3/BSP/GSC и извлечённые коммерческие ресурсы не включены в evidence.
