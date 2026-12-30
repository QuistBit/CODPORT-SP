# E0031 — true-quiet actual GETEYE/FACE measured baseline

Итерация0029, NGR-0115 частьB. Parent `669ea3ec11970a2f851611711f406d8da83741dc`, production src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a` unchanged. Критерии согласованы с root после source/harness design и записаны до pilot/formal. E0030 evidence остаётся frozen. Это baseline существующих NativeDObj1 и actual dense0 одного source, не production optimization/candidate и не приёмка нового speedup.

## Workload и границы

Четыре cells — native/dense×1/32 owners. Выбранный NativeDObj backend фиксирован для всех public Tag/Eye calls child, включая prime; число owners также фиксировано. Независимый dense mathematical oracle вне hotloop не является переключением public backend, но его работа входит в whole-child CPU/peaks. N означает общее число actual Eye queries, а не число на каждого owner; запросы идут round-robin, N кратно32 для одинакового покрытия.32 owners делят одну original Foley composition, не32 distinct resources. Input pose использует actual original headlook2041/stand_aim_look_left_90 и принятый E0030 mode1 specialized SET/Core/Acquire setup при scripted0, faceClockSelected1/sourcePose0. Clock/privateFrame/eligibility и broad storage/map/FS/outer Current authority остаются явно bounded fixtures.

Headlook SET, prebuilt per-owner requests, resource/bone-cache warm primes, независимый numeric oracle для32 owners и final fixture-state/cleanup checks выполняются вне hot loop, но внутри измеряемого child. Original56-resource extraction/hash preparation выполняется вне child в disposable temp context вне retained build/evidence. Metadata/cleanup сохраняются, commercial payloads не публикуются.

Hot loop исполняет actual Invoke через volatile function pointer и минимальные acceptance/checksum consumers. Provided Current идёт через volatile function pointer и volatile gate; actual Look/Face Scope/Fence/callback chain сохраняется. Request reuse — свойство fixture inputs, production request copying/validation/allocations остаются прежними. N accepted queries, backend/owner count/round-robin coverage/checksum/source build identity должны быть проверены строго. Numeric oracle использует реальный dense reference и actual animated input, не фиксированную подставную Eye vector.

В loop нет SET/reset/pose stepping, reconstruction clocks или изменения backend. Это warm fixed-pose query workload в заранее admitted состоянии. Он не моделирует частоту first-query-after-new-pose, full frame cadence или campaign/tick frequency. Production simulation50мс/20Гц не меняется.

## True-quiet source boundary

Обе новые конфигурации bypass старые E0030 EF spies: ledger/EFTryAlloc/EFCurrent fault hooks, EFacts/cache/Plan/Sample/Build observers, EFMatrix64 и EFDensePose captures, per-query EFQuery request/sentinel/reset, EFPair/generic FNV. COUNT/SACOUNT/EFCOUNT/SAP/SAD и старое fixture bookkeeping отключаются; earlier SA helpers в quiet используют CRT alloc/copy/free. New BF counted-only observers допустимы только в companion, не true-quiet hot path.

Прямые actual Acquire/ServerBones/Plan/Sample/Build/Face+Look fences/Matrix functions и все buffers/leases/private/source guards сохраняются. Warm count0 Plan по-прежнему создаётся и вызывается; E0007 rejected shortcut не возвращается. Новая конфигурация не использует outside capture wrapper или production patch. Полные transformed primary/fixture edits/include/alias changes должны точно reverse к frozen E0030 scaffold/actual source, actual production bodies совпадают; source/compiler/typed-layout/SET-Core-Acquire ancestry привязка обязательна.

До pilot независимо проверить counted/true-quiet outputs и companion workload/counter formulas на всех4cells, ASan применимого positive hot path и финальные pre/post oracles. Functional/source/protocol regressions сохраняют свою область; старый semantic-quiet E0030 сам по себе не подтверждает CPU readiness. Измеряемая true-quiet версия не выполняет per-query generic-world FNV scans и не пишет observation/fault/capture counters. Минимальный accepted/checksum consumer отдельно разрешён. Нет удаления production checks ради результата.

## Калибровка и formal

Pilot стартует с общим N32768 (кратно32), исполняет все4cells. Если minimum process CPU среди cells <1,5с, увеличить общий N для ВСЕХ cells по заранее заданной формуле `newN = 32 * ceil(N * 1.65 / minCPU / 32)`; при minCPU=0 использовать4N. Повторить все4cells до formal, CLI limit N≤10000000 не превышать. При исчерпании limit сохранить blocker/protocol outcome, не выдавать недокалиброванную серию за accepted. Сохранить каждый pilot, причину увеличения и окончательный общий N; не выбирать N по native/dense ratio. Final fixed N объявляется до первого formal child и не меняется внутри серии.

Formal —8 alternating AB/BA pairs на owner cell, native/dense ordering чередуется, owner-cell ordering сохраняется в raw report. Две owner cells×8pairs×2backends=32children. Если стоимость окажется неприемлемой, изменить протокол и явно сохранить причину до formal, не молча уменьшать завершённую серию. У каждого formal child GetProcessTimes user+kernel CPU≥1с; pilot margin1,5с уменьшает риск коротких quantized samples.

Процессные user/kernel/total CPU, wall и peakWS/pagefile фиксируются раздельно. Whole-child interval включает setup/prime/oracle/checksum/cleanup; hot-loop source boundary не превращает external process CPU в isolated Invoke CPU. Не вычитать setup или QPC bookkeeping и не объявлять QPCwall CPU. Сохранять все samples/order/outliers/VPS environment/commands/source and binary hashes. Собственных parallel heavy jobs/compilation/hashing collectors во время formal нет.

Для каждого backend/owner cell сообщить per-query process CPU/wall и memory medians/ranges/peaks. Paired native/dense CPU ratios/deltas допустимы только как diagnostics существующих backend modes. Нет numerical speed/wins/memory-improvement acceptance gate: baseline может быть принят независимо от знака mode difference. Memory peaks относятся ко всему child/setup, не payload savings.

## Приёмка и отказ

Нужны завершённая declared32child серия, минимумCPU1с, strict actual native receipts, identical numeric/checksum/coverage для matched modes, true-quiet/source equivalence, valid binary/dependency/resource provenance и cleanup. Native exit0 без правильного receipt недостаточен. CLI/input/output/schema failures сохраняют failed/partial reports и точную причину, private resources освобождаются. Не подменять отсутствующие samples или provenance bridge полями старого E0029/E0030 schema.

Если formal child CPU<1с или иной gate не выполнен, не принимать неполный baseline; сохранить данные и причину до решения о новом protocol/calibration. Source не меняется, production restore или ARCHITECTURAL_ONLY workflow неприменимы. Нового full-module build/archive нет, verified E0029 source5aee reference остаётся прежним.

Full campaign/player lifecycle, r236 pose, VM/Session/source-pose authority и full active server tick остаются отдельно. Нельзя умножать этот warm baseline на historical/static frequency для full-tick saving. Автоматизация ACTIVE каждые30 минут.
