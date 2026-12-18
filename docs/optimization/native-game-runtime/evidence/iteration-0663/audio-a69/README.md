# A69 • Training movement, lane identity and nested time

## Finding

A command and a SOURCE peak can share a tick even when the command ran in a different VM pass. Both E0660 arms have 28 UPDATE_PRONE calls on **27 distinct GAME ticks**. All 28 coincide with nonempty early SOURCE. For 14 calls per arm the lane positively excludes that early pass. Summing early QPC once per command would duplicate 227141 ticks (22.7141 ms) at 69200 in baseline, or 85177 (8.5177 ms) at 73200 in candidate. At the second collision both commands were outside early CURRENT.

|Script line|Baseline|Candidate|
|---|---|---|
|1062|7 untagged|7 untagged|
|1233|7 EXCLUSIVE|7 EXCLUSIVE|
|982|3 NOTE, 4 late CURRENT|1 NOTE, 6 late CURRENT|
|895|7 untagged|7 untagged|

For the NOTE entries at 982 the actual target and bucket slot differ in every case. The baseline pairs are 141/233, 220/222 and 221/222. Candidate has 222/223. The bucket drains the shared VM queue. Neither the bucket slot nor the actor on the trigger is a reliable substitute for the command target.

In the E0660 profile, gsc_vm_r232_actor_animations.inc:431–437 records target, runtime token, executing task serial and current site. g_cod1_entity_host.c:428–431,473–479 encodes the NOTE lane and bucket. g_cod1_native_thread_frame.inc:196–200 sets 2/3 around late CURRENT and EXCLUSIVE. g_cod1_trigger_queue_host.inc:40–49 does not assign a unique A29 lane to early CURRENT. Value zero therefore remains untagged. A68 captures task serial, generation of the scheduling pass, invocation position, first Results dispatch and self. It does not carry the runtime token or an A29 command index. The optional live mode lists **candidates** by serial and tick only for untagged calls. A unique candidate still does not establish that the call ran inside it. A repeated serial may resume or dispatch twice. Self and the method receiver can differ. A direct proof needs a per-call reference to the open A64 row plus runtime token, verified against the A29 entry, without extra invocation.

## Actual movement coordinates

The validator checks seven owner generations, route arrivals and all four command entries against A35/A38 and the retained link report. It follows E0660 measure.py:67–84. Settled is the first 50 ms tick after the third update, an operational boundary rather than a measured end of blending. The same timing contract and route order are prerequisites for these captures. An altered course fails this comparison. The half-open ranges below are GAME milliseconds, with times from QPC at 10 MHz.

|Window|Baseline|Candidate|
|---|---|---|
|All seven settled until first arrival at 17|73300–85300|75900–89750|
|Complete two-second bins inside it|74000–84000|76000–88000|
|All seven between 16 and 17|81200–85300|83850–89750|
|Peak early SOURCE in that common phase|81850, 25.5467 ms, 5 calls|86400, 28.7000 ms, 7 calls|
|Complete ladder bins peak|101900, 19.0873 ms|104250, 36.5439 ms|
|All seven between 21 and 24|102100–102150|104700–105300|

Neither crawl peak coincides with any of the 28 commands. All seven last reached 16 and none had reached 17. This one peak also lies inside each actor's separate crawl interval. Adding the seven per-actor totals would count shared time repeatedly. At the ladder peaks one actor still had route marker 17 (225 baseline, 220 candidate). The remaining actors had different markers across 21–23. A complete ladder bin can mix movement phases. route_at_peak is the last observed arrival by tick, without intra-tick order or physical velocity.

Aligning each arm to its latest arrival at 16 and taking the shared first 4100 ms gives 82 paired ticks, 288 vs 296 SOURCE calls and 7239954 vs 8561860 QPC ticks. Peaks occur at offsets 650 and 2550 ms. Only 17 pairs share all A43 non-timing counts after removing tick and generation. Even identical counts do not guarantee task order, VM history, observer overhead or identical client work. These are descriptive values and establish no speed change.

