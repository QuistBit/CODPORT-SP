# Измерения нативной GAME

## Итерация 0001 — исходная компонентная серия

Дата 2 декабря 2026 года. VPS Windows Server 2025, KVM, 4 логических CPU, 8 ГиБ RAM. Гостевая модель процессора сообщает Common KVM processor. Host CPU, частота и вытеснение гипервизором не определены. Python 3.15.2 x64 управляет MSVC 14.52.37025 x86, Windows SDK 10.0.26100.0.

Производственные исходники соответствуют `be32540c857f6b099eade25f843065263eb19c6b`. Изменения `src` отсутствуют. Исходный SHA, SHA256 driver, tracked diff, непосредственных C-исходников и бинарников записаны в отчёте. Для будущего кандидата новые untracked production headers должны войти в фиксируемый snapshot или получить отдельный хеш до начала серии.

GSC control и stack — два существующих исполнителя одной исходной версии. Кандидат новой оптимизации в этой итерации не вводился. Порядок четырёх пар — control/stack, stack/control, control/stack, stack/control. Остальные компоненты повторены по четыре раза. Всего 28 выполнений после завершения всех компиляций. Во время серии собственные тяжёлые сборки не выполнялись.

| Компонент | Повторы | Медиана CPU, мс | Медиана wall, мс | Максимальный peak working set, МиБ |
|---|---:|---:|---:|---:|
| gsc-compare / control | 4 | 179.688 | 191.956 | 7.113 |
| gsc-compare / stack | 4 | 54.688 | 59.793 | 5.555 |
| gsc-value | 4 | 23.438 | 35.567 | 5.594 |
| gsc-storage | 4 | 15.625 | 28.868 | 5.297 |
| gsc-frame | 4 | 23.438 | 34.830 | 8.426 |
| xanim-clock | 4 | 78.125 | 90.553 | 5.633 |
| xanim-pose | 4 | 54.688 | 58.450 | 5.473 |

CPU — сумма user и kernel из GetProcessTimes прямого тестового процесса. Wall — интервал от создания процесса до wait. Включены инициализация теста и все его проверки. Peak working set относится к тому же процессу. Короткие CPU-выборки квантуются, поэтому для сравнения небольшого изменения нагрузку потребуется укрупнить. Compile CPU в JSON относится только к cl.exe и исключает его дочерние compiler/linker процессы. Полная CPU-стоимость сборки не измерена.

Все 28 выполнений завершились с кодом 0. Это исходная серия для стенда. Её значения не устанавливают ускорение новой ревизии, стоимость полного GAME тика или численное соответствие оригиналу.

## Воспроизведение

Из корня рабочей копии в MSVC x86 developer environment выполнить следующую команду с новым каталогом и новым именем отчёта.

```powershell
python tools/tests/run_native_game_runtime.py --build-dir build/native-game-runtime/iteration-0001-repeat --output build/native-game-runtime/iteration-0001-repeat/report.json --rounds 4
```

При запуске из обычного PowerShell можно использовать существующий импорт окружения сборщика.

```powershell
. ./tools/build_windows.ps1
Initialize-MsvcEnvironment
python tools/tests/run_native_game_runtime.py --build-dir build/native-game-runtime/iteration-0001-repeat --rounds 4
```

Метаданные Git читаются с восстановлением пустых injected config values в локальной копии env subprocess. Это компенсирует их потерю при импорте vcvars через PowerShell.

## Артефакты и границы

- [Выборки, команды, параметры компиляции и хеши компонентов](evidence/iteration-0001/components.json)
- [Архив stdout и stderr каждого шага](evidence/iteration-0001/component-logs.json)
- [Сборка четырёх модулей, SHA256 и конфигурация](evidence/iteration-0001/build-manifest.json)
- [Взаимное исключение и восстановление mutex](evidence/iteration-0001/lock-check.json)

Пути stdout/stderr в исходном отчёте отражают рабочую копию VPS. Публичный архив текстов сохраняется в component-logs.json. Поля с encoding=base64 сохраняют исходные байты вывода компилятора, когда UTF-8 неприменим.

Для полной baseline-сборки выполнялась команда `powershell.exe -NoProfile -ExecutionPolicy Bypass -File tools/build_windows.ps1 -Output build/native-game-runtime/iteration-0001/windows-x86`. Успешно собраны WolfSP.exe, qagamex86.dll, cgamex86.dll и uix86.dll. Сборка находится в локальном build-каталоге. Производственных изменений, требующих промежуточного релиза, в итерации нет. Коммерческие ресурсы не публиковались. Игровое прохождение и полный dedicated campaign не выполнялись.


## Итерация 0002 — float query и отклонённое обнуление snapshot

Производственный контроль соответствует `8c2ea859ea9e81c3e2bc09ca3ba0355c13fcd454`. Окружение VPS и MSVC x86 соответствует итерации 0001. Replay использует действительные layouts, float query, census, lease/entity helpers и VectorLengthSquared. VM/Session identity, завершённые player receipts, map/spawner services и course ownership задаются host fixtures. Состояния синтетические и воспроизводимые. Компонентный workload охватывает горячие запросы к неизменному валидному состоянию.

