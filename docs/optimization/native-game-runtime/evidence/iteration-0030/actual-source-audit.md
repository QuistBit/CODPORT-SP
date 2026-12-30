# E0032: actual source и замороженный harness

Это исторический аудит **испытанного, затем отклонённого** кандидата до восстановления. [Финальное решение](decision.json) — REJECTED; [restoration](restoration.json) подтверждает возвращение production к `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a`. Встроенный source verifier относится к моменту присутствия candidate `53ac76…`, а не утверждает его наличие в принятом checkout после восстановления.

Независимый source review CLEAR для ограниченного кандидата. Parent `ad0f2c0a984a20f002717a0b96f7a81bf7b4545f`, control src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a`, actual candidate src-tree `53ac76c77863e305218eb77927a229fbf0c9f8b3`. Здесь проверены source/readback и устройство конечных проверок; это не итог CPU-серии или production acceptance.

## Actual diff и обратное доказательство

[Повторяемый source proof](actual-source-proof.json) содержит полный pure-read Python verifier и его SHA256 `893f255e5feeccb78e3abc3bcb2c3d6634e30a36af854f9c264b5e2eec38d490`. Он не запускает native child и не меняет source/index/ref. Lossless [control readback](control-source-readback.json) восстановлен в памяти, raw CRLF hashes совпали; единственная нормализация CRLF→LF дала точные HEAD blobs. Фактические candidate bytes нормализуются к staged blobs и названному candidate tree; diff этого tree от control содержит ровно два согласованных source files. Unstaged/untracked production additions не обнаружены.

| Actual source | Raw candidate SHA256 |
|---|---|
| [face_host](../../../../../src/game/gsc_host/g_cod1_actor_face_host.inc#L65) | `e6cd104adc51e4f0a214ce2359b6d58e71109045f24e0f0c3abab79fd0955244` |
| [face_tags](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L214) | `d2e95c590a17c1c0ef83a0fca8c916ed79a3c2b2b2546f9a1732e2ae39e90888` |

Production diff SHA256 `899d5b5d7c6b1c15ac5385e8b67cfcc480108dbdcf8fd224a9a8f3c06ca00158` совпал с [applied receipt](candidate-source.json). Whole-file reverse удаляет два новых static helpers, раскрывает одну private GF branch и возвращает общий numeric span/его locals в public function. Оба файла после этого побайтно равны control LF. Scripted/source-pose/jumper branches, resource/FS/cache/QueryBones, все последующие fences и public headers не менялись.

`ActorFaceUnmountedProjection` переносит исходный numeric span точно, с перечисленными механическими заменами: saved value→const pointer, live published argument вместо прежнего выражения и `goto done`→`return 0`. Сохраняются порядок weighted-leaf membership (current **или** goal), ordinal/name/parent checks, 56 entries, нулевые хвосты 98/42 и полный `C1AFU14_Nodes`. Дополнительные published/nonnull/header guards следуют из прежних GenericPresent/ReadOwnerCurrent preconditions. Это не новый numeric алгоритм и не новый FP arithmetic; source сохраняет прежние FP comparisons/copies. Directed-rounding или hostile-FPU runtime всей новой композиции этим аудитом не объявляется проверенным; обычные full-output finite сравнения выполняются component workload.

## Private lifetime и public API

Actual [private adapter](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L214) используется только в non-scripted/sourcePose0 [Matrix branch](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L254). Он не вызывает callbacks, FS, Acquire/import или allocator. Borrowed input уже прошёл GF admission; собственные локальные outputs имеют typed private lifetime, описанный в [source boundary](source-boundary.md). Доказательство предполагает валидные живые objects/private extents и не распространяется на fabricated/dangling/future-stack pointers или raw corrupt metadata.

Сохранены busy ранний отказ, fresh GoalLease/полное lease equality, GenericPresent/epoch, tick, notify, полный header-before-notify identity, Actor/Entity snapshots до/после projection, time/epoch/cancelled/FaceReady и staged publication. Snapshot существует только до первого внешнего FaceTagFence. ClosureView получает actual published row после header validation, а не сохранённый shallow header. Все внешние fences остаются прежними; новый допуск нельзя переносить через них.

При admitted entry записываются busy=1/cancelled=0; все success/failure exits очищают ровно прежние stage/notifyStage/nameStage pointers+sizes и busy. Proposal/command fields не стираются общей очисткой. Новый adapter не владеет borrowed snapshots и не освобождает их. Публичный [UnmountedSample](../../../../../src/game/gsc_host/g_cod1_actor_face_host.inc#L84) сохраняет исходные buffer/private/alias guards, обе malloc/capture, оба произвольных Current, порядок проверок и output/cleanup; exact reverse это проверяет целиком.

## Замороженные тестовые inputs и границы

Проверены новые C SHA256 `788b15df93f7f1cafa52406a4b14a784024fd7f8e377b1bf11b66847528cafe4`, runner `6f6fe3b9e2e2e31f240478978972c687bae03d841cc4d3f48df171b5043ad803` и [driver review](driver-review.md). Frozen E30/E31 не редактировались. Runner сохраняет обратимые source transforms, actual helper bodies/hash, обязательные final compiler Includes и source-primary identity. Derived source-chain checker перенаправляет только final sample/face fragments; ancestor manifests — generation provenance, не выдуманные ancestor compiler dependencies.

30 новых public cases дополняют 12 inherited E31 cases. Public outputs сравниваются всеми 98/42 float bytes, отказы оставляют sentinel unchanged, callback counts и typed hashes строго закреплены. Проверены false в обоих sites, Actor/Entity/revision mutations в обоих sites, notify pointer, generation/epoch/cancel/ready, borrowed input/identity/time, tick mismatch, output alias, null input, stale lease, weighted coverage, name/parent faults и recovery. Owner32 case проверяет outputs каждого owner; full owned-state equality заявлена только для owner0 и initialized name prefix, не для всего мира. Повреждение immutable names/parent исследуется при NativeAnim0; оно не доказывает допустимость corrupted native topology.

Два malloc refusal cases исполняют отдельный diagnostic экземпляр **точного actual public body**: меняется только имя определения, malloc/free перенаправляются вокруг его явного include. Manifest проверяет reverse к actual public fragment и наличие diagnostic include в final sourceDependencies. Эти hooks не находятся в normal helper/hot workload; benchmark CLI не вызывает новые diagnostics и отвергает diagnostic receipts. Публичные malloc отказы не подменены прежними E30 Eye/GF или Resource allocation cases.

Case29 точно обозначен `owner_payload_teardown_fresh_world`: callback исполняет actual XAnimRetire/GenericFreeOwned leaves и clear header как defensive payload fault, затем `BFBWorld` восстанавливает fixture. Это **не вызов полного GenericRetire**, не entity delete/slot reuse и не сохранение того же мира. Исправленные receipts содержат 29 same-world recoveries и одну fresh-world recovery; owner0 exact-state flag для этого case false. Первые controls с неточными labels отмечены [SUPERSEDED](development-attempts.md), replacement final-v2 используется для приёмки.

Новый-only inherited `production_changed` receipt соответствует candidate macro; control/candidate semantic comparison может нормализовать только эту объявленную metadata разницу, source/build-ID и ожидаемые счетчики. Numeric/return/callback/state поля не нормализуются. Actual source/quiet/counter/runtime/ASan и отдельные predeclared performance/full-build/graph/collector gates остаются обязательными перед принятием.
