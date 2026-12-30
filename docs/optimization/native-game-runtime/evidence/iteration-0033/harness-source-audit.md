# E0035: frozen observer harness source audit

**Source review CLEAR.** Этот документ проверяет исходники и объявленную границу доказательства. Он не сообщает ещё не перечитанные native/runtime результаты и не выдаёт source branches за выполненное покрытие. Аудит не запускал builds, ENGINE или native tests; production/test files не менял. [Source boundary](source-boundary.md) описывает actual ENGINE route; [acceptance](acceptance.md) остаётся критерием финальной приёмки.

Frozen files повторно прочитаны по raw bytes:

| Файл | SHA256 |
|---|---|
| [Observer C](../../../../../tools/tests/actor_engine_observer.c) | `059c947e3c091558302cd4e2311c825704320c64991ef118226b410e846ebded` |
| [DLL builder](../../../../../tools/tests/run_actor_engine_observer_test.py) | `adb2a729d6c2c8cc2e7e43307f5ee5ece3ac2848dfd119c848f8873d93911f55` |
| [Forwarding C](../../../../../tools/tests/actor_engine_observer_forwarding_test.c) | `cb35b8b292abfbb1f7968b8451dd3b2c7e39bad9f290a622c7e75a41976a3f12` |
| [Forwarding runner](../../../../../tools/tests/run_actor_engine_observer_forwarding_test.py) | `cec14bc9f5816df0e7b56f44d3fc0d2b993af1222bc36597cfdd54a3c21eca80` |
| [Actual ENGINE launcher](../../../../../tools/tests/run_actor_engine_observer_probe.py) | `7d99a02026da8f459905dc968185be664fd68d61b8139179713d566824d9b375` |

Все пять файлов LF; три Python sources синтаксически разобраны AST без их исполнения. [Census](source-census.json) дополнительно независимо перечитан по actual source line spans: все 71 normalized body hashes в 23 files совпадают, включая выбранный raw GenericPresent/lease closure. Это не повторное выполнение E0034 и не новая compilation этих тел.

## Actual entrypoint и provenance

Выбран generated DEF с двумя exports: `dllEntry` и `vmMain=ObserverVmMain`. Actual `g_main.obj` и его `vmMain` не переименованы и не переписаны. Новый wrapper имеет точный x86 QDECL command плюс семь int signature и напрямую вызывает original fixed-arity vmMain для всех normal/unknown commands. Только exact `ngr_observer_state` перехватывается. Другой console command получает дополнительный чистый trap_Argv read, затем прежние arguments/return; это не identical trap trace.

Builder реконструирует compile/link recipe, сохраняет соответствующие plain/ASan E0033 GAME objects и fresh observer object. GAME source не компилируется заново. Actual Source/Includes capture должен связать observer/header bytes с compiler input; object/DLL/map hashes, PE32 exports и symbol-owner/RVA проверки связывают exported vmMain с новым ObserverVmMain, внутренний vmMain с actual g_main и dllEntry с actual g_syscalls. Оба vmMain RVAs должны различаться. Generated DEF проверяется не только по text: raw SHA256 и byte count закреплены, включая отказ от незаметного LF→CRLF изменения.

