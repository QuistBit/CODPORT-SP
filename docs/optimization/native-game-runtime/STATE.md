# Состояние автономной работы GAME

| Поле | Состояние на 2 декабря 2026 года |
|---|---|
| Рабочая копия | `C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime` |
| Рабочая ветка | `optimization/native-game-runtime` |
| Исходная ветка | `architecture/native-actor-runtime` |
| Base SHA | `be32540c857f6b099eade25f843065263eb19c6b` |
| Последний принятый коммит до итерации | `be32540c857f6b099eade25f843065263eb19c6b` |
| Итерация | `0001` |
| Этап | P0/P6, инфраструктура и исходная компонентная проверка |
| Текущая подзадача | Итерация 0001 принята по компонентным критериям, следующий этап NGR-0101 |
| Результат | PASS для шести suites и полной Windows x86 сборки |
| Производственные изменения | Исходники `src` совпадают с базой |
| Автоматизация | `codport-sp-game`, активна раз в час в этом чате |

Актуальную вершину и факт публикации определять по Git. Этот документ содержит предыдущий принятый SHA, поскольку сам входит в публикуемую итерацию. Начало каждого запуска и порядок публикации описаны в [регламенте](AUTOMATION.md).

**Завершённое**

- Подготовлена самостоятельная рабочая ветка и постоянный регламент P0–P6.
- Проверен процессный mutex `Global\CODPORT-SP-native-game-runtime` через `tools/automation/native_game_runtime_lock.py`. Подтверждены исключение второго владельца с кодом 75, явный release и освобождение после завершения процесса. [Данные проверки](evidence/iteration-0001/lock-check.json)
- Собраны `WolfSP.exe`, `qagamex86.dll`, `cgamex86.dll`, `uix86.dll` штатным MSVC x86. [Манифест сборки](evidence/iteration-0001/build-manifest.json)
- Выполнены шесть производственных компонентных suites через `tools/tests/run_native_game_runtime.py`. Получены 28 успешных child-run, четыре control, четыре stack и по четыре каждого из пяти остальных suites. Проверены CPU user/kernel, wall time и пиковая память процесса. [Результаты](evidence/iteration-0001/components.json) · [Журналы](evidence/iteration-0001/component-logs.json)
- Проверены четыре отказа CLI с кодом 2, включая `--rounds 0`, повторный suite, занятый build-каталог и существующий отчёт. Исходные результаты сохранены. [Данные проверки](evidence/iteration-0001/validation-checks.json)
- Прочитаны существующие архитектурные аудиты и архивные профили для выбора первого производственного replay.

**Незавершённое**

Следующий запуск проверяет совпадение локальной и опубликованной вершины `optimization/native-game-runtime`, затем продолжает NGR-0101. Компонентный baseline служит исходной проверкой действующего кода. Сопоставление control и stack на одной базе описывает существующие исполнители. Прирост новой производственной ревизии в этой итерации не измерялся.

Следующий точный шаг — подготовить replay производственной `r243_actor_float_game_query` из `src/game/gsc_host/g_cod1_actor_float.inc`. Зафиксировать исходные кадры, sentient/actor registries, входные запросы и последовательность callback. Проверить копирование около строки 160 и census query/validate около строки 183. Покрыть битовые результаты, порядок callback, HOLD при противнике без observation owner, удаление, повторное использование слота и смену map owner. После функционального baseline добавить счётчики работы и парные CPU/wall/memory замеры A/B и B/A. Статус задачи P1 — TODO с выполненными исходными зависимостями.

**Блокеры**

Полный campaign headless имеет статус BLOCKED. `dedicated` пропускает `CL_Init`, однако обычный campaign owner отклоняет dedicated, а штатное продолжение startup ожидает локального игрока. Существуют ограниченные graph и pose probes, чьи наблюдаемые границы уже обычной кампании. Оригинальные PK3 в проверенных Desktop и Downloads не найдены, игровое прохождение на этом VPS не выполнялось. [Границы интеграции и готовые точки входа](HANDOFF.md)

Git CLI имеет доступ к чтению, интерактивная авторизация push отключена. Для публикации доступен GitHub connector с `force:false`, `expected_sha`, проверкой идентичности дерева и последующим fetch и soft sync. Это доступный путь публикации собственной ветки. [Порядок публикации](AUTOMATION.md)

**Сборка и тесты**

| Проверка | Результат |
|---|---|
| Полная MSVC x86 сборка четырёх модулей | PASS |
| GSC compare | PASS, четыре повтора каждого исполнителя |
| GSC value | PASS, 17 kinds, exact int/float bits, отказы роста, transient atoms, live allocations 0 |
| GSC storage | PASS, 11 callback fences, output boundaries и atomic remap |
| GSC frame | PASS, четыре комбинации режимов |
| XAnim clock | PASS, differential steps, partial steps, события, пакеты, синхронизация и rollback |
| XAnim pose | PASS, 626 совпавших пакетов и декодированных поз, шесть атомарных отказов |
| Mutex и восстановление после завершения владельца | PASS |
| Полное игровое прохождение и полный SV тик на VPS | BLOCKED |
| R43–R57 ownership/frame/callback regression в новом driver | TODO |

Подробные измерения находятся в [BENCHMARKS.md](BENCHMARKS.md). Следующая итерация должна дополнить снимки исходников хешами либо сохранёнными копиями использованных untracked production headers до A/B.
