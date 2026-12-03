# E0035: независимая проверка неполного checkpoint

**Checkpoint provenance PASS; E0035 остаётся INCOMPLETE.** [Decision](decision.json) и [validation summary](validation-summary.json) совпадают byte-for-byte, SHA256 `0d3b54fb55b0cad60675578d7ab7f7181e6d3ab20b0681300f45673a48dba039`. Literal decision — `INCOMPLETE_ACTUAL_ENGINE_PUBLIC_OBSERVER_PROOF`, experiment_completed=false/full_acceptance=false. NGR-0117B2A DONE означает проверенную ограниченную plain ENGINE/public-observer и отдельную ABI границу; B2B и общий B2 остаются TESTING. Успешный metadata collector не является завершением первоначальных full gates.

Parent `6cf792c2a629955c5f2fb43f70b947c186f3d9b2`, production src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a` сохранён. [Independent readback](independent-final-readback.json), SHA256 `72c54aabfc6cb8cbd8123fad315cea4a3f9c7e813360b105dc33ca6fee92b551`, выполнен только после collector GO, без compiler/GAME/ENGINE/tamper invocations. Полный final script SHA256 `d3a309c09a1d412b13ac03f6852453a14959ff90cb87ad17346b02f675dcd36d` встроен в этот JSON. Отдельная ранее разрешённая diagnostic попытка описана ниже; stack sample она не получила.

## Что подтверждено

| Граница | Проверенный объём |
|---|---|
| Reused actual GAME |120 objects/dependencies, 2620 compiler-context input records; 0 новых GAME compilations|
| Новая test-only компоновка |6 fresh objects/dependencies, 362 fresh Source/Includes context entries, 65 unique fresh input identities; 2 DLL и 2 forwarding EXE|
| ABI units |2 завершённых child, каждый 65 eight-word forwarding calls/returns, 5 malformed refusals и 1 actual cold public observation; GAME_INIT не исполняется этим spy|
| Actual ENGINE |1 завершённый plain reference Training run; 2 failed ASan watchdog attempts отдельно|
| Protocol |822 observer-parser negatives и254 forwarding-wire negatives;16 actual tamper/restores и2 native CLI exit2|
| Evidence |23 lossless process records, 6 superseded attempts ; 71 source bodies/23 files; 978 current source/header bridge records|

Все пять frozen tool hashes из [harness-source-audit](harness-source-audit.md) повторно совпали. DLL export alias указывает на ObserverVmMain; original g_main vmMain и dllEntry сохраняют собственные actual symbol owners. Две standalone forwarding configurations не подменяют actual ENGINE bootstrap. Старые E0033 main objects/EXEs не используются в новых links. Plain GAME IR relink и ASan lane сохраняют свои первоначальные configurations; новые GAME source compilations не заявляются.

Actual plain Training действительно прошёл настоящий ENGINE FS/BSP/GAME bootstrap и graph publication: receipt 1, 199 nodes, 2234 links, 20 BeginRefs. В обоих `training_before`/`training_after` snapshots: epoch 1, entity_count 233, captured=validated 105, 10 reservations, все 10 leases current/read, snapshots_unchanged=true. Это реальная public readiness/allocation граница без прежнего трёхполейного prefix fixture, private fills или изменённых GSC.

У всех наблюдённых Actor rows alive 1/native_data_initialized 1/**initialized 0**, DObj present/busy/models/topology 0 и GenericPresent 0. Значит получены current native-data reservations, а не completed Actor INIT, per-actor Generic tree или DObj/GetEye-ready provider. Whole GAME/ENGINE state не сравнивался: unchanged oracle ограничен заявленными public snapshots/refs/pool/reservation extent. Global loaded banks нельзя объявлять отсутствующими только по per-actor GenericPresent 0.

## Какие gates не пройдены

Оба ASan actual ENGINE attempts сохранили только один валидный `training_before` state и не завершили graph publication:

- `final-asan-engine`: timed_out=true,exit 1; CPU 176.0625s, wall 180.17156360007357s.
- `final-asan-engine-v2`: timed_out=true,exit 1; CPU 584.28125s, wall 600.1331737999571s.

Их identical frozen DLL/resources/profile и runtime copies перечитаны. Это **не sanitizer success**: пустой diagnostic stderr до kill/reap не заменяет завершённый graph/teardown run. Эти wall/CPU значения — bookkeeping функциональных попыток, без plain/ASan speed ratio или стоимости конкретного handler. Accepted ENGINE сам не instrumented; ASan относится к GAME+observer и отдельным unit binaries.

[Scoped equivalence](scoped-engine-equivalence.json) корректно имеет status=not_comparable, equal=null, differences=null. Проверена только exact plain public-state/graph projection с удалением его build_id. Успешного ASan equivalent projection и доказанной семантической разницы нет. ASan protocol явно помечен wire_only и привязан к completed **plain** reference. Для него actual observer-parser negatives 0; 822 таких проверки относятся к plain lane. Отдельные ASan ABI-wire/tamper/CLI проверки остаются реальными для своей области.

Общий исходный `training`+`burnville` profile остаётся BOUNDARY_FAILED без observer receipts: сохранены exact randomfloat/early module-declaration refusals. Подтверждённый legacy-reference Training не расширяет поддержку Burnville или всей кампании. Ранний dev report ещё не имел поля profile; независимый script идентифицирует его по exact dev-engine attempt, двум maps и pinned settings SHA/values, не добавляя отсутствовавшее поле в frozen data.

## Lossless и source closure

[Input manifest](input-manifest.json), SHA256 `3b6e3dd2a7e350b0b3cf74693b80b1c67ee3463b1f7b3ad7941ad0ea6e1182d0`, независимо раскрыт: 103 raw descriptors, включая parent и historical Git witnesses ; 28 ordered compressed blocks в 2 chunked records. Проверены ordinal/offset/block bytes/SHA, complete raw bytes/SHA и равенство исходным retained paths либо точному Git blob. Это полноценное восстановление новых opaque records, не доверие одним descriptor hashes.

E0033 manifests/input/validation перечитаны из published parent commit. Canonical parent identity digest и обе 60-object arrays/current header contexts совпадают с фактическими reused inputs. У всех четырёх retained projected reports — двух final DLL и двух superseded dev — восстановлены только две объявленные parent arrays и original input-key order; bytes/SHA совпали с первоначальными reports. В частности:

- Plain final DLL: 4,279,388 B, SHA256 `42ee434ee138ca460fbc45ce14d8fd463bebff5bfd1fa81195614d4a8c71016b`.
- ASan final DLL: 4,269,283 B, SHA256 `16b8524282ea67482f26eaf4a79bece5491cd0df665b3432e51d98e3962d7abb`.

[Legacy E0029 bridge](legacy-E0029-manifest-bridge.json) — единственное явное историческое TEXT исключение. Physical ENGINE manifest 9116 B/172 CRLF/SHA256 `18936dfdf41e00871992c56fd62755fb22e052dcc3889b869a26b3967858abf0` после **только CRLF→LF** byte-exact равен published 8944 B/SHA256 `24421ad413bd8728b3299534ac5e8b9a0029e5d29544713a5a20836d9c0c77eb`; JSON также равен. Проверены оба raw witnesses и runtime physical-manifest reference/actual ENGINE EXE pin. Historical file не менялся; для E0033–E0035 raw evidence никаких text exceptions нет. Default CRT/system DLL bytes отдельно не pinned.

[Collection attempts](collection-attempts.json) сохраняет два metadata-only отказа: initializer arity и первоначальный raw historical E0029 comparison. Их исправления не меняли GAME/native artifacts и не требовали новых native runs. Первый собственный independent pass также остановился на устаревшем ожидании profile field в раннем dev schema; изменён только audit script, затем все независимые checks пройдены заново. Frozen input bytes не редактировались.

## Диагностика и следующий шаг

[Graph diagnostic boundary](graph-diagnostic-boundary.md) и [source guard census](graph-guard-census.md) ограничивают внешний placement объём условным `398×12×233`, не устанавливая реальный горячий stack или завершимость внутренних providers. Единственная root-authorized read-only sampling попытка получила OpenProcess error87 **до** suspension/context sampling: 0 target memory writes, 0 actual context samples, 0 native helper builds. Сохранены reported-error metadata и оба helper variants; поздний hardened variant не исполнялся. Это не raw retained native stderr или sampled progress evidence.

Следующий B2B — заранее подготовленный diagnostic supervisor/new own PID с sampling в том же process-visibility context до watchdog, при том же frozen GAME и неизменённых проверках. Третий слепой budget retry или check elision этим checkpoint не разрешены. Production speed, warmed-provider cost, complete ASan graph/equivalence, player/Session authority, полный tick/campaign и новая four-module build/archive не приняты. Общая автоматизация и NGR-0117 продолжаются.
