# E0034: независимый итоговый аудит pre-ready lifecycle

**CLEAR: компонентное доказательство принято.** [Decision](decision.json) и [validation summary](validation-summary.json) совпадают byte-for-byte, SHA256 `07f1b9d78e92f634b170a5ea60fadc3f92ce813c80d4c08fd76a049b20fc2a0e`; решение — `ACCEPTED_PUBLIC_PRE_READY_ENTITY_LIFECYCLE_PROOF`, NGR-0117B1. Родитель `4a474499019ac548309ae6dfe01a0556d9a74abe`, production src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a` сохранён. Аудит выполнял только source/metadata/artifact reads; новых native jobs, production/test edits и измерений не было.

## Проверенные результаты

[Components](components.json) содержат четыре plain и один ASan fresh child: 18 finite cases в каждом, всего **90 успешных исполнений**. Strict typed receipts совпадают между конфигурациями по семантике; source/build metadata проверены отдельно. [Protocol](protocol-checks.json) подтверждает **832 typed negatives, 14 actual input tamper/restore cases и два actual CLI отказа с exit2**. После protocol восстановление входов проверено обеими конфигурациями. Сохранены 14 lossless process records; наличие CPU/wall полей не превращает этот запуск в benchmark.

В каждом functional child проверены три map epochs, пять actual Spawn и семь actual Free/Unlink calls, два Locate imports. Переходы включают fresh generation 1, same-slot generation 2, stale key refusal, отказ ActorReserve до ready, сохранение replacement после nested Free→Spawn, сохранение post-MapEnd entity bytes после callback и последующую physical cleanup. Полные struct snapshots выбранных entity/lease создаются memcpy, включая padding; oracle не заявляет сравнение всех GAME/ENGINE bytes.

Независимый [final readback](independent-final-readback.json), SHA256 `1eaa68d15c2e2b25606d97c25625bda2c2093275cfd1682626dfd5a1d04ad81d`, повторно проверил текущие object/dependency/header/source bytes, symbol bindings, все пять raw strict receipts и протокол. [Source census](source-census.json) readback охватывает **58 выбранных тел в 32 source files**; это phase-aware выбранная карта, а не утверждение exhaustive global call closure.

## Source и lifecycle границы

[Frozen harness review](harness-source-audit.md) и [source boundary](source-boundary.md) остаются применимы. Main SHA256 `9b1d97a5cb0f261ace5c3177bd310b585063c6a7876e99871b2d553b9c4b52da`, runner `38116096ea108169e73139e73a4f2dbcaa363744e539bfced07b6140aeb3d234` повторно совпали с frozen bytes.

Единственный setup cut — **ровно один cold GAME-prefix из трёх assignments**: gentities, clients и num_entities=MAX_CLIENTS. Это GAME-owned fragment G_InitGame, не полный startup. Main не заполняет вручную entity/Actor/Generic/private mapflag/generation state. Следующие MapEnd/Begin сохраняют реальный entity count 130; prefix не переигрывается. Все birth/free/reuse/generation transitions выполняют настоящие производственные APIs. `private_actor_generic_writes=false` означает отсутствие таких ручных записей в fixture; actual MapBegin/MapEnd/Free закономерно изменяют собственное private GAME state.

Locate 17 и Unlink 33 используют действительный x86 QDECL producer/consumer ABI. Допустим только pre-ready cold LEGACY 0 RNG domain, canonical registered arrays и отсутствие ENGINE spatial records/worldsectors. Unlink adapter является faithful no-op лишь в этом явно ограниченном domain; «entity unlinked» отдельно недостаточно. Два reentry действия — защитные import-boundary испытания, не утверждение о штатном поведении SV_UnlinkEntity. Любой иной trap/import фатален. Map profile/RNG private state не подделаны; успешного ActorReserve, ready map, warm animation или GetEye нет.

`MAX_CLIENTS=128` закреплён исходным macro, а counts 128/129/130 следуют реальной allocation sequence. Entity 3128/client 2248 — static-asserted compiler layouts с runtime cross-TU Locate witness от actual g_utils и нового main; это не вручную выведенный полный gclient layout и не доказательство layout оригинального бинарника. Initial dev metadata parser ошибочно предполагал 64 при уже корректном C с MAX_CLIENTS symbol: native 18 cases завершились exit0, исправлен parser. Точные прежние dev source bytes сохранены; этот superseded metadata attempt не называется GAME failure.

## Повторное использование компиляции и публикационный transport

[Input manifest](input-manifest.json), SHA256 `7ee1b48988d1dc63a38d32048cb275f0d45e5caaf7d8e2261529d6e8e31f1254`, фиксирует **120 reused GAME objects/dependency records, два новых main objects/dependencies и два новых links**, всего 122 active provenance dependency records. GAME source заново не компилировался. Plain 60 /GL IR objects relink через LTCG; ASan 60 objects проверены в своей configuration. Старые E0033 main objects и EXEs не включены в новые links и не исполнялись. Link object order проверен по actual recipe; 24 public symbol→actual GAME owner bindings подтверждены maps. Compiler/linker/winmm bytes pinned; default CRT library bytes отдельно не pinned.

Различие E0033 source HEAD `4b649ac19d6c2be2db0ee2076ba4fb2479d5b8da` и нового main HEAD `4a474499019ac548309ae6dfe01a0556d9a74abe` закрыто одинаковым src-tree, empty production diff и current source/header raw-byte bridge: 978 records; fresh main имеет 59 unique input identities. Reused GAME context inputs — 2620, без включения прежних main inputs.

Повторно независимо прочитаны E0033 published input-manifest/validation непосредственно из Git commit 4a47449: bytes совпадают с parent files и закреплёнными SHA. [Lossless report projections](lossless-report-projections-01.json) удаляют только две parent-owned arrays и сохраняют порядок inputs keys. Их восстановление из соответствующей frozen parent manifest identity даёт **точные первоначальные report bytes**, а не только эквивалентный JSON:

- Plain: 4,313,347 B, SHA256 `e10693e5b8133d388b7ecc9630b8b3eac102452f5881a7bbe1f49c921a4ee8e4`.
- ASan: 4,281,490 B, SHA256 `254818935d43ce004ee96c82203bcc58e5f67fb9501dfaa7d9977309335a5ac0`.

Новые EXE hashes: plain `ce495e03b5a375e3693f0711333bdd488769cfa1efe34054440b20192a087582`, ASan `9b6f777976a6d90045ddecb52bbe63d5eccbb0e1b89a6c974f508a75895b014c`. Provenance не выдаёт исторические compilation inputs за новый GAME build.

[Collection attempts](collection-attempts.json) отдельно сохраняет infrastructure NameError первого scratch collector в report projection. Исправление suite.digest в collector SHA256 `9486795784ac1abedba66baf026007946c2883e0e963bb4ed9c10c7aedb6ecbc` прошло на тех же frozen native artifacts; GAME/source/native tests не менялись и не требовали перезапуска.

## Приёмка и следующий предел

Принят самостоятельный public pre-ready lifecycle component. Production unchanged; speed/performance/full-tick/full-campaign/VM-Session-authority и warm-provider-cost claims отсутствуют. Новых four-module build или archive этот этап не создавал, original resources не требовались. NGR-0117 и NGR-0117B продолжаются: следующий NGR-0117B2 — actual FS/BSP59 bootstrap и его внутренние authority/lifecycle зависимости для source-admitted warm profile. Здесь не получено оснований для удаления admission checks, fake private/mapflag fills или повторения отклонённого E0032 кандидата.
