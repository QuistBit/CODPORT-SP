# A67 • Training voices and script wakes at E0662

The final voice request on tick 199950 cannot explain a completion wake before the native COURSE failure. The request itself could spend time and publish state on that tick. Its cost and the exact failing guard are unmeasured.

## Reproduce

From a checkout containing the pinned Git objects, set $runtime to the integration build/native-campaign-runtime directory. The scripts read only the report and console from each named run and verify the source texts with git show. Output contains derived numbers only.

~~~powershell
$a = 'docs/coordination/work/audio-a67'
python -I -B "$a/audio.py" $runtime
if ($LASTEXITCODE) { throw 'ledger' }
python -I -B "$a/test.py" $runtime
if ($LASTEXITCODE) { throw 'negative checks' }
~~~

Both exited zero. Eleven in-memory corruptions were rejected. pins.json identifies the two raw inputs, reports, ordinary source revision and related observer recipes. This assumes the integration owner's module binding for each arm. The report head alone cannot certify uncommitted overlays. The E0337 inventory format supplies the ownership bracket. No counts from a separate 86/61 PCM experiment enter the ledger.

Each output row gives sequence, slot, generation from client/engine, GAME request tick or null, engine duration, GAME completion tick or null, elapsed minus duration, order class and presence of engine drain. Server start/completion print slot and sequence without generation. This join requires unique sequence within the pinned run and consistent client identity. A restart or ambiguous owner requires a fresh epoch boundary. Shared effect sequence gaps are allowed. The external hashes catch missing whole groups. No message claims completeness for other sound channels.

## Recorded windows

|Capture|First to last method 9|CG receive and engine start|Engine drain and CG finish|Stream requests with notify|Frame completions with one wake|
|---|---|---:|---:|---:|---:|
|ordinary|67400–96650|20|15|13|12|
|weights|70400–99050|10|6|8|8|

Before the first UPDATE_PRONE each arm has the same ordered ten starts by owner, source frame count, rate, duration, observed drain, notify request alias where logged and event class. The six drains and eight GAME completions all precede that boundary. The last finishes are the two arm-specific sequences 151 and 174. No notified stream starts inside either method-9 interval. The ordinary arm still has client sequences 220 and 302 without a corresponding request line, starting in CG time at 87097 and 100143. CG time cannot be treated as GAME tick. The weights arm ends with inventory snapshot 112850 and never reaches the grant. It has two body records alongside voice 152. No timing comparison of unlike workloads follows.

* Owner 199/228 has six early sounddone wakes per arm. Elapsed GAME time exceeds sample duration by 49, 19, 31, 4, 6 and 2 ms respectively. The first two precede their CG finish. For ordinary 75/79/90/105 and weights 85/91/93/118 there is no drain/finish pair. Each has a successful completion and a later same-owner engine start. The next requests for the first three occur on the very tick of the wake. The fourth successor lacks a GAME start record. This fits channel turnover. The precise close reason is unobserved. Ordinary 450 and 451 also wake before CG finish, with offsets 39 and 5 ms.
* Owner 223/1 has separate faceanim and facesound wakes. For ordinary 144 and 150 the triples of dialogue note, end note and audio completion ticks are (49800,54100,54300) and (54450,56350,56600). Weights 152 and 168 give (49600,53900,54150) and (54300,56200,56400). Each selected note has one wake. Both runs show same-owner, same-tick bucket results after both dialogue notes and the second end. The first end has no such receipt. In g_cod1_turret_host.inc:497–502 the bucket call depends on resume. The note can reach the queue without a local bucket call. A bucket success line precedes the final ownership checks in g_cod1_training_turret_host.inc:429–461. These joins cannot identify the resumed task.
* The ordinary carbine dialogue for 174/1 starts at 184950 and 189400, sequences 535 and 536. Both CG finishes precede facesound wakes at 189400 and 192850. The last request is a separate open observation.

## What the sources establish

In src/game/gsc_host/g_cod1_script_sound_notify_host.inc:183–206,268–290 the selected streamed request is logged after send and sequence checks. A notification conflict can decline a registration. No such warning was recorded. An ordinary play without a request can also start a client stream. The E0337 build_range_cgame.py:26–41 observation of receipt precedes scope/current/sequence rejection. The E0331 build_voice_engine.py:54–66 logs accepted start and successful close at the drain site. All durations equal ceil(1000 × frames / 22050). CG finish logs encoding before sending the reply. None of these individually proves GAME accepted it.

The host at lines 109–180 separates frame flush from native replacement. A streamed waiter normally needs positive duration and drain. Foley's ordinary two-argument Training line uses the reported sample clock, and a separately pending event can outlive its channel. No printed duration-reply or per-call selector proves which shortcut fired. bg_cod1_sound_notify.h:21–40 can notify a previous waiter synchronously during replacement. That delivery bypasses the frame completion print. The captured records show no earlier open request for 174 at the final send. They cannot exclude every unlogged loaded or native event.

Frame completion follows successful gsc_session_notify_entity (gsc_session.c:2498–2517). In gsc_fixture.c:5506–5522,7505–7520 and gsc_vm_event_payloads.inc:123–152 the matched tasks become ready after the applicable owner, filter and queue checks. R237 offers the current bucket and may retain existing membership at the same key (gsc_vm_r237_queue_admission.inc:23–39). A wake count proves delivery to a matching task. It does not identify a particular handler, its execution order, completion or CPU cost.

## Final ordinary tick

1. GscTestBeginFrame flushes sound before native work. Resumption does not redo the flush (g_cod1_gsc_test.c:2277,2317–2341). No completion or Foley note/bucket is logged at 199950.
2. The retirement of 199/228 and the carbine script marker precede 174/1 sequence 553. The previous inventory sample is unowned at 199750. First observed ownership is at 200150 with weapon 36, 15/75 and selected, predicted and commanded IDs 36. The log bounds the change without timestamping an exact grant instruction.
3. Native phase 6 is COURSE (g_cod1_native_thread_frame.inc:82–83,132–161). It fails after the request and before the late CURRENT and EXCLUSIVE phases. The cached instructor requires the same allocation on fresh entry (g_cod1_training_turret_host.inc:604–622). Retirement is a concrete plausible guard failure. The exception for resumed stage 4 has additional lease conditions (g_cod1_turret_host.inc:793–804). No branch receipt resolves the guard, cursor or actor at failure.
4. Only after the frame error does CG receive 553, then ENGINE starts it. CG time 199925 is an independent clock. The 127519 frames imply 5784 ms. The earliest nominal duration deadline under continued ownership would be 205734, also subject to drain and other checks. The final global played counter exceeds the start clock by only 10577 frames. This is a counter difference, never a count of that voice's delivered samples.
5. The error calls GscTestDrop. Its cleanup path can defer, otherwise GscSoundNotifyReset stops active entries and clears pending records without synthesizing completion (g_cod1_gsc_test.c:1005–1023 and notify host:121–122). No per-key stop acknowledgement proves final disposition. There is one unmatched requested tail, no evidence of an overdue wake, and no teardown rule requiring a drain before exit. Both processes exited cleanly despite the ordinary frame error.

## Next measurement only if needed

Reuse the existing E0331/E0337 key chain. To assign a specific handler, join the R237 queue offer or retained key with task identity, time-root incarnation, insertion, frame generation and the selected-task entry/exit. Distinguish frame flush, native replacement, early trigger current and resume bucket. Count nested elapsed time only once. To settle the tail, record the accepted duration, drain, replacement or stop by epoch/session/generation/sequence, plus the first failed COURSE guard. No saved per-call cost, physical delivery, audible output or speed improvement can be inferred from these captures.
