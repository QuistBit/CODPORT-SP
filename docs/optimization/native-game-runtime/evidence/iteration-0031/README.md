# E0033 — принят full actual GAME cold privacy-root proof

Итерация 0031, NGR-0117A DONE. Решение ACCEPTED_FULL_GAME_COLD_PRIVACY_ROOT_PROOF, общий NGR-0117 IN_PROGRESS, B TODO. Parent `4b649ac19d6c2be2db0ee2076ba4fb2479d5b8da`, production src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a` unchanged. [Решение](decision.json) · [Pre-native protocol](acceptance.md) · [Validation](validation-summary.json)

## Что проверено

Новый console main связан со всеми 60 actual production GAME objects в каждой из двух свежих GAME-only конфигураций. Настоящие bodies/globals/facade getters не извлекаются в scaffold и не заменяются stubs. Все 60 объектов являются link inputs; это не утверждение, что каждый object body или каждая private ветвь исполнилась. World/VM initialization, dllEntry, vmMain и загрузка ресурсов не вызываются. Cold static initialization сохраняет настоящие initializers, включая ненулевые constants/facades. [Source boundary](source-boundary.md) · [Harness/source audit](harness-source-audit.md)

Plain binary запущен в 4 свежих children, ASan — в одном. Каждый выполнил 47 cases:35 positive/12 negative, всего 235 executions. Для 7 protected facade/global extents проверены full/first/last/crossing overlaps и size0. Дополнительный GoalHost — восьмой read-only extent, классифицируется false как upstream-only объект. Это преднамеренно не полный GoalBuffers admission. Проверены separate stack/heap/static buffers и NULLsize0. Fabricated/nonzero-NULL/overflow spans не runtime-проверялись. Read-only invariants относятся только к declared inactive profile, 8 extents и external buffers, не ко всей памяти GAME. [Компоненты](components.json) · [ABI source pins](abi-source-audit.json)

Строгий protocol прошёл 1362 typed negatives, 14 actual input tamper/restored и 2 native CLI exit2 children. Numeric byte sizes взяты из actual public headers и закреплены source/ABI proof, не подобраны по runtime classification. Plain/ASan classifications/ABI/read-only flags совпадают; source/build-ID/config сравниваются с собственным manifest. [Protocol](protocol-checks.json) · [Independent final readback](independent-final-readback.json)

## Compilation и provenance

В plain production GAME flags сохраняют `/GL`, linker — `/LTCG`. ASan снимает оба и добавляет `/fsanitize=address`/debug flags. Test main в обеих конфигурациях без `/GL`. Console subsystem заменяет DLL, original exports из game.def сохраняются. Exact commands, headers и config changes retained.

Collector перепроверил 122 objects:120 GAME +2 main, 122 actual compiler Source/Includes records, 2740 context input records в 8 compilation groups и 1109 unique input identities. Compatibility headers захвачены после каждой группы до следующего overwrite и сопоставлены с оригинальной revision. Оба EXE и map сохранены с hashes; actual G_Cod1EntityStorageProtected map-symbol принадлежит g_cod1_entity_host.obj. Link/compiler binaries и explicit WinMm bytes pinned. Default CRT сохраняет compiler/linker/LIB context, без индивидуального byte-hash всех implicit libraries. [Manifest](input-manifest.json) · [Actual dependencies](actual-dependencies-01.json) · [Object inventory](object-inventory-01.json) · [Maps](link-maps-01.json)

Отдельный source census перепроверил 98 function bodies в 67 files: raw source hashes, LF UTF8 body hashes и принадлежность current normalized source. GStorage lexical closure 87, recursive source SCC 0. Это не runtime call trace или coverage. Прежняя GoalLease/registry цепочка уже была actual и не объявляется новым исследованием. [Census](source-census.json)

Сохранены 23 lossless process records и один superseded dev attempt. Первый collector-only Path API error исправлен и rerun прошёл, без изменения native code/build/results. Original assets и private resource contexts не нужны; commercial bytes отсутствуют. [Raw processes](raw-process-records-01.json) · [Build reports/manifests](raw-build-reports-01.json) · [Superseded](superseded-attempts-01.json) · [Collection attempts](collection-attempts.json)

CPU/wall/WS/pagefile записаны как bookkeeping целых functional processes. Performance experiment, warmed cost, per-query timing, ASan overhead estimate, speed claim и полный SV tick здесь не принимаются. Production source unchanged, нового four-module build/archive нет; E0029 build reference действует. [Метрики и ограничения](../../BENCHMARKS.md)

## Воспроизведение

Каждая CLI свежо компилирует все 60 GAME objects и main, сохраняет per-group snapshots, связывает EXE и выполняет заданное число children. Default `--repeats` равен 1, в принятом plain run задан 4, ASan 1. Нужны MSVC x86 и обычная Windows SDK среда; Main/PK3 не нужны. Использовать новые пустые output directories.

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
python -B tools/tests/run_actor_storage_closure_test.py --build-dir build/storage-proof-repeat/plain --repeats 4
python -B tools/tests/run_actor_storage_closure_test.py --build-dir build/storage-proof-repeat/asan --asan --repeats 1
```

Exact orchestrators и два новых tool sources retained в [orchestrator sources](orchestrator-sources-01.json). В raw records `zlib+base64` означает base64 decode → zlib decompress с проверкой bytes/SHA256. `ordered-chunks-zlib+base64` ссылается на chunk_files: прочитать части в порядке, records по ordinal/offset, распаковать каждый chunk, соединить и проверить общий размер/SHA. Chunk reassembly проверен collector; local многомегабайтные manifests/reports восстановимы без потери данных.

Следующий NGR-0117B — public initialization/import boundary map для actual warm provider и отдельный predeclared cost protocol. До него cold proof не разрешает check elision или повтор E0032. Automation ACTIVE каждые 30 мин; campaign/player/r236/full active tick отдельно. [State](../../STATE.md)
