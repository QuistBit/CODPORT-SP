# A49 • Training native stage checks

Run in sp-audio. Set $baseline and $candidate to immutable complete single-map console logs in that order. One log alone gives a report without a pair. Use the existing A47 measurement settings including VM, frame and animation profiles. The archive SHA-256 is fixed in analyze.py. Use an isolated interpreter with assertions enabled.

```powershell
$a = 'docs/coordination/work/audio-a49'
$p = 'build/worker/a46/profile46-v2.pyz'
python -I -B "$a/analyze.py" $p $baseline $candidate
python -I -B "$a/check.py" $p build/worker/a46/joined0.txt build/worker/a46/joined1.txt
python -I -B "$a/analyze.py" --e0658 $p $full40 build/worker/a41/logs/A38basis.log
```

$full40 denotes iteration-0656/full40.json. Legacy mode only accepts the two fixed receipts for E0658. For new input the A46 zip entry runs in memory with its return extended to retain the accepted A38 basis. All earlier gates run, with full-file SHA-256 checked around the read. A nonzero exit rejects the analysis. A successful parse can still have no comparable interval.

## Reading the result

The map summary reuses A42's seven-way closure and A43's per-generation join to each native_other and vm_current group. A49 also joins the two by unchanged A35 common course bounds across all seven owners. Times are integer QPC ticks at hz, independent of game milliseconds. Intervals are half open. Every retained native lane must cover the entire 50 ms grid with complete groups, verified first and last ticks, tick count, completed calls after pauses and no failure. Generation timestamps check each tick on the measured side. Missing late completion, split records and incomplete stages block the range. No proportional allocation. The grid for legacy groups uses endpoint and count evidence only.

Compare only names in matched_observed_native_work after confirming the same scenario, settings and intended binaries independently. It requires the A46 map order digest, generations, transfer ratio and counters, the A35 trace, routes and both work signatures, identical bounds and frequency, matching immediate totals, timing-free native group counts and per-generation A43 work. The A35 work_id placeholder is discarded. Map digests cannot certify task identity or locate individual SetWeight calls in these intervals. A different trace can conservatively block an otherwise similar span. More than one eligible range can cover the same work. Never add nested ranges. Whole-frame A39 checks stay separate and unchanged.

|E0658 route|Game ms|native_other calls|native_other ticks|Unassigned native ticks|
|---|---|---:|---:|---:|
|6–13|64000–66000|280|5412323|30735|
|15–16|74000–78000|560|7754969|71940|
|16–17|84000–86000|280|4424821|35333|
|17–21|92000–98000|840|13693063|106289|
|15–17|74000–86000|1680|25407129|205054|

E0658 recorded 187411477 native_other ticks at 10 MHz over 15631 calls. These five native ranges survive despite crossing game records. The 3–24 span lacks eligible bins 49 and 50 and stays blocked. No A42 or A43 attribution is available from E0658. No whole-frame range is certified here.

## Meaning of the residuals

* g_cod1_native_thread_frame.inc dispatches four sibling groups under native. Subtract course, vm_current, vm_exclusive and native_other only within a complete matching range. native_other equals the seven A42 stages exactly, including TRIGGERS. Other script lanes and A30 CPU are never subtracted.
* g_cod1_trigger_queue.h C1TQ_Drain enters phase 2 even after an empty sweep. Early CURRENT runs there. A suspended pass resumes at phase 2. A completed pass can repeat after a duplicate live receiver flagged the sweep. For closed drains, completed passes beyond one per generation and resumptions are distinct. after_wave_one counts calls including resumes on later waves. Only the first queue size is retained. Queue notification and early CURRENT are disjoint children of TRIGGERS. Generation-zero direct notifications have only map counts and woken totals.
* NATIVE_CURRENT is a separate late phase. Session completion after TRIGGERS can legitimately advance straight to EXCLUSIVE. Missing late work therefore blocks comparison without proving a lost wake. Subtract only late phase time from vm_current. In gsc_vm_r237_frame_buckets.inc the SCAN and DISPATCH intervals are separate, SOURCE is inside DISPATCH and follows the selected task guard. A source call alone gives no task identity or proof of a particular wake. Count examined visits, including repeats.
* A42 reuses the parent delta and updates after the stage clock stops. A43 records CURRENT after its elapsed read and adds two clock reads per queued or direct notification. A46 mixes four words per closed transaction plus five per inner call, map-wide only. These are counts of operations. Unassigned time also contains ordinary checks, scheduling, wrappers, logging and possible descheduling. No exclusive observer cost, CPU attribution or optimization gain follows from the differences.

## Retained controls

The two synthetic A46 maps have identical native summaries and a logical transfer difference of 398784 bytes. They lack an eligible course range. Among 12 generations they show 14 early passes requested, one extra completed wave and one resumed call. Eight initially empty generations still produce one early source call. Five generations have a late source after zero early dispatches. The two outer residuals are 3000 TRIGGERS and 2600 vm_current ticks. There are 85 A42 updates, 13 drain pairs, 27 CURRENT updates, six additional notification clock reads and 19 weight hash steps. These numbers test the reader only. check.py also tests an isolated artificial 40-tick lane, timing independence, changed visits, a missing generation, a split group, a stage sum mismatch and impossible nesting.
