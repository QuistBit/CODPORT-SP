# E0033: frozen cold-root harness source review

Source review CLEAR для [нового main](../../../../../tools/tests/actor_storage_closure_test.c) SHA256 `c50f71c11aff66e31a9062e2d280749f06333760f2f7025d60bf64a54fa7680c` и [runner](../../../../../tools/tests/run_actor_storage_closure_test.py) `ac7262a06e83236cb4cb6a97f3f7fb57a8fdf962759a3513d52a212dad4a913c`. Проверены окончательные verifier changes после dev, до завершения final builds. Это source review, не утверждение final native/ASan PASS. Production и frozen E30/E31/E32 tools аудит не менял; native jobs не запускал.

## Оракулы main

Main вызывает настоящий `G_Cod1EntityStorageProtected` через volatile function pointer. Он не определяет заменяемые GAME predicates/host methods/globals, не вызывает dllEntry, vmMain, GAME init, map load или syscall installation. [Source census](source-census.json) замыкает настоящий read-only predicate graph; callable method values в static facade initializers не превращаются в выполненные callbacks. Отдельный runtime syscall counter не добавлен, поэтому literal `*_called=false` опирается на проверенный main/call graph, а не на инструментирование произвольного ENGINE.

47 заранее определённых cases: семь actual private targets × пять гарантированно overlapping probes (full/first/last/right-cross/left-cross) и size0; три disjoint external stack/heap/static spans, NULL **только size0**, actual GoalHost negative. Positive probes не предполагают, что соседний байт за объектом обязан быть unprotected. GoalHost не находится в GStorage subtree и корректно рассматривается как upstream-only range. Nonzero NULL, overflow/fabricated pointers, complete GoalBuffers policy и произвольная память не входят в finite coverage.

Result —35 positive/12 negative. В каждом child сравниваются exact bytes семи actual target extents и GoalHost до/после, три external buffers и четыре inactive-profile значения (epoch, map flag, level time/entity count). Raw pointers/ASLR bytes не публикуются и не сравниваются между процессами. Это восемь проверяемых extents и объявленный observable profile, не exact whole GAME state oracle. Полноценный cold component сохраняет реальные ненулевые static initializers; актёры/resources/active operations не инициализируются.

Strict parser требует exact source/configuration/build-ID, 50 строк, все47 ordered typed cases и точный result schema. [Независимый ABI source audit](abi-source-audit.json) получен из определений до final runtime: pointer4; EntityHost24 (6 pointers), Access20 (5), Control16 (4), обе Authority8/PlayerNative8/GoalHost8 (2); vmCvar272 (четыре4-byte scalars +char[256]). Actual headers: gsc_fixture.h SHA256 `284e3f1875665328e16ff0b824114a30db15ce9e2f5a54f7e696a5702ff80efd`, q_shared.h `a9ae957ded102948fa4eea1a1408cc7a9ff5fed536fa630b111ceebcb51363dd`. Runner теперь закрепляет этот словарь точно, а не принимает произвольные reported sizes1…1024.

## Компиляция и байты inputs

Runner начинает с clean production HEAD/src/diff и отсутствия untracked source inputs; фиксирует их **до** копирования. После proof `verify_inputs(check_current_sources=True)` повторяет HEAD/src/diff/untracked и source/recipe/header pins. Copy/compat операции меняют только новый build directory.

Compile/main/link commands реконструируются целиком из actual GAME recipe с объявленными отличиями: console subsystem, тот же DEF/export набор, дополнительный main/map; plain GAME сохраняет /GL и /LTCG, standalone main использует default headers и без /GL. ASan удаляет GAME /GL/link /LTCG, добавляет sanitizer/debug flags. Compiler/linker и explicit resolved winmm.lib pinned по bytes/hash. Default CRT selection следует штатному compiler/linker/LIB context; индивидуальные CRT library bytes **не объявлены pinned**.

Три actual header contexts —609A, default,713A; после последнего main получает восстановленные default headers. `capture_dependencies` выполняется после каждого compile group **до** следующей compatibility overwrite: per-TU Data.Source/Includes и тогдашние source/header bytes сохраняются в отдельный group snapshot. Поздний hash финального inputs directory не выдаётся за ранний header context.

Повторный verifier проверяет exact Data.Source multisets каждого group/main против recipe, пути/байты header providers и snapshots, per-TU rows↔verified inventory, flat/per-group object bijection и source SHA/context каждого object. Ожидаются ровно60 GAME objects с разными output paths, плюс actual main object. Commands перечисляют именно эти objects; final object/EXE/map hashes проверяются. Link-map требует единственный actual `_G_Cod1EntityStorageProtected` из `g_cod1_entity_host.obj`. Source/dependency/map readback фиксирует фактическую compilation/link boundary, не generation-only ancestry.

Эти проверки исправляют выявленные при начальном review verifier gaps: первоначальный build-time capture был корректен, но later readback не полностью связывал recipe Source lists, inventories, object contexts и final HEAD state. Окончательный frozen runner содержит перечисленные связи. Dev results не заменяют новые final plain/ASan builds.

## Условия финального решения

Нужны свежие две complete GAME configurations, четыре plain и один ASan child, raw strict receipts и совпадение classifications, input/CLI/schema negatives, неизменный production tree и collector closure. Полнота object compilation не означает, что87 source predicates исполнились во всех probes или сохранились отдельными функциями после LTCG; cold branches и оптимизация компилятора остаются частью actual program.

Даже final PASS относится только к полной actual **cold storage-membership** композиции. Warm actor/resource privacy cost, initialization/player/campaign, VM/Session, original numerical animation, полный GoalBuffers admission и full active server tick не установлены. Новая performance серия или check elision этим source review не разрешается.