Контроль полностью обнуляет frame 30 864 байта. Кандидат пропускает 7 520 байт трёх массивов и обнуляет остальные 23 344 байта, сохраняя размер allocation и защитные проверки. Выполнены 8 чередующихся пар A/B и B/A для каждого количества записей, 20 000 запросов на child, всего 48 процессов и 960 000 запросов. Все компиляции завершены до временной серии. В timing-бинарниках выключены счётчики наблюдения и poison. Функциональные проверки отдельно используют poison 0xA5.

| Активные sentient | Медиана CPU контроля, с | Медиана CPU кандидата, с | Медиана попарного изменения CPU | Медиана wall контроля, с | Медиана wall кандидата, с |
|---|---:|---:|---:|---:|---:|
| 1 | 0.671875 | 0.695312 | +3.544% | 0.704654 | 0.717383 |
| 32 | 1.179688 | 1.203125 | +1.361% | 1.229471 | 1.219350 |
| 36 | 1.250000 | 1.234375 | -0.617% | 1.290739 | 1.305151 |

В каждой строке по восемь пар. Отдельные медианы control/candidate и медиана попарных процентов вычислены по своим выборкам. CPU и wall охватывают весь дочерний процесс, включая однократную подготовку fixture и цикл. Медианный peak working set одинаков и составляет 9 003 008 байт. Уменьшение обнулённых байтов frame составляет 24,365%. Устойчивого общего улучшения CPU по трём нагрузкам нет. Кандидат E0003 отклонён, производственный файл возвращён к принятому контролю. [Выборки и попарные изменения](evidence/iteration-0002/paired.json) · [Сохранённый патч](evidence/iteration-0002/candidate.patch)

На каждой стороне выполнены четыре функциональных прогона по 357 случаев, quiet-бинарники также прошли полный набор. Кандидат прошёл тот же набор под MSVC AddressSanitizer x86. Проверены float bits, порядок callback, реентерабельность, отказы выделения и capture, deletion/reuse/map changes, HOLD для противника без observation owner и активного противника в физическом слоте 35. Dormant slot 35 сохраняет прежний успешный результат. Оба исторических теста ownership clock и GAME frame work прошли. UBSan в этом окружении не запускался. [Контроль](evidence/iteration-0002/components-control-verified.json) · [Кандидат](evidence/iteration-0002/components-candidate.json) · [ASan](evidence/iteration-0002/asan.json) · [Исторические регрессии](evidence/iteration-0002/historical-regressions.json)

В отдельной count-серии один ENEMY query выполняет 1 allocation, 1 free, три явных memcpy на 7 520 байт и 6 Game fences. Struct assignments actor/entity добавляют 16 504 байта snapshot. В счётчики memcpy/memset входят явные операции float-query include. Внутренние операции census и другие callees в эти счётчики памяти не входят. Exact requested bytes обозначают длины запрошенных сравнений. Отказы могут прекращать сравнение раньше. [Счётчики трёх методов](evidence/iteration-0002/query-counts.json)

До принятого STATE сохранены hashes исходных файлов, generated includes и фактических compiler dependencies внутри рабочей копии. Внешние SDK headers идентифицируются версией SDK из конфигурации. Первоначальные source manifests различают контроль и опытный файл. После отклонения текущий production source соответствует контролю, generated candidate fragment и его hash сохранены в локальном build. [Входы компиляции и бинарные хеши](evidence/iteration-0002/input-manifest.json) · [Полные журналы](evidence/iteration-0002/component-logs.json)

Для воспроизведения в MSVC x86 environment собрать контроль и кандидат в разные новые каталоги. Для кандидата применить сохранённый патч к контролю только в собственной экспериментальной рабочей копии.

```powershell
python tools/tests/run_actor_float_query_test.py --build-dir build/float-control
python tools/tests/run_actor_float_query_test.py --build-dir build/float-control-time --timing
git apply docs/optimization/native-game-runtime/evidence/iteration-0002/candidate.patch
python tools/tests/run_actor_float_query_test.py --build-dir build/float-candidate
python tools/tests/run_actor_float_query_test.py --build-dir build/float-candidate-time --timing
git apply --reverse docs/optimization/native-game-runtime/evidence/iteration-0002/candidate.patch
python tools/tests/benchmark_actor_float_query.py --control build/float-control-time/actor-float-query.exe --candidate build/float-candidate-time/actor-float-query.exe --iterations 20000 --rounds 8 --output-dir build/float-paired
```

Регрессионный driver принимает `--suite actor-float-query`. Его существующие наборы и входные аргументы сохранены. Полная сборка production модулей из итерации 0001 соответствует текущим исходникам `src`, которые после опыта совпадают с принятой базой. Полное исполнение GAME тика и прохождение кампании в итерации 0002 не выполнялись.
