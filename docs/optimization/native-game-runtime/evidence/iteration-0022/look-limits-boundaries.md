# E0024 — state-only Look YAW_LIMITS: границы baseline

Source-only review для NGR-0201, parent `01b285ac34c17784d1d95193b9196d63ff87a5ad`, production src-tree `eae7fc69f713d46159eed88441b5c9c26d36d975`. Производственные изменения, сборки и CPU-измерения reviewer не выполняет. Этот документ сначала фиксирует проверяемые source obligations; runtime verdict публикует root после отдельных проверок.

## Фактический путь и выбранный seam

Обычный [ActorLookInvokeCore](../../../../../src/game/gsc_host/g_cod1_actor_look_host.inc):94–139 проверяет typed request, начинает Look scope и для YAW_LIMITS:124–128 вызывает [ActorGenericTransaction](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc):548–557. Transaction выбирает controller/source broker, затем исполняет полный Core:409–546 с mutator `ActorLookApply` и `C1ALMutation`. [Apply](../../../../../src/game/gsc_host/g_cod1_actor_look_host.inc):64–84 копирует ровно64 Look bytes в arithmetic state, вызывает whole [C1AL14_Limits](../../../../../src/game/bg_cod1_actor_look14.h):1399 и записывает результат обратно в переданный record.

Первый baseline использует реальный Transaction→Core→Apply/Binding и whole original x86 Look arithmetic header на существующем [E0015 fixture](../../../../../tools/tests/actor_setanim_transaction_test.c). Outer LookInvokeCore, LookBegin/Fence и VM/Session marshalling **не исполняются**: полная функция содержит unrelated perception/shoot/traversal/pose providers. Их нельзя заменять успешными fake bodies и затем объявлять настоящий outer handler проверенным. Текущий seam сохраняет реальные GAME layouts, Clone/XAnim/transaction и mutator; controller/source broker, frame/resource readiness и переданный Current остаются явными fixture boundaries E0015.

Warm same-tick record должен быть `used`, с `tick == level.time`, действительными lease/runtime/catalog, без mounted/detached MG и с `cod1NativeAnimEnabled == 1`. E0015 `SAWorld(...,2)` выключает native и для нового baseline недопустим. Даже при native-on actual Core:438–442 допускает direct только Generic/Scripted/Face mutators. `ActorLookApply` не входит в этот набор, поэтому достигаются настоящий Clone:456, stage/private ranges:458 и full-tree validation:514. Вход не должен подменять mutator другим указателем, отключать native или отказываться от проверок ради попадания в dense branch.

## Независимый численный Look oracle

[State layout](../../../../../src/game/bg_cod1_actor_look14.h):12–16 задаёт16 uint32 cells/64 bytes. LimitsRaw:234–327 пишет только limits cells8/9, stamp cell13 и slopes cells14/15. Active/target/yaw/velocity/speed/ready/nodes остаются побитово прежними. Result.count обнулён в Operation:1359, LimitsRaw не вызывает GoalSet; поэтому actual Apply node-command loop должен быть пуст.

| Исходное состояние и запрос | Hand-pinned ожидаемый результат |
|---|---|
| Действительный ready0 state, новые limits30/60, blend `+0`, now1000 | Cells8/9=`41f00000`/`42700000`, cell13=`000003e8`, cells14/15=`461c3c00`; остальные11 cells точная копия input |
| Следующий запрос60/30, blend `+0`, тот же now1000 | Cells8/9 меняются местами, stamp/slopes как выше; остальные11 cells неизменны |
| Оба limit уже равны входным a/b, другие blend/now допустимы | Branch EC71→ED08 возвращает все64 bytes без изменения; это no-op arithmetic, но Core всё равно может clone/commit |
| Исходные limits0/0, stamp0/slopes0, a32/b64, blend `.25`, now1000 | Limits=`42000000`/`42800000`, stamp1250=`000004e2`, slopes=`3e03126f`/`3e83126f`; остальные cells прежние |

Последняя строка выведена из `stamp = now - trunc(blend * -1000)` и точного power-of-two масштабирования literal `0.001f` (`3a83126f`) в исходной x87 sequence. Она не получена вызовом проверяемого helper. При blend0 исходник буквально пишет `461c3c00` в обе slope cells. Дополнительный direct whole-header oracle полезен для широких finite cases, но не заменяет эти независимые pinned vectors и не подтверждает запуск оригинального ENGINE.

