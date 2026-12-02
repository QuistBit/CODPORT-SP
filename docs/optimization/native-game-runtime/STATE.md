# Состояние автономной работы GAME

| Поле | Состояние на 2 декабря 2026 года |
|---|---|
| Рабочая копия | `C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime` |
| Рабочая ветка | `optimization/native-game-runtime` |
| Исходная ветка | `architecture/native-actor-runtime` |
| Base SHA | `be32540c857f6b099eade25f843065263eb19c6b` |
| Последний принятый коммит до итерации | `ca9622eb034d59bb01b851d7ce15d2bf01ce92e8` |
| Итерация | `0003` |
| Этап | P1/P6, производственный GETEYE replay |
| Текущая подзадача | Итерация 0003 завершена, следующий шаг NGR-0104 provider/ownership baseline |
| Результат | E0004 PASS, E0005 ACCEPTED по компонентным критериям и полной сборке |
| Производственные изменения | Принят private `ActorEyeMatrixOrigin` и вызов существующего TagMatrix в `g_cod1_actor_look_host.inc` |
| Автоматизация | `codport-sp-game`, активна каждые 30 минут в этом чате |

Актуальную вершину и факт публикации определять по Git. Этот документ содержит предыдущий принятый SHA, поскольку сам входит в публикуемую итерацию. Начало каждого запуска и порядок публикации описаны в [регламенте](AUTOMATION.md).

**Завершённое**

- Подготовлена самостоятельная рабочая ветка и постоянный регламент P0–P6.
- Проверен процессный mutex `Global\CODPORT-SP-native-game-runtime` через `tools/automation/native_game_runtime_lock.py`. Подтверждены исключение второго владельца с кодом 75, явный release и освобождение после завершения процесса. [Данные проверки](evidence/iteration-0001/lock-check.json)
- Собраны `WolfSP.exe`, `qagamex86.dll`, `cgamex86.dll`, `uix86.dll` штатным MSVC x86. [Манифест сборки](evidence/iteration-0001/build-manifest.json)
- Выполнены шесть производственных компонентных suites через `tools/tests/run_native_game_runtime.py`. Получены 28 успешных child-run, четыре control, четыре stack и по четыре каждого из пяти остальных suites. Проверены CPU user/kernel, wall time и пиковая память процесса. [Результаты](evidence/iteration-0001/components.json) · [Журналы](evidence/iteration-0001/component-logs.json)
- Проверены четыре отказа CLI с кодом 2, включая `--rounds 0`, повторный suite, занятый build-каталог и существующий отчёт. Исходные результаты сохранены. [Данные проверки](evidence/iteration-0001/validation-checks.json)
- Прочитаны существующие архитектурные аудиты и архивные профили для выбора первого производственного replay.
- Добавлен replay всей производственной `r243_actor_float_game_query` с фактическими layouts `g_local`, реестрами, lease, entity/math и census. ENGINE и внешние VM/Session authorities заданы явно помеченными host fixtures. Suite `actor-float-query` подключён к центральному driver. [Контроль](evidence/iteration-0002/components-control-verified.json) · [Кандидат](evidence/iteration-0002/components-candidate.json)
- Функциональные 357 cases прошли в четырёх раундах control и четырёх раундах candidate. Тихие бинарники отдельно прошли те же 357 cases, x86 ASan candidate прошёл 357 cases с пустым stderr. Счётчик незакрытых выделений равен нулю. [ASan](evidence/iteration-0002/asan.json) · [Журналы](evidence/iteration-0002/component-logs.json)
- Исторические `run_actor_owner_clock_test.py` и `run_cod1_game_frame_work_test.py` прошли. Проверены 280 clock transitions, 294 notes, 24 partial steps, десять callback/closure cases и 4096 dense edits, а также frame open/idempotence, resume, entity cursor, deferred tail и restart. [Данные регрессий](evidence/iteration-0002/historical-regressions.json)
- Создан replay `ActorEyeInvoke` в `actor_eye_query_test.c` и runner на реальных GAME records, Goal/Look/Eye helpers, трёх производственных World wrappers, `C1AT14_MatrixAngles` и двухкостном `C1DObjWorldTag`. Suite `actor-eye-query` подключён к центральному driver. Matrix providers, FS/resources/clocks и внешняя VM authority явно представлены fixtures. [Контроль](evidence/iteration-0003/components-control.json) · [Кандидат](evidence/iteration-0003/components-candidate.json)
- Control и candidate прошли по четыре раунда 834 cases, тихие бинарники отдельно прошли те же 834 cases. Candidate MSVC x86 ASan прошёл 834 cases с пустым stderr, retained allocations 0. [ASan](evidence/iteration-0003/asan.json) · [Журналы](evidence/iteration-0003/component-logs.json)
- Проверены три routes с битовым совпадением результатов и trace. Все 16 ячеек матрицы проверены на включённых границах ±1000000, next float за границей, NaN, sNaN и Inf, а также zero, shear, subnormal и signed zero. Девять FP cases на трёх routes подтвердили прежнюю очистку invalid sticky и точное сохранение остальных sticky bits, CW и MXCSR.

**Незавершённое**

Итерация 0002 опубликована в `ca9622eb034d59bb01b851d7ce15d2bf01ce92e8`. Её E0003 остаётся REJECTED с сохранёнными данными и patch. Итерация 0003 завершила E0004 и приняла E0005 по компонентным критериям и полной сборке четырёх модулей.

