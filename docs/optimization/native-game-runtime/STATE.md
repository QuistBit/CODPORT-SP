# Состояние автономной работы GAME

| Поле | Состояние на 2 декабря 2026 года |
|---|---|
| Рабочая копия | `C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime` |
| Рабочая ветка | `optimization/native-game-runtime` |
| Исходная ветка | `architecture/native-actor-runtime` |
| Base SHA | `be32540c857f6b099eade25f843065263eb19c6b` |
| Последний принятый коммит до итерации | `8c2ea859ea9e81c3e2bc09ca3ba0355c13fcd454` |
| Итерация | `0002` |
| Этап | P1/P6, производственный replay float query |
| Текущая подзадача | Итерация 0002 завершена, следующий шаг NGR-0103 GETEYE replay |
| Результат | Replay и regression/measurement-инфраструктура приняты, E0003 REJECTED |
| Производственные изменения | Кандидат восстановлен к HEAD `8c2ea85`, исходники `src` совпадают с принятой базой |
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

**Незавершённое**

Функциональный replay NGR-0101 завершён. Итерация 0002 принимает производственный replay, regression и measurement-инфраструктуру, а также расписание каждые 30 минут. Подход E0003, исключающий повторное обнуление 7520 байт в frame 30864 байта, отклонён после 48 парно упорядоченных child-run и 960000 queries. Медианы попарного изменения CPU на 1, 32 и 36 активных строках составили +3,543743%, +1,361111% и −0,617284%. Устойчивый общий выигрыш отсутствует. Производственный файл восстановлен к принятому HEAD, patch сохранён. Последняя полная сборка итерации 0001 остаётся актуальной для производственных исходников. [Результаты E0003](evidence/iteration-0002/paired.json) · [Отклонённый патч](evidence/iteration-0002/candidate.patch)

Следующий точный шаг — NGR-0103, GETEYE. Продолжить существующую карту вызовов `ActorEyeInvoke` в `src/game/gsc_host/g_cod1_actor_look_host.inc` и пути `ActorFaceTagCurrent`, `ActorFaceQueryBones`, `G_Cod1ActorFaceTagMatrix/World` в `g_cod1_actor_face_tags.inc`. Использовать архивный профиль, где geteye занимает 1,201 мс на выборочный инструментированный тик. Подготовить производственный replay с синтетическими валидными позами на существующих XAnim/DObj fixtures. Проверить owner и reentry boundaries с прежним отказом при отсутствии доступной позы, затем измерить allocations, copies и provider resolution. Bind-eye fallback исключён требованиями сохранения поведения. [Следующий опыт E0004](EXPERIMENTS.md)

Replay установил важную границу. Если `current` становится false после последнего census validate, GAME может вернуть принятый результат. Производственные Session и VM повторно проверяют актуальность после provider и до публикации. В данном replay их обязанности представлены явно помеченными authority fixtures, полный Session/VM путь не исполнялся. Это ограничение сохраняется в приёмке. [Передача и исходные границы](HANDOFF.md)

**Блокеры**

Полный campaign headless имеет статус BLOCKED. `dedicated` пропускает `CL_Init`, однако обычный campaign owner отклоняет dedicated, а штатное продолжение startup ожидает локального игрока. Существуют ограниченные graph и pose probes, чьи наблюдаемые границы уже обычной кампании. Оригинальные PK3 в проверенных Desktop и Downloads не найдены, игровое прохождение на этом VPS не выполнялось. [Границы интеграции и готовые точки входа](HANDOFF.md)

Git CLI имеет доступ к чтению, интерактивная авторизация push отключена. Для публикации доступен GitHub connector с `force:false`, `expected_sha`, проверкой идентичности дерева и последующим fetch и soft sync. Это доступный путь публикации собственной ветки. [Порядок публикации](AUTOMATION.md)

**Сборка и тесты**

| Проверка | Результат |
|---|---|
| Полная MSVC x86 сборка четырёх модулей | PASS для принятого production, исходники после отказа E0003 совпадают с итерацией 0001 |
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
| Полное игровое прохождение и полный SV тик на VPS | BLOCKED |
| Полное покрытие R43–R57 ownership/frame/callback | IN_PROGRESS, новый native replay и две исторические suites выполнены |

Подробные измерения находятся в [BENCHMARKS.md](BENCHMARKS.md). Provenance исходников и заголовков, generated fragments, бинарников, команд и конфигурации сохраняется в [input-manifest.json](evidence/iteration-0002/input-manifest.json). Итерация 0002 закрыта по проверенным компонентным критериям. Публикуемый SHA определяется по Git после завершения отправки собственной ветки. Повтор E0003 допускается только при новых данных.
