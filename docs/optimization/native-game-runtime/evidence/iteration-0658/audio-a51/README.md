# A51 • What the early CURRENT cost includes

The E0660 baseline spent **14.824269 s of 15.231477 s** in SOURCE. The priority for the next measurement is the dispatched continuation and its synchronous calls. Scanning 1,781,490 entries took 0.019364 s. All 2,148 initially empty generations still ran source code. Skipping the early call would discard required work.

Run in sp-audio with the leader's completed iteration-0658 and its baseline console. The input console hashes are pinned. The candidate uses only retained JSON receipts. The first run of the analysis compared the two-word A46 epoch to a scalar. The verified version compares the scalar A42 epoch to OPT_VM53.

```powershell
$a = 'docs/coordination/work/audio-a51'
python -I -B "$a/cost.py" $iteration $baselineConsole
python -I -B "$a/entry_contract.py"
```

## Observed QPC seconds

|Category|Baseline|Candidate|
|---|---:|---:|
|Early CURRENT|15.2314773|16.7599834|
|SCAN|0.0193643|0.0235524|
|DISPATCH excluding SOURCE|0.0431192|0.0473012|
|SOURCE|14.8242688|16.3025915|
|CURRENT excluding SCAN and DISPATCH|0.3447250|0.3865383|
|SOURCE calls|6222|6517|
|SOURCE in initially empty generations|14.6181656|15.8210118|
|SOURCE after the first 1000 ms of game time|14.7268249|16.1998661|
|SOURCE in bins with zero A46 weight calls|9.4875680|11.2808635|
|SOURCE where empty and zero weight calls coincide|9.2814648|10.7992838|

Only rows 2–5 partition the first row. Other selections intersect. Both runs spend over 97% of early CURRENT in SOURCE. Over 99% of SOURCE time remains after the initial second. The first large baseline sample at tick 1100 accounts for only 0.0396939 s. Later resource first-use remains possible. There is no paired speed verdict. The two A35 traces and A46 order digests differ, along with generations, work and duration.

The emitted by_game_bin arrays contain the original A35 bin number, early SOURCE ticks at 10 MHz, source calls, SetWeight inner calls and tracked clone bytes. Only frame/pass and update/pass groups exist. Each transaction has three successful calls. Each owner's counts reconcile with A35 weights and apply_pair. This permits testing **absence** of these A46 calls across a bin. It cannot place the calls within SOURCE when present. The peak baseline bin [58000,60000) has 0.5608209 s in 163 SOURCE calls, zero A46 calls and 61,171,600 A35 clone bytes. The candidate peak [104000,106000) has 0.5822820 s in 164 calls, zero A46 calls and 66,550,464 clone bytes. Clones count across GAME and include work elsewhere. Their presence does not identify a bottleneck inside SOURCE.

In the baseline 633 OPT_VM53 current samples match early uniquely by epoch, generation, time, duration and nested counter signature. They cover 8.7278962 s SOURCE and 2,124,547 budget units. Of these 600 reached the 8 ms threshold. The host logs periodic and slow phases, which biases this subset. The budget tracks VM work units, without attribution to individual tasks. 12.3088617 s of baseline SOURCE occur in generations with multiple source calls. Per-generation time cannot rank continuations.

## Source boundary

The inspected VM files match across the two profile trees. In cod1_gsc/gsc_vm_r237_frame_buckets.inc lines 103–141 the task guard, queue management, A29 selection and configured precache begin/end are outside SOURCE. The ordinary path times run_selected_task, including any synchronous native and nested script calls. gsc_fixture.c 6225–6232 selects stack, results or legacy execution and clears returned_body when needed. A43Phase and the OPT_VM53 print occur after the outer Session timer in gsc_host/g_cod1_vm_profile53.h. Their own elapsed times cannot explain SOURCE directly. Instrumentation inside invoked GAME functions, clock overhead and descheduling remain unresolved. No CPU or per-actor cost is inferred.

The existing gsc_vm_r237_source_profile55.inc captures identity at entry but retains only a worst sample per phase. GscBreakdown55 times overlapping categories and only covers selected modes. A43Phase explicitly rejects source_detail and source_breakdown. Enabling either for this profile invalidates the current evidence contract.

## Smallest useful follow-up

entry_contract.py is a tested offline contract for future diagnostic data. No C overlay is active. At the early GSC53_CURRENT call bind the exact profile pointer and A43 row index, only during the synchronous call. gsc_session_r237_frame_buckets.inc forwards that pointer. Clear the binding before every return, reject nested bindings, and ignore other profile pointers. In the ordinary dispatch branch capture mode, stable task serial, top frame fn/pc, budget and prior SOURCE accumulator before the existing begin. Use validated frame bounds as in r55_source_capture. Reject invalid identities or encode a separately defined unknown category. After the existing end, derive the unsigned counter delta and checked budget spent. Preserve every original scheduler decision and clock call.

Store nine uint32 words per source in a bounded private buffer. The fields are A43 row index, per-generation ordinal, mode, fn, pc, serial low/high, budget spent and SOURCE ticks. Both indices start at one. Use mode 0 for legacy, 1 for results and 2 for stack after validating its identity representation. Capacity 16384 takes 589824 bytes. No extra QPC calls or per-task live prints. A shutdown block before A43 must bind epoch, frequency, program identity, ordered checksum, row count and fault bits. Reject overflow, clock failures, missing rows or a mismatched map. Require totals per generation to equal A43 even across multiple waves. The synthetic check rejects seven corruptions. The existing profiler's callee time stays inclusive. This identifies expensive entry sites first. Separating interpreter work from nested hosts then requires a further controlled measurement.
