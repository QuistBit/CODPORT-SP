# E0013: FACE resource entry на оригинальных моделях

Команды выполняются из корня репозитория в MSVC x86 environment. Каждый build
и output directory должен быть новым. Оригинальный Main остаётся ресурсным
входом; extracted witness/model/parts живут только во временном private cwd.

```powershell
python tools/tests/run_actor_face_resource_test.py --main 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main' --build-dir build/face-resource-repeat
python tools/tests/run_actor_face_resource_test.py --main 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main' --build-dir build/face-resource-quiet-repeat --timing
```

Оба запуска должны завершить 468 cases и tracked live 0. Центральная проверка
совместимости прежнего helper API:

```powershell
python tools/tests/run_native_game_runtime.py --main 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main' --build-dir build/face-resource-legacy-repeat --rounds 1
python tools/tests/verify_native_game_resource_manifest.py build/face-resource-legacy-repeat/report.json
```

В этой итерации canonical EXE выполнил четыре раунда, quiet один и x86 ASan
один. ASan собран тем же `build_command` с заменой `/O2` на `/Od` и вставкой
`/fsanitize=address /Zi` перед `/link`. Generated includes, точный compiler argv,
binary hashes и execution logs находятся в
[resource-components.json](resource-components.json),
[input-manifest.json](input-manifest.json) и [component-logs.json](component-logs.json).
Во всех instrumented functional runs учтены 4989 allocations и 4989 frees,
остаток 0; ASan stderr пустой.

Replay сохраняет actual Current/Fence, Read, Resource, Reset, C1AD14_Create и
outer cleanup. Controlled FS service читает восемь проверенных оригинальных
Foley model/parts через stdio; четыре descriptors дают 104 bones и TAG_EYE 77.
Readiness, clock/Session authority, operation capture/template copy — fixtures.
Sampler и полный public Matrix entry не исполняются. Direct owner/delete/slot
изменения названы fault injection: public runtime delete при busy запрещён.
Восемь типов faults проверены на всех 24 open/read/close boundaries и после
Create; warm callback 2 проверяет Reset после возврата cached pointer до Find.
После unwind есть valid retries. Проверены 15 resource allocation failure
sites, open/invalid-read failures, shared cache у 32 owner contexts.
[Точные границы](face-resource-boundaries.md)

Непарный baseline одной реализации, восемь повторений четырёх workloads:

```powershell
python tools/tests/benchmark_actor_face_resource.py --binary build/face-resource-quiet-repeat/actor-face-resource.exe --main 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main' --output-dir build/face-resource-baseline-repeat --warm-queries 200000 --cold-queries 400 --rounds 8
python tools/tests/benchmark_actor_face_resource.py --binary build/face-resource-repeat/actor-face-resource.exe --main 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main' --output-dir build/face-resource-counts-repeat --warm-queries 10 --cold-queries 10 --rounds 1 --counted
```

Чередуется forward/reverse порядок cells. Baseline содержит 32 процесса,
3206400 operations, minimum process CPU 1,4375 с. Медианы CPU мкс/operation:
warm 1 owner 9,1015625, warm 32 owners 7,734375; cold 1 owner 3847,65625,
cold 32 owners 3945,3125. CPU/wall/memory каждого процесса сохранены в
[baseline.json](baseline.json). Четыре calibration процесса с cold N2000
отделены от окончательной выборки. [Calibration](calibration.json)

Это whole-child стоимость, включая initialization, full call-template copy,
stdio FS, guards, Resource/cache/reset и final teardown. 32 contexts используют
одну composition и shared cache; разность cells не подтверждает линейное
масштабирование GAME. Warm measured interval не делает FS/Create, имеет один
call allocation, два Fence/четыре Current. Cold имеет 16 allocations включая
call, 8 open/read/close и 27 Fence/54 Current. Перед каждым cold query идёт
actual Reset. Последний teardown входит в CPU, но исключён из counters;
последние семь cache allocations сохраняются до него. [Counts](counts.json)

Heap tracking в benchmark выключен: его live 0 не является доказательством
отсутствия утечек. Functional tracking и ASan проверены отдельно. Quiet build
отключает observation counters; checksum/receipt и cache teardown остаются
обязательными. Стенд не заявляет стоимость полного TagMatrix/SV тика,
ускорение либо новое прохождение кампании.

Actual wrong bone-query EXE, который возвращает 0 без resource receipt, был
отклонён новым benchmark driver. Partial failed report/logs сохранены, private
inputs удалены. [Protocol](protocol-checks.json) · [Failed report](missing-receipt.json)
Всего удалены девять private directories, retained original resource bytes
отсутствуют. Provenance: 18 binary records, 12 compiler dependency manifests,
25 generator manifests и 83 raw log pairs.

Production `src` не менялся, полная сборка src-tree
`71dd23a5739b0fa92ab70769e419c9c3cc7c20d4` переиспользуется. Следующий отдельный
эксперимент может убрать только duplicate private composition copy при всех
прежних guards: [статическое доказательство и prospective gates](next-candidate.md).
Этот кандидат в E0013 не реализован и не измерен.
