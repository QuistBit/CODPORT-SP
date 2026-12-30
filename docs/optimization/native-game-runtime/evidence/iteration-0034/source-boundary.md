# E0036 — GraphStage source и resolver boundary

Read-only review для parent `73610916329bc2f6bd6a74c88006e552d4b25911`, production src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a`. Ни GAME, ни fixture, ни sampler этим review не запускались. Новый 71-function census не выполнялся. [Pre-capture acceptance](acceptance.md) · [Предыдущая незавершённая граница](../iteration-0033/graph-diagnostic-boundary.md)

## Какую фазу можно наблюдать

Original `cod1_graph_prepare` проходит через [GraphCommand/BeforePlayer](../../../../../src/game/gsc_host/g_cod1_gsc_test.c#L2066). До final publication последовательно выполняются StageMap, GraphCurrent, Publish и ещё GraphCurrent; только после проверки published info печатается graph receipt. Поэтому отсутствие строки publication не локализует процесс внутри конкретного loop. Возврат handled=1 из ConsoleCommand также не означает успешный graph.

В [StageMap](../../../../../src/game/g_cod1_node_graph_stage.inc#L161) до builder имеются Session graph-begin и реальные ENGINE navigation DESCRIBE/COPY/CURRENT calls. Затем [StageBuildImpl](../../../../../src/game/g_cod1_node_graph_stage.inc#L125) строит Prepared refs, открывает entity-world owner, копирует navigation data и вызывает actual GraphLoadV7/GraphBuild. Placement callback содержит pre/post AcquireCurrent, настоящий capsule trace и fresh ownership checks. [Acquire/Place](../../../../../src/game/g_cod1_node_graph_stage.inc#L46) · [PreparedRefs](../../../../../src/game/g_cod1_node_prepare.inc#L20) · [Path trace/world guards](../../../../../src/game/g_cod1_path_entity_registry.inc#L309)

Источник задаёт конечные outer loops, но не устанавливает runtime PC, частоту внутренних callbacks или CPU стоимость. Предыдущий [guard census](../iteration-0033/graph-guard-census.md) остаётся source-only. Его 12 entity-pass opportunities нельзя превращать в observed calls, измеренную сложность ASan либо обоснование удаления guards.

Queued `NGR_DIAG_GRAPH_START` непосредственно перед original graph command вместе с validated `training_before` задаёт temporal sampling window. Он не является instruction-level proof входа в GraphStage: между echo и найденным PC остаётся dispatch/guard/provider work. После capture фазу следует уточнять по фактическому EIP и проверенным caller candidates. Если видны только system/loader threads без подтверждённого GAME context, это tool-capture evidence, а не локализованный GraphStage cause.

## Pinned native witnesses

Используются ровно E0035 ASan GAME+observer и E0029 uninstrumented ENGINE. Existing DLL manifest связывает 60 actual GAME IR objects и свежий observer, не новую production compilation. [E0035 input manifest](../iteration-0033/input-manifest.json)

| Witness | Bytes | Raw SHA256 |
|---|---:|---|
| E0035 ASan qagamex86.dll | 8471552 | `472ac3a71bdc44fac5ad53ec452584d525a13a5462b0425c7d768088b0b16860` |
| E0035 ASan observer.map | 7041540 | `377979c28594376f7b511bb6662e666633089a623d3b76071a231e5e0e08b279` |
| ASan observer manifest | 54852 | `07acd66404f6f1af574ee343d2040a53434720649f3c73933b86e810d7283d34` |
| Optional qagamex86.pdb | 19869696 | `18081df81be4c88c47f01941d159fa4d8e321dbfd7f12893e8c86c7b61bd73af` |

Observer build identity `c62918d348642119b3cf0c0b1ce8456e888794b0c493511a3593bc09926e67a6`. Independent static PE/MSF readback matched DLL CodeView RSDS and PDB stream1 GUID `aadfd7b9-d0a1-4368-90d2-1107b494851c`, age 1. Это подтверждает соответствие optional PDB. Отдельная offline DbgHelp sanity-проверка затем разрешила известные static MAP RVA `0x0052bf90`, `+0x20`, `+0x60` в `Cod1NodePreparedRefs`, размер 855 bytes, source lines 20/20/22 из retained `g_cod1_node_prepare.inc` с SHA `a8f956f0f032a33d097694da1c79a0438dcadb27f817255a35b0456b18350762`. Использовался synthetic symbol namespace base `0x10000000`, не live module base; GAME не загружался и target process не открывался. Scratch helper SHA `389ffc9da6dfbf7f8416c1212606d4c63c1b95d4ff17fc9974ca0d1575e452c0`, результат SHA `a94ee42d0e1402e5cf8af925ca7f7d68b18a978efe46df562bcf6dba94526f8c`, status resolved_symbol_and_line/cleanup=true. Это три offline sanity queries, не sampled-PC resolution или доказательство всех source lines. PDB payload не публикуется и не нужен primary MAP-level gate.

## Function attribution contract

1. Actual module base/size/path берутся из того же owned live PID с creation/image identity. Runtime private DLL copy должна совпадать с pinned SHA. `/DYNAMICBASE:NO` и preferred load address не заменяют observed base. Для captured address вычисляется `RVA = address - actual_base` с bounds check внутри именно этого module.
2. MAP `Rva+Base` преобразуется отдельно: `symbol_RVA = map_address - map_preferred_base`. Здесь preferred base `0x10000000`; segment:offset нельзя молча считать RVA. PE32 machine — `0x14c`, SizeOfImage — 106995712. Единственная executable section — `.text`, RVA 4096, virtual_size 6242989; DATA адрес не является code PC.
3. Читать обе MAP секции — public и `Static symbols`. Принимать только function rows с отдельным флагом `f` и executable-section membership. В этом MAP есть DATA `__L__asan_gen_...` с теми же source names; они намеренно исключаются. При одинаковом RVA сохраняются все aliases. Первое сортированное имя может быть display representative, но не уникальной доказанной function identity.
4. Nearest preceding code symbol плюс offset — **approximate MAP interval**, не доказанная длина функции или source line. Граница PE code section проверяется, но без PDB function extent возможны padding/gaps и неизвестная фактическая верхняя граница функции. Missing/inlined/folded symbols, CLR/ASan/system addresses и padding не следует выдавать за точную source функцию. Для более сильного line claim нужен отдельный validated PDB query с совпавшими GUID/age и сохранённым результатом.
5. Current EIP и EBP return-address candidates — разные address kinds. Top EIP не уменьшается. Если return address преобразуется в callsite через address-1, это помечается явно и сохраняется исходное значение. EBP-chain должна иметь проверенные owner/readability/bounds/monotonicity и ограничение длины. Произвольные stack words с похожими code addresses — scan candidates, не unwound call stack.

Некоторые точные MAP entries ниже пригодны как offline resolver sanity points, но **не являются sampled PCs**.

| MAP symbol | Symbol RVA | Actual object owner |
|---|---:|---|
| `_G_Cod1NodeGraphStageMap` | `0x0053e190` | g_spawn.obj |
| `_Cod1GraphStageBuildImpl` | `0x00524a00` | g_spawn.obj |
| `_C1DP_GraphLoadV7` | `0x00501590` | g_spawn.obj |
| `_C1DP_GraphBuild` | `0x00500ab0` | g_spawn.obj |
| `_Cod1GraphAcquireCurrentImpl` | `0x00522d40` | g_spawn.obj |
| `_Cod1GraphPlaceImpl` | `0x005242d0` | g_spawn.obj |
| `_Cod1PathQueryTraceImpl` | `0x00531570` | g_spawn.obj |
| `_Cod1NodePreparedRefs` | `0x0052bf90` | g_spawn.obj |
| `_gsc_session_node_script_current` | `0x001e2100` | gsc_session.obj |

MAP owner связывается с retained E0035/E0033 object/source-header witnesses. Соответствие symbol имени source body не позволяет восстановить inlined instruction-level call path без дополнительных debug данных. Ни nearest label, ни несколько одинаковых EIP не являются самостоятельным доказательством busy-loop/deadlock или CPU attribution.

## Review pre-capture gates

[Acceptance](acceptance.md), raw SHA `44b89378b04cb725833593cf277ec5df0610705eb4511ef6e563da7612d8f8fe`, задаёт finite 240s diagnostic budget, минимум пять contexts в двух bursts, обязательный fixture self-test, owned PID/TID identity, balanced Suspend/Resume и отдельный diagnostic stop/reap. Эти gates согласованы с source boundary. Runner source был отдельно прочитан. К моменту повторного чтения добавлены source-pinned fixture verify_inputs/report readback, exact E0035 ASan runtime hash/bytes, completed sampled-status/5-context/balanced-resume counters и zero-memory-write gate. CFG ставит graph marker перед original command, owned child взят из Popen, diagnostic kill/reap не выдаётся за Game completion. Root дополнительно закрепил post-run gate: минимум два bursts должны иметь actual qagame executable-CODE sites; capture_pending_verification переходит в captured только после source/runtime/resource checks. Frozen implementation hashes и actual runtime results проверяются отдельно; этот MD сам не объявляет runtime PASS. Nearest MAP label остаётся approximate attribution, даже когда code-site gate выполнен.

Initial pre-fix implementation pins, записанные при первом source review. Это superseded draft, не final-tool-match или runtime safety PASS; tools этим review не менялись.

| Tool | Raw SHA256 |
|---|---|
| native_game_wow64_sampler.py | `c85aa98ee2f7ed6803e6305c71dd7114d477b18641711d417892bda83d8c63fc` |
| run_actor_engine_graph_diagnostic.py | `8abfcc1c3530e7ca0b0b557b8ae7f2fa2f686d94d50d2fbd4d2d1b947b5a92f8` |
| wow64_sampling_fixture.c | `a3b05974cff077e4c212ea82b876b819bd3235c4d540157e091570c64cbcbc20` |
| run_wow64_sampling_test.py | `d6f742be45789ddd482b0272bed4fce5bab786605e8241e6bbd744dcdf6d1b55` |

После initial review независимый audit обнаружил allocations между возвратом SuspendThread и входом в защищённый try/finally. Такой exception gap недопустим: fixture-позитивы не заменяют гарантированный Resume. Root остановил только свой owned child PID 14596 по exact image/creation identity **до sampling phase, contexts=0**; исходники и причина сохранены в `live-graph-probe/pre-capture-abort.json`. Это controlled pre-capture abort, не выполненный live diagnostic или GAME failure. Исправление Resume-first/preallocation guard и finite MemoryError-after-Suspend/before-Suspend tests должны пройти свежий selftest до нового capture. Initial hashes выше намеренно не выдаются за исправленную версию; final source/readback добавляются только после нового freeze.

Root должен сохранять raw registers/addresses и unresolved entries, module identities, suspend/resume result/pause duration, actual CFG/command/stop reason и pre/post hashes. Forced diagnostic stop не является normal GAME shutdown, завершённым graph или ASan acceptance. Даже удачный capture не закрывает E0035 автоматически. Source-only limits, sample frequency и wall/CPU целого процесса не являются статистическим profile, per-call cost, прогрессом всех graph nodes или разрешением check elision. Original resources/GSC, frame cadence, callbacks и correctness guards остаются прежними.

Raw source-byte pins повторно сверяются с неизменённым src5aee, без новой широковещательной closure-реконструкции.

| Source | SHA256 |
|---|---|
| gsc_host/g_cod1_gsc_test.c | `e63f50ae92ceff0c905e3cf726bb065b0d7d3b431e51602d7a4c2e3a41ad9fcf` |
| g_cod1_node_graph_stage.inc | `ecd4132a8f63f2978d523d9c6a35f98306766206a7095c79e58a590b7c08c616` |
| g_cod1_node_prepare.inc | `a8f956f0f032a33d097694da1c79a0438dcadb27f817255a35b0456b18350762` |
| g_cod1_path_entity_registry.inc | `6e64b5c0033aeb502089e6addf9fc7e8faae9b2d084f12009249ee590d87dd20` |
| g_cod1_dynamic_path_graph.h | `4015e98f499d320e766d27006038216c7855f4c508dc79dc149a11eb0ac2ede5` |
| g_cod1_dynamic_path_place.h | `86ba9fd5c7e44b315896c1d26f3809a8cbeab962bf20f6a19398386e0dc408b6` |

## Final corrected capture

После исправления exception gap прошёл свежий fixture-v3 selftest, raw report SHA `20e6469cdaeb2da0819be70c330a1eb3696d0d71c5c4a2d0ec27f817575e5683`. Он включает 10 normal contexts, шесть identity refusals до Suspend, preallocation fault с нулём Suspend и post-Suspend fault с обязательной парой Suspend/Resume. Initial abort и initial source pins выше сохранены как superseded evidence.

Final live report связывает следующие неизменные source pins. Source review не заменяет runtime gate, но final [validation summary](validation-summary.json) и [capture protocol](capture-protocol.json) подтверждают 15 contexts в трёх bursts, balanced resumes, отсутствие memory writes и post-run input verification.

| Final tool | Raw SHA256 |
|---|---|
| native_game_wow64_sampler.py | `9486eb6d11a323b923e54f92799bfea43acec8060f0dfd706ae1f1dd358a0c40` |
| run_actor_engine_graph_diagnostic.py | `090630ae3e4c56084573972651dd2c685b95315da8da46985e13260b6fca0b36` |
| run_wow64_sampling_test.py | `b8e0ee7b18656dc9c0701e4e47ae7b7b12f245411d9de517da9c14c963aa9430` |
| run_actor_engine_observer_test.py | `adb2a729d6c2c8cc2e7e43307f5ee5ece3ac2848dfd119c848f8873d93911f55` |
| run_actor_engine_observer_probe.py | `7d99a02026da8f459905dc968185be664fd68d61b8139179713d566824d9b375` |

Owned child PID 11840 был остановлен и reap выполнен после planned capture, не после graph completion. [Actual PDB result](actual-pdb-resolution.json) разрешает 347 GAME address sites / 59 distinct RVA; [runtime boundary](runtime-boundary.md) отделяет actual EIP от return-minus-one candidates и описывает пределы выводов. [Optional ASan PDB result](actual-asan-runtime-resolution.json) использует только actual runtime EIP и matching local PDB. E0036 закрывает diagnostic stage B2B1; E0035 ASan graph acceptance остаётся INCOMPLETE.
