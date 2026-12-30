# E0022 — конечный actual-native pipeline attribution

Итерация 0020/NGR-0112, родительский коммит `cd93e15d86ba9955b4f0d64aa53a8c9a1e8d24ee`, production src-tree `962e362c161c4392f6a2e8e661cfd87c64a3b680` не изменён. [Решение](decision.json) — **ACCEPTED_NATIVE_REGION_EVIDENCE**. Формальная серия 128 children/8388608 operations прошла все per-cell overhead/stability gates. Actual Current крупнейшая в 8/8 pairs всех 4 stack cells, outside_native — в 8/8 всех 4 legacy cells. Current принят как eligible region для read/setter1/32. Production implementation не принята. [Предварительная приёмка](acceptance.md), [frozen source/boundary review](native-pipeline-profile-boundaries.md), [strict итог](validation-summary.json).

Цель — один finite source-cost proof того же E0021 normal Session/VM/Sessionquery/GAME caller на 8workloads legacy/stack×read/setter×1/32. Сохранены script/N65536/budgets,64native calls/batch,wait0.05,normal50msadvances и actual authorities.32 owners —32 разных GAME records и script-owned references. Original3 ATR приватны, certificate/entity/resource leaves controlled. Actor simulation, normal campaign startup и полный SV тик не исполняются. Production candidate/speed/full tick/original-equivalence claim отсутствуют.

## Итог формальной серии

| Cell | Median paired CPU overhead | Median paired wall delta | CPU overhead range | Largest / stability |
|---|---:|---:|---:|---|
|read1/legacy|-1,33049%|-0,62216%|-5,63003…5,70571%|outside_native,8/8|
|read1/stack|2,39360%|2,79218%|-6,25000…11,36364%|current,8/8|
|setter1/legacy|-2,41826%|-2,24988%|-4,74684…1,81818%|outside_native,8/8|
|setter1/stack|2,89090%|0,83453%|-7,05882…8,17610%|current,8/8|
|read32/legacy|0,01089%|-0,21187%|-10,17442…17,57188%|outside_native,8/8|
|read32/stack|0,80431%|-0,21183%|-2,82486…3,26087%|current,8/8|
|setter32/legacy|-3,13873%|-2,83931%|-5,67010…4,77612%|outside_native,8/8|
|setter32/stack|1,65351%|-0,09512%|-7,10383…7,31707%|current,8/8|

Минимальный CPU interval дочернего процесса —2,328125 с, pilot16 отдельно имеет статус CALIBRATED. Все medians≤+5%, largest category устойчива в 8/8 pairs каждой cell. Диапазон individual paired CPU overhead−10,17442…+17,57188% сохранён. Отрицательный median legacy не означает ускорение source. Полные raw CPU/wall/memory/receipts находятся в [attribution](attribution.json).

Stack raw Current instrumented wall в мкс на selected native call: read1/read32 —25,74349/24,00990, setter1/setter32 —21,45049/21,06224. Это aggregate21/read или 18/setter Current entries, не время одного короткого вызова, не pure CPU и не готовая экономия. Bookkeeping2,30334…2,90241 мкс на native call — только measured subset, не весь overhead. Все семь category tables, memory и dispersion приведены в [постоянной методике](../../BENCHMARKS.md).

## Методика и границы

CPU-quiet/profiled сравниваются в 8 AB/BA pairs каждой из 8 cells, всего 128 children. Каждый child CPU≥1s, median paired instrumentation CPU overhead≤+5% каждой cell. Whole-child GetProcessTimes user+kernel CPU и отдельные wall/peakWS/pagefile включают startup, catalog parsing, script compilation, priming, VM work, advances, final oracle и cleanup. PK3 extraction выполняется вне measured child. Process CPU служит overhead gate, не заменяет sampled QPC wall и не корректируется вычитанием bookkeeping.

Selected steady public `gsc_session_advance` envelope исключает первый setup и последний marker batch. Period127, offset0…7 меняется с номером пары. Driver независимо проверяет selected ordinals. Каждый selected64-call batch содержит всех 32 owners по 2 раза либо 1 owner64 раза. Raw exclusive integer категории — dispatch, stack_arg_expand, invoke_self, game_self, current, outside_native, bookkeeping. Их сумма точно равна root intervals.

Legacy typed-dispatch tails получают уже собранные Values. Внешний 1501-branch predicate и предшествующая оценка аргументов остаются outside-native, name validation внутри tail включена. Whole stack bridge включает receiver/result/STACK_HOST_ARGS allocation, но stack_arg_expand — только actual stack_value_read loop183–184. Это разные source domains, разность VM не равна цене 32→280conversion. Current содержит настоящую VM/Session/resource/entity/provider chain. Вложенность исключается из invoke/Game self ровно один раз.

Каждый Enter/Leave/Begin/End делает before/after QPC reads. Physical `qpc_reads=4×sum(nonbook entry_counts)`, `bookkeeping_entries=qpc_reads/2`. Positive maxdepth5/finaldepth0, clock failures0, monotonic/balanced/partition/coverage проверяются независимо. Bookkeeping содержит только measured transition windows, не весь instrumentation overhead. Clock/return edges и compiler effects могут остаться в соседнем raw source interval. Quiet hooks compile-off, unsampled calls не читают QPC и не пишут profile counters/histograms.

