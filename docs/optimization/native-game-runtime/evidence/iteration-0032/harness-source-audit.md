# E0034: frozen pre-ready lifecycle harness review

Source review CLEAR для [main](../../../../../tools/tests/actor_entity_lifecycle_test.c) SHA256 `9b1d97a5cb0f261ace5c3177bd310b585063c6a7876e99871b2d553b9c4b52da` и [runner](../../../../../tools/tests/run_actor_entity_lifecycle_test.py) `38116096ea108169e73139e73a4f2dbcaa363744e539bfced07b6140aeb3d234`. Это review frozen source; финальные artifacts/runtime/restore проверяются отдельно после protocol. Аудит не менял production/tests и не запускал native jobs.

## Единственный setup cut

Main в холодном процессе проверяет отсутствие active map/count/array bindings, затем вызывает настоящий MapBegin и ровно один раз присваивает три source-grounded поля: `level.gentities=g_entities`, `level.clients=g_clients`, `level.num_entities=MAX_CLIENTS`. Это явный GAME-prefix fixture из G_InitGame, **не ENGINE-owned state, не полный G_InitGame и не fake Actor/Generic setup**. Никаких ручных entity/Actor/Generic/private map-profile/generation writes нет. Изменяемые negative refs являются отдельными caller-owned копиями.

В дальнейших MapEnd/Begin actual count130 сохраняется; entity arrays не обнуляются и prefix не применяется снова. Очистка физических records выполняется actual G_FreeEntity, birth/reuse — actual G_Spawn/G_InitGentity/G_Cod1EntityBorn. Actual map flag остаётся false, RNG — cold LEGACY0/not-ready. MapReady и ActorReserve вызываются только с ожидаемым отказом; caller output lease сохраняет все sentinel bytes.

## Import и reentry domain

Настоящий dllEntry устанавливает единственный строгий adapter. Locate17 читает аргументы `gentity_t*, int, int, playerState_t*, int`, проверяет canonical arrays/count/strides и сохраняет registration. Unlink33 читает `gentity_t*`, требует ранее зарегистрированный диапазон, уже-unlinked и neverFree=false. Непредусмотренный opcode сразу завершает child с ошибкой. [Source census](source-census.json) отдельно доказывает совпадение17/33 default main headers и609A/541A producer context, exact QDECL ABI и phase ordering.

Locate new-slot callback в LEGACY0 вызывается **до** Born; main не требует нового ref внутри него. Unlink adapter — только no-server-spatial-record/no-worldsector domain: actual ENGINE также делает SpatialDropSlot, поэтому «unlinked» само по себе не даёт общей no-op реализации. Этот component не вызывает Link, DObj или Spatial API и не заявляет наличие настоящей ENGINE spatial scene.

Один defensive callback исполняет nested actual G_FreeEntity→G_Spawn на том же slot; action сбрасывается до nested call, предотвращая бесконечную рекурсию adapter. Другой исполняет actual MapEnd. После возвращения outer Free сравниваются **все bytes** replacement/surviving entity snapshot, а старые refs отклоняются настоящим SameAllocation. Это проверка защиты GAME на import boundary, не утверждение, что штатный SV_UnlinkEntity сам воспроизводит такие callbacks. Inactive physical cleanup выполняется отдельным actual Free после map invalidation.

Все full-struct expected snapshots создаются memcpy, включая output lease, stale-free body и callback body; padding не теряется через struct assignment. Полнота oracle относится к этим selected entity/lease objects, не ко всем GAME/ENGINE bytes.

## Source ABI и18 finite cases

`MAX_CLIENTS=128` независимо подтверждён literal macro [q_shared.h:993](../../../../../src/game/q_shared.h#L993). Initial parser guess64 исправлен на source128, counts128/129/130, без изменения классификаций или production. Ошибка metadata parser не называется native failure.

Entity3128/client2248 — **compiler-derived layout witnesses**, а не выполненный вручную независимый расчёт всех gclient fields. New main содержит static assertions sizeof(gentity_t)==3128, sizeof(gclient_t)==2248 и pointer4; реальный reused g_utils producer передаёт собственные sizeof в Locate, adapter проверяет их равенство default-header consumer sizeof. Это source/compiler/runtime cross-TU witness. Ref16/lease40 также проверяются actual sizeof и strict ABI receipt. Подтверждение port ABI не устанавливает original CoD binary-layout parity.

Strict parser фиксирует21 строку:18 ordered typed cases, ABI/source/result. Golden sequence: три actual map epochs, пять Spawn calls, семь Free calls и Unlink imports, два Locate imports; fresh slot generation1, same-slot generation2, stale key refusal, preservation после replacement/map invalidation, повторный epoch generation1. Финальные два test slots не inuse. Runtime source/build-ID/configuration и все case names/types/counters/epochs/counts закреплены точно.

Warm Actor/animation, complete world initialization, ready BSP profile, Session/VM и simulation ticks не исполняются. `private_actor_generic_writes=false` относится к test main, а не утверждает отсутствие внутренних производственных записей при actual MapBegin/Free.

## IR/object provenance

Это **два новых main compilations и два fresh links**, а не новые120 GAME source compilations. Runner повторно проверяет E0033 полный60-object proof каждой configuration: captured Source/Includes/header generations, exact commands, object hashes, compiler/linker/winmm, frozen prior source и build-ID. E0033 HEAD4b649ac… и новый HEAD4a47449… различаются; вручную выполняемый bridge требует одинаковый src-tree5aee7d65, empty production diff/untracked и exact current raw bytes всех recorded source/compat inputs.

New link commands содержат только60 нужных production GAME object paths в recipe order плюс новый main; старый E0033 main object/EXE не включаются и не исполняются. Plain /GL GAME IR свежо relink через LTCG; ASan использует проверенные ASan objects без GL/LTCG. Compiler/linker и winmm pinned; default CRT library bytes по-прежнему не заявляются individually pinned.

New main Source/Includes/identity header, object, EXE/map hashes и12 public symbol→actual owner bindings проверяются отдельно: g_utils для Spawn/Free/Init, g_syscalls для dllEntry, g_cod1_entity_host для map/birth/capture/allocation/free/ActorReserve. Parent/current HEAD, source/tool hashes и fresh commands повторно проверяются после proof. Ни reused provenance, ни generated manifest не выдаются за новую GAME compilation.

## Оставшаяся работа

Final acceptance требует4plain+1ASan raw18-case receipts, input tamper/restore и CLI negatives, collector/object/map/source closure. Поддержанные lifecycle phases теперь можно проверять без original assets и без private GAME setup; warm initialization/resource/authority зависимости остаются внутренними задачами реконструкции и отдельного протокола. Этот audit не объявляет всю дальнейшую автоматизацию внешне заблокированной и не разрешает check elision или E0032 retry.
