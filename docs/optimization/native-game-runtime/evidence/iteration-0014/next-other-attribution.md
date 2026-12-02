# NGR-0107: точное уточнение native SETANIM other

[E0016 принят](decision.json) как ACCEPTED_ATTRIBUTION: [96 children](validation-summary.json), восемь пар во всех шести cells, CPU overhead и stability gates PASS. Во всех cells `other` крупнейшая категория8/8. В native cells её median instrumented wall — 10,81–11,82 мкс/sample, доля54,92–67,19%. **Она включает bookkeeping** и не является именованной GAME функцией, чистым GAME временем или CPU. [Raw reading](attribution-reading.json) отдельно сохраняет native bookkeeping2,266–2,306 мкс/sample, 19,5–20,84% other; его не вычитают для получения «GAME CPU». Allocation count и три capture malloc не разрешают production optimization. [Полные исходные данные](paired.json)

Следующий конечный шаг — уточнить только `other` successful same-tick ordinary/specialized Invoke/Core на прежних inputs. Это fixture-only observation, без production patch, без изменения исходных GSC и без расширения на VM/Session/MG/advance/campaign. Контекст исходного аудита — parent `317433eff6f7db6f8fd769bbcb36f08f5707fc55`; следующий запуск pins опубликованный E0016 commit/manifests.

## Что действительно осталось в other