Реконструкция normal forwarding unit включает **все три команды**: proxy compile, main compile и link. В этом отдельном unit только ссылка wrapper TU на vmMain macro-alias направляется в `ObserverForwardSpy`; actual GAME vmMain остаётся в linked GAME objects. Это явный ABI spy, не actual ENGINE startup. Intended matrix — 65 varied eight-word calls и bit-preserving int returns, пять malformed private-command refusals и один actual public cold-state observation. Никакой GAME_INIT/warm state этим spy не исполняется и не имитируется. Source-derived GAME_CONSOLE_COMMAND равен 9 в текущем [g_public.h](../../../../../src/game/g_public.h#L483), совпадая с independent Python checksum packet oracle. Исполнение/число успешных cases устанавливаются отдельными raw native receipts, не этим review.

## Public reads и extent

Observer использует настоящие Capture/SameAllocation-backed refs, EntityHost.validate, EntityCollectionReady, CollectReservations, ReadPool, LeaseCurrent, ReadLease и raw GenericPresent. Нет Reserve/defaults/native-data initializer/model loading/GetEye или manual entity/private Actor/Generic/mapflag writes. Static ObserverWork — caller-owned output workspace, не GAME-owned state.

EntityCollectionReady — чистый `EntityCollectionContext(epoch,count)`: actual ready/active/map/profile/current epoch/count и spawning guards, без provider/trap/write. Дополнительные normalized body hashes вне 71-row census: Context [line 1181](../../../../../src/game/gsc_host/g_cod1_entity_host.c#L1181) `ef7d1c930d659c51805a15334b6f591d5f7aaaea18c94420538a2aef896ad6ba`; public [line 1190](../../../../../src/game/gsc_host/g_cod1_entity_host.c#L1190) `6813841b28dfcb2585f85efddb879c5b87f3006d3d30750830188efff9a6c0cd`. Их source file raw hash уже закреплён census. GenericPresent сохраняет −1/0/1 и не выдаётся за Face/clock/GetEye ready; точные более узкие ActorGoalLease preconditions описаны source boundary.

Count проверяется до сканирования: 0..MAX_GENTITIES 1024. Две отдельные arrays refs/validate изначально обнулены; Capture сохраняет canonical source identity, не foreign pointer. CollectReservations получает capacity 32 и отдельный count; отказ публикует lease_count −1 и пустые rows, а не успешную пустую коллекцию. Pool refusal также остаётся −1. Каждый ReadLease before/after начинается с memset local snapshots, затем сравниваются все public snapshot bytes. В конце повторно снимаются и сравниваются full public pool, reservation initialized prefix, ref/validation arrays и map epoch/count/profile/ready observations. **Extent ограничен этими публичными копиями**, не всем GAME/ENGINE, mutable cache contents или campaign state.

Raw DObj present/busy/model/topology поля берутся только из успешного public lease snapshot; при отказе они −1. Actor initialized=false, DObj absent или GenericPresent0 остаются законными наблюдениями и не исправляются для положительного warm результата. Все queries/equality checks заканчиваются до первого print callback; function pointers/private borrows не удерживаются через запись лога. Guard observing защищает private observer command от повторного входа; это не универсальный lifetime certificate через произвольное DLL unload.

## Capacity и wire

JSON полностью собирается в 16,384-byte buffer; append отслеживает remaining capacity и при переполнении выдаёт отдельный output_capacity refusal. Арифметический верхний предел текущего source-admitted формата при 32 rows, максимальной ширине unsigned32/64 values, label 32, build-ID 64 и 63 map bytes с шестисимвольным escape — **10,784 bytes включая prefix/newline**. Это source arithmetic, не исполнение 32-actor runtime case. NUL также помещается.

Print chunks не превышают 3000 bytes плюс NUL. Настоящий G_PRINT вызывает Com_Printf("%s",...), где [MAXPRINTMSG 4096](../../../../../src/qcommon/common.c#L59). Следовательно отдельный chunk не усекается этим лимитом. Newline добавлен только в конце готовой строки. Parser обязан собрать фактически сохранённый console JSON; возможный interleaving/missing fragment не считается удачным результатом по одному exit0.

Оба JSON parser paths отклоняют duplicate keys на всех object depths. Forward runner требует exact seven marker order REFUSED×5→STATE→FORWARDING до JSON extraction, exact schema/types/identity/checksum. Actual launcher требует ordered non-nested selected map BEGIN/END, completion после последней карты, STATE→REFUSED→REFUSED→STATE внутри map segment и отсутствие extra receipts снаружи. Per-map label/mapname/build-ID, capacity 32/36, ascending unique actor indices, unique slots, generation/serial widths, pool/collection accounting и raw DObj/refusal domains проверяются. Native private commands и typed parser negatives являются отдельными видами проверки.

## Реальный launcher и оставшаяся приёмка

Launcher загружает pinned actual ENGINE E0029 reference и предназначенную observer DLL из нового isolated runtime/cwd. Generated config использует настоящие FS/CM/entity/model/spatial/graph services и original 16 PK3, которые хешируются до/после; payloads не копируются в evidence. General и legacy-reference profiles закреплены exact key/value mappings и raw published profile hashes; arbitrary authority/FS overrides не принимаются. Legacy-reference разрешён только в исходном Training domain, не расширяет production special cases или поддержку другой карты.

Command line проверена против 1024-byte WinMain bound; process hidden с finite wall watchdog, kill/wait/handle cleanup и retained logs/status/accounting. ASan profile копирует и пинит compiler-matched runtime DLL в application directory. Это sanitizer-built GAME/observer lane с accepted **несанитизированным ENGINE**, не whole-process instrumentation claim. Default CRT по-прежнему описан compiler/linker/LIB context, без отдельных library byte pins.

Любой graph result регистрируется отдельно. Command handled 1, exit0, prepared graph или valid public allocation ещё не означают RUNNING Session/player startup/warm GetEye. General-profile pre-SS_GAME refusal и successful source-admitted reference run нельзя объединять в один успешный across-map результат. Между native DLL reloads epoch может снова стать 1; launcher связывает ordered map/label/binary receipts, а не переносит old GAME leases или host pointers.

До финальной приёмки нужны фактические frozen DLL/forward builds, actual ENGINE receipts и честные per-profile outcomes, restored input tampering/CLI protocol, compiler/object/export/map/source closure и independent final artifact readback. Этот source audit не устанавливает runtime count, speed gain, full tick, campaign, player/Session или warm provider authority.