## Timer ownership and rejection gates

* C1FP35_End in g_cod1_frame_profile35.h passes its same elapsed QPC value to A42Add for NATIVE_OTHER. Its seven stages partition that total. Triggers contain early CURRENT and notified work. Each CURRENT contains scans and dispatches. SOURCE is inside dispatch. A52 brackets only the selected source path. Guard failure and dead task paths cannot be assigned a root interval. Keep the empty waves and the partial/resume records. The late CURRENT belongs to vm_current. EXCLUSIVE and COURSE are siblings of native_other. NOTE buckets are inside COURSE on this route. Do not add any nested interval to its enclosing total.
* A68 implements A52/A54/A64 in GAME on the same thread. It has no separate worker CPU clock. Child inclusive times include grandchildren. A68 checks each inclusive duration equals its remaining time plus direct child inclusive durations. Summing the disjoint child remainders with root remainders recovers early SOURCE exactly. No CPU or overhead correction follows. The residual also contains callback and setup work outside the child timers, inlined operations, observer work and scheduling delay. A54 times three synchronous entry sites. A64 labels the first Results instruction and mixed receivers. Helper attempts before selection, zero-visit invocations and other VM modes cannot be priced individually.
* g_main.c:3071–3085 wraps G_RunFrameSliceImpl in A30Start and A30Finish inside a broader C1FP35_GAME interval. GetThreadTimes supplies kernel and user deltas for the executing thread in 100 ns units, aggregated across calls in 2000 ms bins. QPC uses an independent counter. The observed empty read pair does not represent every probe. Elapsed minus CPU is not a measured wait. GAME and CGAME can share a thread and overlap in aggregate windows. No inclusive CPU for native_other, early SOURCE or A68 children exists here. Exclusive CPU is also unavailable. A future CPU split would require same-thread kernel/user samples at each actual boundary, monotonic checks, child conservation and an independent overhead control. Coarse CPU quantization may still make individual calls unusable.
* A30 has 192 bins and rejects thread changes, regressions or overflow. C1FP35 groups roll at 250 ms and at shutdown. Epoch changes, backwards time or enable toggles after initialization mark A40 bad. The map flush emits A64/A54/A52/A43 before A42 and clears ledgers. Missing endings, multiple maps, cap hits with lost entries or malformed records must fail the upstream readers. A42 has 1536 groups, A43 has 8192 rows and A52/A54 have independent 16384-row capacities. The first exhausted limit wins. Changes to source-detail cvars can bypass A52. Retain the A68 controls and A62 overhead design.

## Recheck

~~~powershell
$a = 'docs/coordination/work/audio-a69'
python -I -B "$a/course.py" $iteration0658
if ($LASTEXITCODE) { throw 'retained' }
python -I -B "$a/test.py" $iteration0658
if ($LASTEXITCODE) { throw 'mutations' }
~~~

Both returned zero. Nine edits rejected, including a removed generation, duplicate tick, duplicate cost, negative trigger residual even with native_other preserved, owner, route, task and inconsistent shared-tick values. Synthetic serial ambiguity is retained. The retained output SHA256 is 68100584dcc61dfc54a4bb7cfce9de3de2f12d30236aab1a2f4de2420dfd13ff.

For a new leader-admitted capture with the same six JSON names as a retained arm, supply the directory, pinned A46 reader and complete console. The optional path invokes A68, checks generation-level conservation and reports disjoint totals plus possible event IDs. It requires separately verified build, capture, producer exits and JSON provenance. A shared interval digest cannot detect an independently edited derived report. No real A68 log exists in these two arms.

~~~powershell
python -I -B "$a/course.py" $completedArm build/worker/a46/profile46-v2.pyz $completedConsole
~~~

parent_group gives first and last included GAME tick, native_other QPC, TRIGGERS QPC and its unassigned remainder for that whole group. game_cpu_100ns uses only the listed whole bins and is null if none fit. early_ticks covers the exact section, including partial edge bins. The section totals and individual owner sections overlap.