| Actual source | Работа в warmed direct scope |
|---|---|
| [GenericBuild:189](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc#L189) | Cached epoch/receipt + fixture TurretAnimationBanks. Нет ATR parse/build на каждой query. |
| [Core:424,427–431,519–523](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc#L424) | Два lease captures/checks; после двух current callbacks — полные actor/entity/request/ref comparisons, old header/runtime/catalog/revision checks. Только actor/entity comparisons запрашивают2×(13376+3128)=33008 байт/query; request ещё2×992. Это объём, **не CPU attribution**. |
| [MGMap:259; Core:432–435](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc#L259) | Cached200-byte map copy и scan8 turret slots. Полные 50 name/ordinal lookups уже исключены готовым map cache. |
| [Core:438–449](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc#L438) | Direct eligibility, fixture ordinary/provider selection, specialized preflight, cached Acquire, names certificate и mutator preflight вокруг profiled journal_stage. |
| [Acquire:115](../../../../../src/game/gsc_host/g_cod1_actor_xanim.inc#L115) | Imported revision hit. Первый Acquire находится в other, второй внутри journal_stage; steady import=0 уже принят counters. Нельзя приписывать other full2078 import. |
| [NamedPending:30](../../../../../src/game/gsc_host/g_cod1_actor_named_notify.inc#L30) / [NamesCurrent:282](../../../../../src/game/gsc_host/g_cod1_actor_xanim.inc#L282) | Certified ClosureView устраняет pending scan2078. NamesCurrent идёт только по live name prefix, в workload prefix пуст. Dense/uncertified fallback остаётся другим случаем. |
| [Core:525–529](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc#L525) | Даже unmounted/no-detached direct query проверяет50 mapped MG ordinals через C1XAnimRead, затем сравнивает present proposed server row с dense source. Это конкретный повторный guard, не существующий dense clone. |
| [Core:531](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc#L531) / [LocomotionCommandClosure:335–363](../../../../../src/game/gsc_host/g_cod1_actor_locomotion_resources.inc#L335) | Ordinary closure выполняется **до** profiled Publish. Она уже sparse: present rows и их ancestry, не2078 cells. Specialized closure/asset validation уже внутри profiled Finish/commit. |
| [Core:546](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc#L546) | Discard, пустой direct stage FreeOwned, три free captures и operation/private-range cleanup. Эти free не входили в capture allocation spans. Inline journal discard не означает heap allocation/free каждого journal. |

Invoke request struct assignment, Core command zero initialization, cached preflight, маленькие type/binding/name checks, dispatch и function edges также остаются residual. Counted explicit memcpy не включает compiler struct assignments. Их наличие не устанавливает стоимость без следующего измерения.

## Одно ограниченное расширение observation

Сохранить прежние восемь top-level категорий и их raw totals. Добавить отдельную disjoint детализацию **только top-level other**:

1. `entry_dispatch`: actual Invoke typed copy/capability checks и idle Transaction wrapper вокруг Core. Nested Core scope приостанавливает эту detail, чтобы его residual не приписывался entry. Controlled broker dispatch остаётся частью явно указанного fixture scope.
2. `fence_guards`: первый scope Core:424–431 и final scope:519–523. Существующие capture_actor_entity и current остаются вложенными top-level категориями и исключаются из этой detail по тому же exclusive правилу. Покрываются оба lease и все полные comparisons; порядок и short circuit не меняются.
3. `mg_prepare`: Core:432–435, cached map copy +8-slot scan. Это один batch interval.
4. `mg_row_guard`: только Core:526–529 — полные50 C1XAnimRead и server comparisons. Это один interval на весь loop, не50 таймеров; FaceFrame admission:525 не объявляется частью этих50 reads. Source counts8 slot visits и50 C1XAnimRead сохраняются как source-derived counts, не как CPU.
5. `ordinary_closure`: прозрачный wrapper actual ActorLocomotionCommandClosure перед Publish. Ordinary — один entry/query, specialized — ноль; его Finish остаётся в прежнем commit.
6. `cleanup`: один interval всего done block:546, без таймера на каждый free/malloc. Begin/end должны закрываться при ранних refusals и Reset; ни один retained pointer не живёт дольше прежнего unwind.
7. `bookkeeping`: явно наблюдаемые instrumentation intervals; равен прежнему bookkeeping subset.
8. `residual`: оставшаяся часть other, включая cached direct admission/mutator preflights и невыделенные function edges.

Detail ticks образуют partition top-level other, а не новые слагаемые поверх total: `other = entry_dispatch + fence_guards + mg_prepare + mg_row_guard + ordinary_closure + cleanup + bookkeeping + residual`. Вложенные current/capture/journal/commit не зачисляются в detail повторно. Любое новое transition bookkeeping попадает в bookkeeping detail, а не в source phase. Пограничная цена QPC всё равно может остаться в соседнем интервале: **не вычислять GAME CPU/«чистое GAME время» вычитанием bookkeeping**.

Отдельный versioned detail receipt содержит exact schema/types, sample coverage, phase entry counts/raw ticks, top-level other linkage, QPC/depth/balance invariants и instrumentation build ID. Расширенная formula qpc_reads выводится из actual transition scheme и независимо проверяется driver; нельзя оставить E0016 `4×sum(top entries)`, если появились новые detail transitions. Старые top entry counts/benchmark/checksum semantics сохраняются.

## Acceptance этого шага

- Exact source anchors/reverse-strip proofs для всех новых spans, прежние28 body proofs +1 Goal wrapper reverse на build, source/dependency/binary/resource manifests и protected original assets. Production diff пуст. Existing193 cases + profiler balance tests/quiet/ASan и central regression PASS; дополнительные tests только для detail partition/early exit/disabled observation.
- Сохранить corrected size0 storage leaf, same tick и сертифицированный native owner. Не сбрасывать import/cache на каждом sample и не принуждать actors к другому route. В quiet/несемплированном call нет новых QPC или detail histogram writes.
- Основная серия ограничена **четырьмя native cells** ordinary/specialized×1/32; dense результаты E0016 остаются reference и функциональной регрессией, его весь numeric kernel этим шагом не разбирается. Период127, rotating offset и N, кратное period×owners; достаточный quiet process CPU≥1с и полное per-owner coverage. Стартовые N —200025/203200 для1/32.
- Восемь quiet/profiled A/B/B/A пар на cell, exact receipts/checksum/provenance, integer partition и independent selected counts. Прежний median paired CPU overhead gate≤+5% **каждой** cell применяется заново: instrumentation изменилась. При необходимости разрешён один предварительно фиксируемый retry с более редким coprime sampling, затем INCONCLUSIVE. QPC остаётся wall; process CPU — отдельная величина.
- Source-phase largest должен повториться минимум6/8 в затронутой cell и оставаться видимым рядом с bookkeeping/residual. Не называть source phase крупнейшей после скрытого удаления более крупного bookkeeping/residual. Сохранять все доли и absolute raw durations, не выбирать только удачный повтор.

## Два допустимых исхода

**Есть устойчивый source cost proof.** Далее выбрать **один** следующий production experiment по крупнейшей подтверждённой фазе, сначала выполнив его отдельное lifetime/equivalence доказательство:

- Fence dominates: сохранять оба callbacks и полные byte snapshots. Проверяемая гипотеза — использовать уже существующий exact-byte comparison backend вместо CRT equality-only memcmp либо устранить только доказанно повторную typed validation внутри одной чистой границы. Не сокращать snapshots, не удалять post-callback checks, не повторять rejected E0003 zero path.
- MG row guard dominates: гипотеза journal-only MG guard вместо50 C1XAnimRead. Стоимость mg_prepare не приписывать loop50. **До patch** доказать, что source certification гарантирует равенство каждого untouched committed server row и dense source; все допустимые generic/phase/publish writers, generation/revision/resource change и оба callback fences сохраняют этот сертификат либо вызывают refusal. Journal должен перечислять все изменённые server rows, включая sync/ancestor effects; client-only state/absent или dormant rows не теряются. Лишь тогда проверка changed ordinals может быть эквивалентна full50 oracle. Нельзя предполагать эту эквивалентность только из importedRevision или fixture no-MG выбора. Сравнить oracle на actual2078/state lifecycle и измерить A/B.
- Ordinary closure dominates: она уже sparse. Гипотеза incremental validation только affected closure возможна лишь при доказанном base certificate + неизменных resources и покрытии ancestors/sync/named subtree. Полный существующий sparse closure остаётся differential oracle; scope не превращается в механическое отключение checks.
- Cleanup dominates: совместное владение трёх capture blocks — только гипотеза для отдельного опыта. Сохранить borrowed request, полный actor/entity, момент capture до callbacks, обе guard sequences, failure/unwind и прочих Core callers. Нужен измеренный вклад этой фазы и последующий paired CPU результат, не вывод из «3 malloc →1».

Ни одна из этих строк не принимает candidate заранее и не разрешает shared/client API edits.

**Крупнейшая доля остаётся bookkeeping/residual либо source attribution нестабильна.** Завершить NGR-0107 проверенными данными и решением NO_CANDIDATE_COST_PROOF/INCONCLUSIVE; не выбирать malloc/MG optimization по структурному count. Не запускать бесконечную общую детализацию по умолчанию: зафиксировать, какая именно measurement/semantic зависимость не позволяет перейти к производственному изменению, и выбрать независимую уже обоснованную задачу по приоритету. Full GAME tick и campaign по этому опыту не принимаются.