Финальный bounded suite закрепляет три numeric cases выше, NaN и negative zero refusal, полный неизменный Look64 при обычном отказе и отдельный direct-kernel FP case. Последний вызывает настоящий `C1AL14_Limits` при четырёх caller rounding modes с masked exceptions, проверяет literal output64, count0, точный x87 control word и MXCSR, включая входной sticky flag, и восстанавливает caller environment до возврата из теста. Это проверка direct kernel, а не outer Look admission; x87 status/register-stack equivalence отдельно не измеряется. Все допустимые границы, Inf, прочие методы и frame advance этим новым suite не исчерпываются.

Outer precision/rounding admission не исполняется выбранным seam: request имеет действительные53/0, но baseline не доказывает отказ LookInvokeCore на других значениях. Публичный borrowed request и private `C1ALMutation.q` в финальном fixture являются разными копиями, как в настоящем InvokeCore; обычная request-fault injection меняет borrowed input, который проверяет Core. Portable-math fallback не добавлен: вне MSVC x86 header намеренно отказывает.

## Полное состояние, владение и rollback

[Clone storage](../../../../../src/game/gsc_host/g_cod1_actor_clone_storage45.h):46–56 сначала копирует record header, затем все numeric nodes и **весь** notify object. `notify.ownerIdentity` сохраняется ровно; нового identity при успешном clone нет. Core:544 увеличивает revision ровно один раз и заменяет owned triple после final fence. Non-Look header fields, lease, runtime/catalog, clock/tick и остальное состояние должны совпадать, кроме документированных revision и ownership pointer swap. На отказе до commit clone/stage освобождаются и прежние Look64 остаются live.

Сравнить все2078 numeric nodes побитово и полный notify object, включая ownerIdentity, serial, generations, pending/pendingTick/flags. Для names фактический [контракт](../../../../../src/game/gsc_host/g_cod1_actor_notify_names.inc):1–4 — полный ordinal domain, но только initialized sorted prefix является owned data. Проверять все2078 логических64-byte name cells через `ActorGenericName`, а также точные prefix bytes/nameCount. Uninitialized capacity tail не является состоянием и не должен обнуляться либо сравниваться как семантический output. Нужны non-empty named/notify sentinels, чтобы нулевой baseline не подменял сохранение данных.

Финальный suite вводит восемь faults на callback1 и callback2: borrowed request, Actor, Entity, generation/lease, revision, reset, Current refusal и map authority. Он закрепляет source-faithful order: callback1 revision bump принимается, поскольку Core снимает revision snapshot после первого Current; callback1 lease/map mutations доходят до callback2 и отказываются на final fence. Остальные ранние отказы имеют один callback, поздние — два. Resource/frame readiness, opaque VM/Session identities не эмулируются. Reset законно уничтожает live tree; suite проверяет это внешнее действие, а не требует выдуманного rollback. Для остальных отказов проверяются полный record header и все owned bytes с единственным явно разрешённым внешним изменением, если оно было введено callback. Cleanup проверяет operation stage/command pointers и отсутствие оставшихся live owned triples/owners.

Простой direct whitelist небезопасен: current Apply сразу пишет `r->lookCells`, а direct Core передаёт `old` live record до callback2 и требует command owner/journal. Source opportunity допускает только будущую отдельную private64 staging/lifetime/commit реконструкцию после baseline, не механическое расширение pointer whitelist.

## Clone, sparse owner и import — разные границы

[ActorXAnimCommitCommand](../../../../../src/game/gsc_host/g_cod1_actor_xanim.inc):268–277 возвращает1 при `edit.owner == NULL`. Limits не создаёт node command, поэтому warmed native dense path не обязан привязать command owner. Core revision увеличивается, тогда как prewarmed XAnim `importedRevision` остаётся прежней. Identity/lease сохраняются; устаревает revision certificate.

Следующий [ActorXAnimAcquire](../../../../../src/game/gsc_host/g_cod1_actor_xanim.inc):92–164 не проходит quick return:115 и выполняет2078-row reconciliation, даже если численные nodes не менялись. Поэтому measured limits-only loop не должен скрыто добавлять Acquire на каждой операции. Prewarm, counted core loop и отдельный follow-up Acquire/import delta именуются раздельно. Если root выберет отдельный workload с per-call import, его scope и параметры нужно закрепить отдельно; нельзя вычитать unrelated timings, чтобы получить «чистую цену клона».