Кандидат E0005 добавляет private `ActorEyeMatrixOrigin` с integer gate всех 16 float magnitude bits не выше `0x49742400` и копированием translation из ячеек 12–14. `ActorEyeInvoke` использует существующий `ActorLookTagMatrix`. Все три маршрута сохраняют прежние providers и fences. EyeSnapshots, prepare, FP/range и финальные output guards сохраняются. Общие заголовки, ABI и клиентские области кандидатом не затрагиваются. [Патч](evidence/iteration-0003/candidate.patch) · [Опыт E0005](EXPERIMENTS.md)

Восемь пар A/B и B/A по 40000 queries для face, turret и unmounted завершены, всего 48 child-run и 1920000 queries. Медианы попарного CPU изменения составили −11,248736%, −5% и −9,015152%. Победы/равенства/проигрыши candidate по CPU составили 6/0/2, 6/1/1 и 6/1/1. Кандидат принят по функциональным, архитектурным и компонентным performance-критериям. Размер allocation EyeSnapshot остаётся 16504 байта. [Парные данные](evidence/iteration-0003/paired.json)

Полная сборка `WolfSP.exe`, `qagamex86.dll`, `cgamex86.dll` и `uix86.dll` завершилась PASS. Исходная точка сборки — принятый `ca9622eb034d59bb01b851d7ce15d2bf01ce92e8` с патчем E0005, src-tree — `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4`. Манифест сохраняет хеши четырёх бинарников и конфигурацию. После публикации подготавливается локальный архив GAME для передачи проверки. [Манифест сборки](evidence/iteration-0003/build-manifest.json)

Следующая готовая исследовательская задача — NGR-0104, полный GETEYE provider/ownership replay. Использовать текущую карту `ActorFaceTagCurrent`, `ActorFaceQueryBones` и `ActorGroupQueryBones`, существующие DObj bone/group fixtures и архив geteye, где из 1,201 мс на ownership приходится 0,844 мс. Потребуется производственный resource/provider chain baseline до более крупных изменений P3.

Replay установил важную границу. Если `current` становится false после последнего census validate, GAME может вернуть принятый результат. Производственные Session и VM повторно проверяют актуальность после provider и до публикации. В данном replay их обязанности представлены явно помеченными authority fixtures, полный Session/VM путь не исполнялся. Это ограничение сохраняется в приёмке. [Передача и исходные границы](HANDOFF.md)

**Блокеры**

Полный campaign headless имеет статус BLOCKED. `dedicated` пропускает `CL_Init`, однако обычный campaign owner отклоняет dedicated, а штатное продолжение startup ожидает локального игрока. Существуют ограниченные graph и pose probes, чьи наблюдаемые границы уже обычной кампании. Оригинальные PK3 в проверенных Desktop и Downloads не найдены, игровое прохождение на этом VPS не выполнялось. [Границы интеграции и готовые точки входа](HANDOFF.md)

Git CLI имеет доступ к чтению, интерактивная авторизация push отключена. Для публикации доступен GitHub connector с `force:false`, `expected_sha`, проверкой идентичности дерева и последующим fetch и soft sync. Это доступный путь публикации собственной ветки. [Порядок публикации](AUTOMATION.md)

**Сборка и тесты**

| Проверка | Результат |
|---|---|
| Полная MSVC x86 сборка четырёх модулей | PASS для принятого E0005, src-tree `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4` |
| GSC compare | PASS, четыре повтора каждого исполнителя |
| GSC value | PASS, 17 kinds, exact int/float bits, отказы роста, transient atoms, live allocations 0 |
| GSC storage | PASS, 11 callback fences, output boundaries и atomic remap |
| GSC frame | PASS, четыре комбинации режимов |
| XAnim clock | PASS, differential steps, partial steps, события, пакеты, синхронизация и rollback |
| XAnim pose | PASS, 626 совпавших пакетов и декодированных поз, шесть атомарных отказов |
| Mutex и восстановление после завершения владельца | PASS |
| Производственный float query и census | PASS, 357 cases в четырёх раундах каждого варианта |
| Тихие float query бинарники | PASS, 357 функциональных cases каждого варианта |
| x86 ASan float query candidate | PASS, 357 cases и пустой stderr |
| Actor owner clock и GAME frame work | PASS, существующие производственные regression suites |
| E0003 CPU/wall/memory A/B и B/A | Завершено, 48 child-run, 960000 queries, кандидат REJECTED |
| GETEYE control и candidate | PASS, 834 cases по четыре раунда каждого варианта |
| Тихие GETEYE бинарники и MSVC x86 ASan candidate | PASS, 834 cases, ASan stderr пустой |
| GETEYE matrix domain и caller FP | PASS, три routes, все 16 ячеек и девять FP cases |
| E0005 CPU/wall/memory A/B и B/A | PASS, 48 child-run и 1920000 queries, компонентный кандидат ACCEPTED |
| Полное игровое прохождение и полный SV тик на VPS | BLOCKED |
| Полное покрытие R43–R57 ownership/frame/callback | IN_PROGRESS, новый native replay и две исторические suites выполнены |

Подробные измерения находятся в [BENCHMARKS.md](BENCHMARKS.md). Provenance текущей итерации сохраняется в [input-manifest.json](evidence/iteration-0003/input-manifest.json). Matrix providers и FS/resource/clock authority в E0004 заданы fixtures, полный resource chain и SV тик остаются за границей этого replay. Итерация 0003 закрыта по компонентным и сборочным критериям, публикуемый SHA определяется по Git после отправки собственной ветки. Следующая производственная задача — NGR-0104 provider/ownership baseline.
