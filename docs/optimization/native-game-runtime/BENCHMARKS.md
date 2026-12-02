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