Нужны counts для clone/pool hit/miss, actual allocations/reallocations/free, explicit requested copy bytes, dense validation rows и completed imports/rows. Copy counters не включают автоматически compiler struct assignment или весь memory traffic. Quiet configuration должна не писать hot counters/traces; identical source/workload proof связывает её с counted companion. Сборка, full state/refusal cases и ASan предшествуют CPU/wall/memory1/32owner series. Собственные heavy jobs не запускаются во время формальных измерений.

## Независимая формула explicit copy requests

Для принятого hot-loop запроса с двумя initialized names, готовым MG map cache и warmed clone pool исходник даёт следующую формулу. Это количество вызовов interposed `memcpy` и сумма переданных им размеров; compiler assignments, `memset`, assembly stores и физический трафик сюда не входят.

| Участок actual source | Calls/op | Requested bytes/op |
|---|---:|---:|
| Core:421/426 — borrowed request, Actor, Entity snapshots | 3 | `584 + 13376 + 3128 = 17088` |
| ActorGenericMGMap:259 — ready cache `[2][25]` unsigned | 1 | `2 * 25 * 4 = 200` |
| Clone:56 — nodes, весь notify, initialized names prefix | 3 | `2078 * 32 + 58208 + 2 * 68 = 124840` |
| ActorLookApply:65/84 — state, scalars, vector, result state | 4 | `64 + 12 + 12 + 64 = 152` |
| C1AL14_Limits:1399 — scalar bit inspection | 3 | `3 * 4 = 12` |
| C1AL14_StateValid:16 — input и output по одному разу | 2 | `2 * 64 = 128` |
| C1AL14_Operation:1357 — a/b/blend/yaw bit inspection | 4 | `4 * 4 = 16` |
| Operation:1359 — frame.nodes | 1 | `12` |
| Operation:1363 — actor state, now, entity yaw | 3 | `64 + 4 + 4 = 72` |
| Operation:1391 — arithmetic result state copyback | 1 | `64` |
| **Всего** | **25** | **142584** |

`C1GANotifyState`58208 выводится из2078 flags по8 bytes, nameCount4, alignment padding4, двух uint64 arrays по2078, serial/ownerIdentity16 и pendingTick2078*4. Независимая проверка той же величины из фактического clone layout: `266008 - 2078*68 - 2078*32 = 58208`. Поэтому clone requested bytes124840 не равны ни full allocation266008, ни nodes-only66496. У `C1AL14_Operation` с YAW_LIMITS отсутствуют vector/eye/weights copies и command-loop copies: переданы NULL, result.count0. Request formation в новом fixture происходит после `#undef memcpy` и этими hooks не считается, хотя остаётся внутри whole-child CPU interval.

Три successful snapshot allocations запрашивают17088 bytes/op; warmed pool clone не выделяет новый block. Три non-null `free` освобождают request/Actor/Entity snapshots. Старый owned triple возвращается в свободный pool slot, а не вызывает heap free; поэтому `frees` не являются общим leak balance. Для N accepted hot-loop операций формулы дают25N calls,142584N copy bytes,124840N clone copy bytes,3N successful allocations/17088N requested allocation bytes и3N non-null frees. Эти source formulas отдельно сопоставляются с counted receipts; frozen validator закрепляет path counts, а для positive byte/free fields проверяет тип/неотрицательность, не выдавая это за самостоятельное доказательство формул.

## Следующий ограниченный private64 proof

Следующий самостоятельный этап — доказать возможность private64 proposal **только** для `m.frame == 0`, `method == YAW_LIMITS`, существующего native-on same-tick record без mounted/detached MG. На этом этапе не требуется менять production. Нужна карта всех reads/writes/external calls от source admission до commit и дифференциальная проверка private64 proposal против exact dense baseline: готовность0/1 с действительными nodes, literal/unchanged limits, допустимые конечные границы и отказы, callback1/2 mutation/reset/reuse, revision overflow и чужой owner. Readiness1 не даёт права запускать Step либо менять configured nodes.

Критерии доказательства: arithmetic возвращает count0 на каждом принятом запросе; до окончательного fence live Look64, все nodes/notify/names и revision остаются прежними; private proposal защищён range guard через реентерабельный Current; после внешнего callback нельзя использовать освобождённый notify/tree или certificate старого lease/epoch. Final fence сохраняет действующий order request/Actor/Entity/lease/map/cancellation/revision проверок, включая принятие callback1 revision bump. На отказе остаются только явные внешние side effects. Успех публикует ровно64 bytes и один revision increment после всех проверок, не меняет owned triple, notify identity и остальные header fields.