Generated `gsc_fixture.native.c` честно указан compiler Source. Five inputs и full VM primary имеют exact reverse/body proof к raw production. Generated includes, actual Session/GAME dependencies, IDs/commands/binaries связываются manifest. Transparent definition-only wrappers сохраняют normal function-pointer identity guards, callback order/counts, named buffers, Task0, per-object SessionIDs и active scopes. Source `src` не менялся. Strict collector проверил 27 binary records,48 dependencies,46 generators,208 raw logs,75 negative checks и cleanup15 private contexts — PASS. [Input manifest](input-manifest.json) связывает raw/generated Sources, compiler dependencies, commands, build IDs и binaries. [Protocol](protocol.json) содержит 62 strict/11 native CLI/2 real driver failure checks. Новая read-only protocol tool не меняет production.

## Функциональные проверки

Финальные CPU-quiet4/profiled4/profiledASan1 clean-process composite runs PASS с пустым stderr. Каждый child проверяет 8 cells N256/period127/offset1 и реальный steady batch1, весь настоящий 22-case Session caller suite в отдельном functional timer envelope и clock classifier selftests. Один CLI runner по умолчанию собирает и исполняет один такой child. Принятые 4 quiet+4 profiled+1 ASan — дополнительные fresh process repetitions тех же pinned binaries, а не многократный in-process запуск.

Whole22 functional envelope не входит в steady attribution. Его pin —278Current/16Game/18invoke entries,341nonbook/1364physical QPC reads, closed stack. Clock classifier проверяет 4success/backward/failure/negative cases без actual QPC reads. Прежние 8 benchmark/22 caller/336 GAME suites каждый в 3 configs, central15 suites/16 runs/resource verifier PASS. [8 cell regression](benchmark-regression.json), [22 caller](caller-regression.json), [336 GAME](stance-regression.json), [central](existing-components.json).

## Решение

Pilot используется только для калибровки. Formal decision сначала проверяет overhead каждой cell, затем largest stability≥6/8 среди всех 7 категорий, включая outside-native/bookkeeping. Native source evidence допускается только при одинаковом stable native winner stack1/stack32 соответствующего read/setter route. Даже такой результат требует отдельного exact redundancy/lifetime/callback proof и control/candidate acceptance перед production implementation. Overhead failure, unstable source cause либо отсутствие eligible native winner дают finite REJECT_OVERHEAD/INCONCLUSIVE_UNSTABLE/NO_NATIVE_COST_PROOF без recursive OTHER refinement. Все formal gates и strict collector PASS, eligible region — Current для read/setter stack1/32. Следующий NGR-0113 — отдельный exact pure Scope/lifetime/callback proof и private validated-body experiment с заранее объявленными численными gates. RawCurrent entry/identity/post-callback Scopes сохраняются, E0022 wrapper receipt21/18 не переносится на direct helper. [Конкретный следующий план](native-pipeline-profile-boundaries.md).

## Воспроизведение

Из корня репозитория в PowerShell/Python3. Импорт MSVC x86 и отдельные новые либо пустые build/output directories:

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
$main = 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main'
python tools/tests/run_actor_stance_native_profile_test.py --main "$main" --build-dir build/native-profile-repeat/cpu-quiet
python tools/tests/run_actor_stance_native_profile_test.py --main "$main" --profiling --build-dir build/native-profile-repeat/profiled
python tools/tests/run_actor_stance_native_profile_test.py --main "$main" --profiling --asan --build-dir build/native-profile-repeat/profiled-asan
python tools/tests/profile_actor_stance_native.py --quiet build/native-profile-repeat/cpu-quiet/actor-stance-native-profile.exe --profiled build/native-profile-repeat/profiled/actor-stance-native-profile.exe --main "$main" --output-dir build/native-profile-repeat/pilot --queries 65536 --period 127 --pilot-only
python tools/tests/profile_actor_stance_native.py --quiet build/native-profile-repeat/cpu-quiet/actor-stance-native-profile.exe --profiled build/native-profile-repeat/profiled/actor-stance-native-profile.exe --main "$main" --output-dir build/native-profile-repeat/formal --queries 65536 --period 127
```

Перед timing отдельно закончить compilation/regressions/ASan, не запускать собственные тяжёлые jobs параллельно. Formal driver использует fixed8 pairs, `--pairs` не используется. Resources извлекаются приватно и удаляются, commercial bytes в Git/build logs не публикуются. Нового production module build/archive нет. Используется существующая E0018 сборка с тем же src-tree962e362 и source/binary/config reference.


После timing отдельно воспроизвести negative protocol checks, не параллельно measurements:

```powershell
python -B tools/tests/verify_actor_stance_native_profile_protocol.py --repo . --build-root build/native-game-runtime/iteration-0020/final --main "$main" --output build/protocol-repeat.json --scratch build/protocol-repeat-runs --allow-native
```

Этот `--build-root` относится к retained final builds данной итерации. После нового build укажите его actual quiet/profiled/ASan layout. Output/scratch выбираются отдельно, исходная installation не меняется. Protocol injections — acceptance tests, не production failures. [Существующая E0018 module/config reference](production-build-reference.json) PASS, source962e не изменён, нового module archive нет.
