# E0012: original-resource regression в общем runner

Запускать из корня репозитория в MSVC x86 developer environment. Используются
существующие production C implementations и принятый E0010 witness, без GPU.
Каталоги сборки и отчёты должны быть новыми. Штатный набор без ресурсов:

```powershell
python tools/tests/run_native_game_runtime.py --build-dir build/regression-no-assets-repeat --rounds 1
```

Без `--main` default остаётся 13 suites. С `--main` запускаются 15, включая
`dobj-bone-witness` и `dobj-group-provider`. Явные `--suite` выбирают только
перечисленные компоненты. `--main` обозначает именно каталог Main с PK3.

```powershell
python tools/tests/run_native_game_runtime.py --main 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main' --build-dir build/regression-original-repeat --rounds 4
python tools/tests/verify_native_game_resource_manifest.py build/regression-original-repeat/report.json
```

Вторая команда обязательна перед публикационной приёмкой resource сборок:
центральный `passed` сам по себе не подтверждает сохранённые dependencies.
Verifier проверяет hash EXE, успешный compiler command с `/sourceDependencies`,
наличие/структуру JSON, соответствие Source C файлу и его hash, существование
и hashes всех includes. Он проверяет только compiler provenance; исходный
functional report status выводится отдельно. Результаты текущей обязательной
проверки находятся в [resource-dependency-checks.json](resource-dependency-checks.json),
полный compiler/input manifest — в [input-manifest.json](input-manifest.json).

Проверка integrity/markers при отключённых Python assertions:

```powershell
python -O tools/tests/run_native_game_runtime.py --main 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main' --suite dobj-bone-witness --suite dobj-group-provider --build-dir build/regression-original-optimized-repeat --rounds 1
```

Ожидаются явные Training witness и group markers из
[карты приёмки](resource-regression-boundaries.md), а не только exit 0.
Исходные witness, 8 model/parts и 84 clips сверяются с уже принятой E0010
metadata. Extracted bytes живут во временных private directories, вне retained
build, и удаляются при успехе и отказе. В отчёте сохраняются resource hashes,
receipt/helper hashes, commands, actual temporary cwd и cleanup outcome.
В retained build остаются EXE, source dependencies, generated source provenance
и stdout/stderr. Main/корень установки защищены от build/output записей.

Существующий bone EXE без exact `--witness` выполняет synthetic checks и может
вернуть 0. [marker-negative.py](marker-negative.py) воспроизводит эту опасность
на настоящем EXE, удаляя только аргумент на границе measure:

```powershell
python docs/optimization/native-game-runtime/evidence/iteration-0010/marker-negative.py --main 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main' --suite dobj-bone-witness --build-dir build/regression-marker-negative-repeat --rounds 1
```

Ожидаются exit 1, failed report с `Missing or mismatched genuine Training DObj
witness result`, native child exit 0, `acceptance.passed=false` и removed temp
inputs. Это отдельная проверка false-PASS/cleanup, не функциональный успешный run.
Остальные проверенные отказы и точные argv сохранены в
[protocol-checks.json](protocol-checks.json): missing/nonexistent/empty Main,
запрещённые build/output paths, valid ZIP с намеренно неправильными
некоммерческими bytes при `-O` и отсутствующий emitted dependency JSON.
Original installation не изменялась. Для corrupt ZIP использовались имена и
archives из `original-resources.json:model_parts_receipt`, все payload были
заменены строкой `INTENTIONALLY_WRONG_NONCOMMERCIAL_TEST_INPUT`.

[validation-summary.json](validation-summary.json) фиксирует 80 positive
functional native processes: 64 в 15 suites × 4 rounds, 14 в прежнем наборе
13 suites × 1 round (GSC compare запускает два backend), 2 resource processes
при `-O`. Отдельно выполнены два group `--names` prepare child. Восемь негативных
случаев прошли, шесть private directories фактически удалены. Сохранены 32
compiled binary records, 20 dependency manifests (6 resource) и 26 generator
manifests. [Raw logs](component-logs.json) сохраняют исходные bytes с SHA-256
(UTF-8 либо base64 для compiler encoding), коммерческих ресурсов в них нет.

CPU/wall/memory каждой C программы — диагностические длительности полного
functional child, включая initialization/checks. Это не A/B кандидата, native
handler throughput, полный активный тик либо новое численное соответствие
оригинальной кампании. CPU внешних Python supervisors из
[driver-processes.json](driver-processes.json) исключает их descendants и не
подменяет native CPU. C kernels/production не менялись; новые ASan запуски не
проводились, прежний E0010 original-group ASan остаётся отдельной проверкой.
Полная ENGINE/GAME сборка src-tree `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4`
сохраняет актуальность. Следующий ограниченный P1 шаг описан в
[next-face-resource-replay.md](next-face-resource-replay.md).