Первый будущий кандидат должен сохранять прежние full-tree validation, MG/resource/frame guards и fallback для остальных путей: удаление clone и удаление этих проверок — разные обоснования. Отсутствие node commands само по себе не доказывает валидность существующего дерева. `ActorXAnimAcceptMetadata` также не добавляется автоматически: обновление sparse owner certificate и устранение следующего import требуют отдельного доказательства. Для изоляции первого изменения baseline semantics сохраняет прежний stale importedRevision и отдельно проверяемый follow-up Acquire. Простое расширение direct whitelist остаётся отклонённым подходом. Public ABI/shared client interfaces не нужны для этого proof.

## Состояние review

Source review завершён для [C fixture](../../../../../tools/tests/actor_look_state_test.c) SHA256 `d8c78b61ece1aaecf78d27b9627c10b482f70f7c1fe0792793a3e77f5fdecdda` и [generator/validator](../../../../../tools/tests/run_actor_look_state_test.py) `9448bdef8268acbfa0ab11a9bfd38cc8567d7cb9c4a8ad529dd9eb7db15c86df`. Source verdict — допускаются freeze и отдельная runtime acceptance; reviewer сборки и CPU jobs не запускал. Ранний dev result23 superseded новым24-case source, поэтому не является runtime приёмкой финального FP case.

Generator доказывает обратимость **финального** compiled scaffold в raw E0015 fixture после удаления одного transparent predicate observer, обратной relocation существующих quoted includes и возврата main name. Отдельно обратим callee-only observer в полном Core. Binding/Apply extracted bodies сверяются после записи/readback; whole arithmetic header входит без изменения. Manifest хранит actual compiler command, actual primary C, final fragment hashes, raw-source hashes и compiler include dependencies. Parent E0015 manifest явно помечен как intermediate generation до Look observer; его старый command/fragment hash не выдаётся за финальный compiled input. Request size закреплён как584, реальные Actor/Entity/header/Look/clone layouts также pinned.

Все32 owners проверяются после завершения всех32 calls, чтобы поздний cross-owner write не скрывался предыдущей проверкой. Happy-state oracle сравнивает все2078 nodes, полный notify, все2078 logical names и initialized prefix, Look64 и остальные record/Actor/Sentient/Entity bytes. Это семантический oracle, а не сравнение unowned name capacity tail. Quiet alias убирает горячие counter writes; canonical observer прозрачно вызывает прежний predicate и считает requested rows, не физические reads.

[Baseline driver](../../../../../tools/tests/benchmark_actor_look_state.py) проверен source-only: использует тот же typed validator/build identity; counted companion, отдельный calibration pilot и alternating1/32-owner rounds описывают два workloads одной production revision. Formal quiet series отказывается принимать child CPU intervals меньше1с. CPU/wall/peak memory относятся ко всему child: resource parsing/setup, prime, request formation/loop/checksum, полный final oracle, отдельный follow-up reconciliation и cleanup. PK3 extraction выполняется до child. Это baseline, а не A/B candidate и не изолированное измерение clone.

[Adversarial protocol script](../../../../../tools/tests/verify_actor_look_state_protocol.py) SHA256 `c6ec356dcd84d803240eccc73e996faeea3c37735f8d121f4760c69f8d8c7e4f` проверен source-only. Typed receipt mutations отделены от настоящих CLI exit2 children; default functional exit0 должен быть отвергнут benchmark driver как wrong protocol, отдельный wrapper доказывает отказ при stderr, а private scratch manifest mismatch должен остановить driver до asset context/child. Failure reports и удаление временных оригинальных assets проверяются явно. Script не меняет frozen C/validator/driver или retained binaries. Runtime verdict и соответствующие logs принадлежат отдельному root-run протоколу, не данному source review.

Ни source clone reachability, ни старые SETANIM dense numbers не измеряют цену Look. Full Look outer admission, active Look Step/pose, MG/detached, frame advance, notetrack delivery, campaign и полный SV tick находятся вне первого state-only baseline. Public GscActorLook ABI, shared arithmetic/kernel, client DObj/camera, renderer, оригинальные GSC и simulation50мс/20Гц не меняются.
