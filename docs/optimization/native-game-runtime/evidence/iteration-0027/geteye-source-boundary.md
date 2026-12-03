# E0029 — GetEye full-snapshot equality boundary

Iteration0027 / NGR-0114. Read-only review на parent `cbf730dab5f914e8b3a469a635d28ebc18bfaa4a`, src-tree `f0c1edaf5900c40a11e7094f2b9f03e78fa92554`. Native jobs/замеры и production edits reviewer не выполнял. Control Look-host raw SHA256 `db480a7840bfd9a4b56dced282fee7669af297972adc488f809c078078e1be39`; существующий exact header — `e413b46cf9cd1da89cdf380df8706f198c13e1078967b6a313eea0af0cd1d1cf`.

## Почему этот незакрытый участок

Historical prior E0028 содержит GetEye801 calls на285 выборочных тиках:1,200748мс instrumented scope/tick, из них ownership0,844186мс; GetTagAngles300 calls/0,361299мс. Это не текущий CPU профиль и не распределение стоимости отдельных comparisons. Source GetEye всё ещё использует два больших CRT equality predicates в `ActorEyeSnapshots`, тогда как FACE Current и принятый E0018 Core уже используют actual R242 backend. Новое основание для отдельного опыта — E0018 проверил этот backend на **тех же** actual Actor13376/Entity3128 spans и получил измеримый эффект в другой операции. Его процент не переносится на Eye. [Historical prior](../iteration-0026/historical-cost-priority.json) · [E0018 source/backend proof](../iteration-0016/exact-fence-boundaries.md)

E0004/E0005 завершили Eye adapter/matrix domain и устранили неиспользуемое вычисление angles, но не меняли snapshot comparisons. E0006/E0008 были group/cache и Current/Fence baselines. Rejected E0007 обходил warm zero-plan в `ActorGroupQueryBones`; новый опыт не меняет готовность кости либо cache. E0014 устранил private duplicate composition, принят только ARCHITECTURAL_ONLY, speed gate не прошёл; его не следует повторять. [E0005 patch](../iteration-0003/candidate.patch) · [E0007 rejection](../iteration-0005/decision.json) · [E0014 decision](../iteration-0012/decision.json)

Поиск по текущим docs/patches и доступной all-ref Git history не обнаружил прежнего принятого/отклонённого Eye exact-backend proposal. `git log --all -G 'R242ExactATRBytesEqual\(&s->(actor|body)' -- src/game/gsc_host/g_cod1_actor_look_host.inc` пуст; история ActorEyeSnapshots ограничена initial port и E0005 matrix-origin commit. Это не повтор отрицательного эксперимента.

## Ровно два выражения

В [Look host:165](../../../../../src/game/gsc_host/g_cod1_actor_look_host.inc) допускается заменить только:

```c
!memcmp(&s->actor,cod1Actors+c->lease.actorIndex,sizeof(s->actor))
/* -> */ R242ExactATRBytesEqual(&s->actor,cod1Actors+c->lease.actorIndex,sizeof(s->actor))
!memcmp(&s->body,g_entities+c->entity.slot,sizeof(s->body))
/* -> */ R242ExactATRBytesEqual(&s->body,g_entities+c->entity.slot,sizeof(s->body))
```

Boolean equality не использует ordering/sign CRT результата. Порядок `ActorLookScope → Actor equality → Entity equality` и `&&` short-circuit сохраняются. Header, signatures, layouts, callbacks, request/ref/lease comparisons, Matrix/World math и GetTagAngles path не изменяются.

Successful ActorEyeInvoke имеет три явных Snapshot sites: перед PreparePose, после Matrix/последнего Fence (:203) и непосредственно перед output publication (:206). Каждый по-прежнему проверяет весь Actor13376 и Entity3128, включая padding, unused fields и pointer representations. Это49,512 logical span bytes/query на стороне каждого сравниваемого образа, **не** CPU attribution/physical RAM traffic. Полный capture16,504B, одна malloc/free, все три sites и их порядок сохраняются. Сужение snapshot, устранение проверки, cache/certificate либо lazy recapture не входят в этот кандидат.

## Доступность backend и lifetime

[Entity host:1464](../../../../../src/game/gsc_host/g_cod1_entity_host.c) включает TurretHost; [TurretHost:128](../../../../../src/game/gsc_host/g_cod1_turret_host.inc) включает TurretAnimationHost, где первая строка подключает exact header. LookHost идёт позже, EntityHost:1488. Backend уже присутствует также через generic tree/includes. Новый include/export/shared/client interface не нужен. Actual Eye fixture подключает тот же header через `actor_float_query_test.c:11`; его QueryExact alias снимается :223 до компиляции Eye bodies. Нельзя случайно подменить новые calls локальным `!memcmp` shim.

