# E0033: итоговый независимый аудит

**ACCEPTED_FULL_GAME_COLD_PRIVACY_ROOT_PROOF.** [Decision](decision.json) и [validation summary](validation-summary.json) совпадают. Принята новая компонентная проверка полного actual cold storage-membership root; production не изменён. Parent `4b649ac19d6c2be2db0ee2076ba4fb2479d5b8da`, src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a`. Это не performance acceptance и не возобновление отклонённого E0032.

[Независимый final readback](independent-final-readback.json), SHA256 `88c86a2d1a20eeb4f575715af5c0c3c2bf33c17c31688fc36878c29d10cd2757`, заново проверил actual artifacts после завершения input-tamper protocol. Native jobs аудит не запускал и frozen JSON/tools не менял.

## Фактическая compilation/link boundary

Две свежие x86 GAME configurations, plain и ASan, содержат все60 production GAME objects и отдельный standalone main каждая:120 GAME +2 main =122 object records,122 actual compiler Source/Includes records. Проверены все object hashes, пер-group source membership/byte context и ровно эти61 object в каждой link command. Оба link maps связывают единственный `_G_Cod1EntityStorageProtected` с actual `g_cod1_entity_host.obj`.

| Configuration | Linked EXE SHA256 |
|---|---|
| Plain | `12daaa2397ef3f1b5846cddee7caeb419f2db7e46b7232b04ffce63049c0666b` |
| ASan | `ac1b9ff3f776cc8bc471521558969f329fd4bc26daa77ae54e3afcc099b076b5` |

Actual header contexts609A/default/713A сохраняются сразу после соответствующего compile group, до следующего overwrite; standalone main использует восстановленные default headers. Проверены8 compiler-generation groups,2740 context input records и1109 unique input identities. Сохраняются exact command reconstruction, raw dependency JSON links, captured bytes/provider mapping и Source→object→EXE/map связь. Source-only census, generation history и запоздалый hash финального inputs directory этим не подменяют actual compilation.

Plain GAME сохраняет production /GL+/LTCG; main без /GL. ASan отличия /GL-/LTCG removal и sanitizer/debug flags объявлены отдельно. Compiler/linker, recipe/headers/DEF и explicit winmm.lib pinned. **Default CRT library bytes не pinned индивидуально**: сохранены compiler/linker и LIB selection context. Console entry/DEF и additional main/map outputs — объявленные test-link отличия; это не новая full four-module production сборка или архив.

## Runtime и строгие проверки

Четыре свежих plain child и один ASan child завершились exit0 с пустым stderr и exact typed receipts:5×47 =235 case executions. Все классификации и source-derived ABI совпали между configurations. Source/build-ID/header/binary/map identities сверены с фактическими manifests; source-specific fields между configurations не выдаются за одинаковые bytes.

На child проверены35 positive/12 negative cases: семь actual private target groups (EntityHost/Access/Control, Actor/Script authority, GrenadePlayer, gametype), их гарантированное overlap и size0; три disjoint external stack/heap/static spans, NULL **только size0**, upstream-only GoalHost negative. Ни один nonzero one-past span не объявлен unprotected по предположению об отсутствии соседнего private объекта.

`observed_target_extents=7` в summary следует native `targets`: это семь positive protected groups. Exact before/after snapshots фактически охватывают **восемь extents**, включая отдельно GoalHost; дополнительно проверены три external buffers и четыре public inactive-profile значения. Это не exact whole GAME memory oracle. Facade method pointer bytes сравниваются внутри процесса; ASLR addresses не становятся межпроцессным hash oracle.

Protocol прошёл1362 unique typed negatives,14 actual input tampers с восстановлением (семь targets каждой configuration) и два native CLI refusal exit2. Независимый повторный `verify_inputs` после protocol совпал с исходными frozen reports: обе61-dependency inventories, object/main/binary/map и compat snapshots восстановлены. Native syscall counter не вводился; отсутствие GAME init/vmMain/dllEntry/import invocation обосновано main и source call graph, а не произвольным перехватом ENGINE.

## Source census и сохранённые доказательства

[Census](source-census.json) отдельно подтверждает, что десять прежних admission/registry bodies уже actual в принятой ancestor compilation. Новая проверка закрывает прежний EntityStorageProtected→GenericPrivate fixture cut полным связанным GAME code/state, без ручных private-predicate stubs. Проверены hashes всех98 source functions; GStorage subtree содержит87 lexical functions, рекурсивных SCC нет. Это статический overapproximation, не87 выполненных runtime calls и не число retained functions после LTCG.

[Source boundary](source-boundary.md), [frozen harness review](harness-source-audit.md) и [ABI derivation](abi-source-audit.json) сохраняют точные guards/layout assumptions. Cold state — настоящие static initializers без world startup, а не искусственная упрощённая GAME модель или утверждение, что все bytes равны нулю.

[Input manifest](input-manifest.json), SHA256 `ba8393c86631ff59f2b35386c7fc35745a8cddabc8fd3847bc9278bfbe16a420`, сохраняет122 dependency records,122 objects, два root maps/EXE,23 lossless process records и один SUPERSEDED dev attempt. Отдельная collector infrastructure ошибка require_x86(str) исправлена на Path и отражена в collection-attempts; native результаты не менялись и не перезапускались ради неё. Commercial assets не требовались и не публиковались.

## Итоговая граница

Production HEAD/src/index/worktree проверены: source diff пуст, untracked production inputs отсутствуют, принятый src-tree остаётся5aee7d65. Frozen E30/E31/E32 tests не менялись. Новая full four-module сборка, graph smoke и archive не заявляются для этого неизменённого production.

PASS ограничен полным actual **cold storage-membership component**. Nonzero NULL/overflow/fabricated pointers, complete GoalBuffers admission, warmed actor/resource/cache cost, VM/Session authority, initialization/player/campaign, animation numerical equivalence, dynamic frequency и full active server tick остаются за пределами приёмки. Whole-child CPU/wall/memory — bookkeeping, ускорение не измерялось.

Новых source/provenance blockers не обнаружено. NGR-0117A завершён; NGR-0117 остаётся IN_PROGRESS. Следующий шаг — отдельно обоснованный actual warm provider/cost protocol, без автоматического check elision или повторения E0032.

## Публикационный transport check

До публикации root обнаружил, что abi-source-audit.json, independent-final-readback.json и source-census.json содержат actual CRLF, а Git autocrlf нормализовал staged bytes в LF. Все frozen file bytes и raw SHA witnesses сохранены без изменения. Новая `.gitattributes` задаёт `-text` только для `docs/optimization/native-game-runtime/evidence/iteration-0031/**`; для двух новых test tools задано `text eol=lf`.

После scoped renormalize именно этого evidence directory root проверил точное равенство каждого staged файла его actual bytes и standard staged whitespace check PASS, с сохранённой проверкой cr-at-eol. Частичный remote tree до публикации заменяется точным финальным index содержимым. JSON/test/production bytes и native результаты эта transport correction не меняет; новые native runs не требуются. Окончательный audit Markdown дописан после этой проверки и передаётся root для отдельного staging.
