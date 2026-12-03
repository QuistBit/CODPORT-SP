# E0034 — принят actual pre-ready entity lifecycle proof

Итерация 0032, NGR-0117B1 DONE. Решение ACCEPTED_PUBLIC_PRE_READY_ENTITY_LIFECYCLE_PROOF, overall NGR-0117/B IN_PROGRESS, B2 TODO. Parent `4a474499019ac548309ae6dfe01a0556d9a74abe`, unchanged production src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a`. [Решение](decision.json) · [Pre-native protocol](acceptance.md) · [Validation](validation-summary.json)

## Runtime scope

Настоящие public MapBegin/MapReady refusal/MapEnd, G_Spawn/G_InitGentity/G_FreeEntity, Capture/SameAllocation и source owner fences исполняются на actual GAME code. Единственный прямой fixture — один раз три GAME-owned assignments из G_InitGame prefix: `level.gentities`, `level.clients`, `level.num_entities=MAX_CLIENTS`. Это не ENGINE-owned input или полная initialization. Main не пишет private Actor/Generic/map data, cvars/mapflag и entity fields; arrays/count сохраняются через lifecycle transitions, entity fields создаёт actual API. [Source boundary](source-boundary.md) · [Harness/source audit](harness-source-audit.md)

Четыре plain и один ASan процесс прошли по 18 cases, всего 90 исполнений. На child: 3 epochs, 5 Spawn, 7 Free/Unlink, 2 Locate. Проверены pre-ready identity, реальные free/reuse generation changes, copied-ref refusals и injected reentry guards. Outer Free сохраняет replacement allocation после inner Free→Spawn. Отдельно проверены stale identity после MapEnd и завершение cleanup через actual API. Все test entities освобождены, final public epoch 0. Это не whole GAME byte reset.

Фактические MAX_CLIENTS 128/MAX_GENTITIES 1024 и strides entity 3128 / client 2248 / ref 16 / lease 40 подтверждены source/typed-C witness и actual producer callback, не ручным client layout расчётом. Map profile остаётся false, RNG LEGACY 0, ActorReserve отказал, warm animation не запускалась. [Компоненты](components.json) · [Source map/prerequisites](source-census.json)

## ENGINE adapter

Actual dllEntry устанавливает callback. Допущены только source-validated LocateGameData registration с проверкой pointers/count/strides и UnlinkEntity no-op для уже unlinked entity при empty spatial/worldsector. Unknown traps fatal, не возвращают фиктивный успех. Actual GAME 609A header использует g_public 541A, Locate 17 / Unlink 33 совпадают с default enum, x86 argument contract зафиксирован. Это ограниченный adapter, не реальный ENGINE init/spatial scene.

Reentry innerFree→Spawn и MapEnd — намеренные fault injections на import boundary, не утверждение, что нормальный ENGINE так вызывает GAME. Используются actual APIs и source fences, без generation/raw counter writes. [Source/audit](harness-source-audit.md)

## Compilation/provenance

E0033 60 plain / 60 ASan GAME objects/IR reused с immutable published parent proof и current source/header/object hash bridge. Их source head 4b649ac отличается от new main head 4a47449, production src 5aee одинаков. Новыми являются только 2 main objects/dependency records, 2 EXE links и 24 symbol-owner bindings. Старые E0033 main objects не linked, 47 cold cases не исполнялись заново; это не новая 120-object compilation. [Manifest](input-manifest.json) · [Reused parent](../iteration-0031/input-manifest.json) · [Link inputs](link-input-objects-01.json)

Collector проверил 978 current source/header bridge records, 59 fresh-main unique inputs, 58 source bodies/32 files, exact commands/2 new dependencies, оба maps и 14 lossless process records. Source phase map — не exhaustive runtime call coverage. Explicit WinMm bytes pinned, default CRT имеет compiler/linker/LIB context без индивидуальных library hashes. [New dependencies](new-main-dependencies-01.json) · [New maps](new-link-maps-01.json) · [Current bridge](current-reused-source-bridge-01.json) · [Independent readback](independent-final-readback.json)

Protocol: 832 typed negatives, 14actual input tamper/restored и 2 native CLI exit2 PASS. Tamper покрывает новые header/main/EXE/map и reused GAME IR/header/manifest, все bytes восстановлены до collector. Dev-v1 native 18 assertions/reentry/cleanup завершились exit0; superseded был parser64-vs-source 128 mismatch, а не Game failure. Точные прежние C/runner bytes восстановлены и привязаны к dev manifest. Исправленный collector-only NameError записан отдельно, без native source/result changes. [Protocol](protocol-checks.json) · [Superseded](superseded-attempts-01.json) · [Collection attempts](collection-attempts.json)

CPU/wall/WS/pagefile — whole-child bookkeeping, без cost baseline, min-CPU benchmark gates, per-query timing, ASan overhead или speed claim. Production unchanged, новых четырёх модулей/архива нет, E0029 reference действует. Original assets здесь не нужны. [Метрики](../../BENCHMARKS.md)

## Воспроизведение и decode

Runner требует retained E0033 final/plain и final/asan objects/manifests/captures либо отдельно воспроизведённый E0033 по его протоколу. Он проверяет parent hash/current-source bridge, свежо компилирует только main и link. Default repeats1; принят plain4/ASan1. Использовать новые пустые directories и MSVC x86.

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
python -B tools/tests/run_actor_entity_lifecycle_test.py --build-dir build/entity-lifecycle-repeat/plain --repeats 4
python -B tools/tests/run_actor_entity_lifecycle_test.py --build-dir build/entity-lifecycle-repeat/asan --asan --repeats 1
```

[New manifests](new-manifests-01.json) и [orchestrator sources](orchestrator-sources-01.json) retained. [Lossless report projections](lossless-report-projections-01.json) заменяют только reused_game_groups/objects ссылками на immutable parent identity. Восстановить эти fields, собрать inputs по inputs_key_order, сериализовать json.dumps(indent=2, ensure_ascii=True)+LF UTF8 и проверить original bytes/SHA. Collector проверил exact byte reconstruction, старые 9 MB metadata не дублируются.

Raw zlib+base64 records: base64 decode→zlib decompress, проверить размер/SHA. Для ordered-chunks-zlib+base64 прочитать chunk_files/ordinal/offset, распаковать и соединить, проверить общий SHA. [Raw process records](raw-process-records-01.json)

NGR-0117B2 TODO: сначала source-audit design существующего actual ENGINE dedicated graph-bootstrap и test-only GAME vmMain observer wrapper. Требуются прежний ABI и чистое forwarding всех normal calls; отдельный private probe console command может читать только public allocation/lease/provider state после настоящих map+graphprepare по картам. Предпочтительны реальные ENGINE FS/BSP/model services, без fake warm state или original GSC edits. Это design option, ещё не реализован и не принят; bootstrap/authority dependency map остаётся TODO. Любое необходимое shared-interface изменение — отдельное предложение. Не вся дальнейшая работа внешне BLOCKED. Automation ACTIVE каждые 30 минут; full campaign/player/r236/full active tick отдельно. [State](../../STATE.md)
