# E0014: одна private FACE composition

Контроль — принятый `a772b2a9b52cb12f7312ecbed4e232227e6d510a`, его
canonical/quiet/ASan binary hashes и исходники закреплены в
[control-pin.json](control-pin.json) и исходном E0013 input manifest.
Кандидат меняет только private FACE call: вместо второй composition читает
неизменяемый `actorBefore.modelComposition`. Owned cache key, полный размер
сравнения, guards/Fence и lifetime сохраняются. [Review](composition-candidate-review.md)

Из корня репозитория в MSVC x86 environment, выбирая новые output directories:

```powershell
python tools/tests/run_actor_face_resource_test.py --main 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main' --build-dir build/face-composition-candidate-repeat
python tools/tests/run_actor_face_resource_test.py --main 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main' --build-dir build/face-composition-quiet-repeat --timing
python tools/tests/run_native_game_runtime.py --main 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main' --build-dir build/face-composition-regression-repeat --rounds 1
```

Кандидат прошёл 468 cases четыре canonical раунда, один quiet и один x86 ASan
(`/O2` заменён `/Od`, `/fsanitize=address /Zi` перед `/link`), stderr ASan пуст.
15 central suites дали 16 функциональных процессов. Exact argv, dependencies,
resource receipts и raw bytes logs сохранены в
[resource-components.json](resource-components.json),
[existing-components.json](existing-components.json),
[input-manifest.json](input-manifest.json), [component-logs.json](component-logs.json).

Для retained контрольного quiet EXE и вновь собранного кандидата:

```powershell
python tools/tests/compare_actor_face_resource.py --control build/native-game-runtime/iteration-0011/quiet/actor-face-resource.exe --candidate build/face-composition-quiet-repeat/actor-face-resource.exe --main 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main' --output-dir build/face-composition-paired-repeat --warm-queries 200000 --cold-queries 400 --pairs 8
```

Выполнены 8 A/B–B/A пар на warm/cold × 1/32 contexts: 64 процесса и 6412800
operations. Меняется порядок пар и cells, SHA входов/EXE и receipts фиксируются.
Bounds, binding, checksum, cache semantics, число allocations/Fence совпадают.
Call `sizeof`/requested allocation уменьшается 19736→17688, на 2048 bytes;
удалённый member сам имеет 2052 bytes, разность обусловлена alignment.
Все 484 functional operation frames дают 991232 bytes меньше запросов на
выделение: 162414045→161422813 при прежних 4989 allocations/frees.
Это размер объекта/запроса, не гарантированное изменение OS committed memory.
Отдельные counted N10 процессы: [counts.json](counts.json).

Решение **ARCHITECTURAL_ONLY**, строго по объявленным до результатов критериям.
Footprint, semantic/full-build и every-cell median regression ≤+3% прошли.
Warm aggregate median CPU −5,9114735%, wins 12/16; однако warm1 имеет только
5/8 wins вместо требуемых 6/8. Поэтому speed-claim gate не пройден и ускорение
не заявляется. [Полные пары](paired.json) · [Решение](decision.json)

Измеряется whole child: actual Resource/reset/cleanup/pre-post Fence и fixture
call-template copy/stdio FS. Меньший call меняет стоимость этой fixture copy.
32 owners используют одну composition/cache; полный public Matrix, sampler,
активный GAME тик и масштабирование кампании не подтверждены.

Полная сборка четырёх модулей:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File tools/build_windows.ps1 -Output build/face-composition-windows-repeat
python tools/tests/run_native_game_probe.py --runtime build/face-composition-windows-repeat/bin --game 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty' --output build/face-composition-graph-repeat --timeout 120
```

MSVC x86 WolfSP/GAME/CGAME/UI PASS. Actual GAME dependency includes совпали
с candidate primary file SHA. Production src-tree:
`5c53f3c6a396a7021f6cc498f72c7ba1f54f3ce1`. Binary/config hashes, `+set` и
manual gameplay gates — [build-manifest.json](build-manifest.json).
Graph smoke новой ENGINE/GAME завершился exit0: receipt1,199 nodes,2234 links,
BeginRefs20 и target2. Original continuation по-прежнему отказала в
`maps/_load:51`. HEAD source metadata probe отдельно обозначена как parent;
runtime candidate pinned к build manifest. [Graph receipt](graph-smoke.json)

Тестовый архив `CODPORT-SP-native-game-runtime-E0014-windows-x86.zip` создаётся
в outputs текущего чата после получения commit SHA; `SOURCE_SHA` и manifest
содержат его фактическое значение. В архиве четыре модуля, launch/profile и
metadata. Оригинальные ресурсы и soft_oal.dll не включены. Интеграция с
параллельной клиентской веткой, полноценная кампания, transitions/save-load,
scripted/source-pose/prone/jumper FACE и полный tick остаются игровыми gates.

Следующий приоритет основан на измеренном SETANIM hotspot:
[direct/compatibility TransactionCore replay](next-setanim.md). Уже реализованные
sparse direct и journal-only пути заново не реконструируются.