ActorLookScope сначала подтверждает busy/cancel/serial/epoch/time/map/resource, external source/private/content и полный current lease. Только затем следуют snapshot reads. `cod1Actors` и `g_entities` — bounded static arrays; saved indices прежние, deletion/reuse не освобождает память этих массивов и по-прежнему отвергается authority/bytes guards. Heap snapshot жив от capture до done/free. `cod1ActorLookOperation.stage=s;bytes=sizeof(*s)` и [ActorLookPrivate:16](../../../../../src/game/gsc_host/g_cod1_actor_look_host.inc) продолжают защищать весь allocation через внешние callbacks. Нет нового borrowed pointer, срока жизни либо private range.

[R242 backend](../../../../../src/qcommon/cod1_exact_bytes_r242.h) читает все valid bytes, не выходит за span, не пишет inputs, не вызывает GAME/ENGINE/provider/GSC и не выделяет память. SSE/AVX operations здесь integer; rawNaN/±0/padding сравниваются как байты. Lazy CPU capability cache существующий и не меняет GAME owner. Actual E0018 focused proof охватывал cold dispatcher, SSE/availableAVX, all-byte/bit differences на этих sizes, alignments/tails/guard pages и x87/MXCSR. Non-AVX hardware dispatch/non-vector compile остаётся прежней отдельной границей.

## Минимальная самостоятельная приёмка

1. Control/candidate собираются из actual source, единственный production diff — эти два predicates; helper/header bytes неизменны. Exact whole-file reverse proof, final compiler source/includes/binary manifest и отсутствие equality shim обязательны.
2. Existing E0004 actual ActorEyeInvoke, Goal/Look helpers, full GAME layouts, трёх Matrix fixture routes и834 cases выполняются свежими. Они проверяют выбранные Actor/Entity byte mutations, deletion/reuse/reentry, callback false, no-output-on-refusal, FP и bitwise replies/trace. All-byte/bit/tail/padding domain относится к неизменённому E0018 focused backend proof; новый exhaustive all-byte integration sweep самого Eye caller здесь не заявляется. Source/site counts не заменяют эти oracles.
3. Quiet binaries не пишут observation counters. A/B и B/A на face/turret/unmounted используют одинаковый workload и snapshots. Объявленные root gates: median paired CPU≤−3% **в каждой** route,≥6/8 wins каждой и memory≤control maximum+1MiB; иначе restore только двух expressions. ARCHITECTURAL_ONLY fallback отсутствует. Counted receipts подтверждают сохранность allocation/capture, Scope/lease/current/provider counts и трёх comparisons sites.
4. Canonical repeats, quiet semantic и MSVC x86 ASan, central regression и full GAME/прочие модули после принятого существенного patch. Full source build включает всех consumers; существующие provider/resource suites сохраняют собственную область приёмки.

Existing adapter fixture подменяет Matrix providers и broad storage/VM/FS/clock authority. Он способен независимо проверить этот pure equality patch, но не утверждает исполнение настоящего FACE/Turret/Unmounted provider chain. Полный Current/Fence chain, resource cache, XAnim reconciliation/source-pose и blocked campaign/player/pose routes остаются в NGR-0104/P0/P6; E0006/E0008 resource/controller baselines не складываются в такой runtime. GetTagAngles требует angles по semantics, перенос translation-only E0005 на него не обоснован. Без новых текущих данных нельзя объявить ни snapshot comparisons, ни broad range scans наибольшим CPU consumer всей игры. Предложенный участок — ближайший независимо проверяемый production experiment на самом высоком historical native prior, не готовое ускорение/full-tick/gameplay acceptance.

## Review actual patch и frozen tools

После control builds root применил patch только в указанном Look function. Независимая normalized whole-file проверка candidate→control вернула **точный** HEAD Look source при замене только двух выражений. Candidate src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a`, production diff SHA256 `28c4498a30d76079426a56922f4b8688563aea8b14f38d8ab43ae63b3143fa33`; header не изменился. [Actual source receipt](candidate-source.json) · [Patch](candidate.patch)

Read-only проверены новые `run_actor_eye_snapshot_test.py` и `benchmark_actor_eye_snapshot.py`. Для всех шести final control/candidate canonical/quiet/ASan directories девять manifest bodies независимо сравнены с actual HEAD control/current candidate function extraction и найдены ровно по одному разу в реальном compiled fragment. Main/include substitutions полного Eye834 fixture сняты в памяти до exact старого C source. Весь generated primary совпал с его manifest text; он подключает actual exact header, не делает production overlay и только публикует receipt после прежнего main. `verify_inputs(False)` прошёл для всех шести retained builds; у каждого159 actual compiler inputs, включая header, float fixture и8 обязательных generated headers/fragments.

Driver проверяет actual-source side/body/source base/compiler inventory, counted formulas, independent checksum и нулевые quiet counters. Formal pairs —8AB/BA каждой из трёх routes; CPU≥1s каждого child, paired median≤−3%, wins≥6/8 и maximum WS/pagefile≤control maximum+1MiB каждой route. Никакой aggregate либо ARCHITECTURAL_ONLY обход failed cell не предусмотрен. Source review blocker не найден. Это не результат ещё не завершённых functional/performance/full-build/graph gates.
