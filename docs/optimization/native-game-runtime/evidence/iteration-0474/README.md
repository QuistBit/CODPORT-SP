# E0476 / 0474 · Ground notification, next frame and the two links

Parent 4e475a6acb90058b2787daa188e49b266309a366. Unapplied helper and component comparison. Active source and the E0471 candidate are unchanged. [Question](QUESTION.txt).

## New boundary

The prior experiment returned from dispatch before the outer entity work. Here [phase.py](phase.py) entered GAME 2001F0C0 at stage 6 with one occupied slot, then ran through stage 7 to return, advanced time with 2001F090 and entered the next frame at stage 0. The four controlled runs stopped at entry to conversion 2004D4D0 in the next stage 6. The harness never invokes the script drain directly in these runs.

* The frame loop called 2001EF10 for entity 144. Its +140 stamp was written before 2001E8F0 tested +1A4. A due entity cleared +1A4 and used handler index 2 at +1A8, reaching 2004E500 through 200A5980. Each frame reached one state 6 Think. A separate direct same-frame replay of 2001EF10 in revisit stopped before even the due-time test.
* After publication of position and ground, groundEntChanged offered the state script and two earlier waiters. Touch, both area queries, support, outer link and the later noenemy event ran before any of those waiters resumed. The state script remained live for that Think. The owner wrote the next deadline at now + 50 ms.
* Stage 7 published entity +E0 to +20 and set +14 to 1 after the outer link. The following frame reached 2001F2BE, using import 200E9AB8 through ENGINE 46AD90 to 4695B0. The pending recipients ran before service 123 and before the next Actor dispatch. The now-completed state script caused group event 6, team 2 to 4, return 2 and conversion entry at +50 ms. No second motion or outer link occurred. This is a genuine early exit in the controlled VM. Actual conversion, deallocation, node cleanup and reuse are untested.
* In partial, the first service 122 at the next frame's animation pass returned 1 once. GAME drained the cursor and repeated 122 for the same slot. One preparation, two steps, one entity dispatch in that frame. Service 122 in the preceding frame was a separate request inside the script selector. No production cap or deduplication is justified.

The fixture uses the local pinned original ENGINE compiler and VM, a synthetic script and entity, one simulated Actor and Sentient, a controlled starting phase, controlled root displacement and collision replies, empty areas and controlled services 6 and 146. The scheduler calls, recipient restores, stage transitions and due-time logic are original code. [PHASE.json](PHASE.json) records the observed order. It does not establish the frequency of partial returns on real assets or the cause of Training's visible transitions.

## Separate outer Think comparison

[original.py](original.py) has 36 observations across eight cases, starting at 2004E500. For these cases the harness explicitly calls the original scheduler after return, except for one delayed control. The first state script waits for groundEntChanged and writes 3. Two earlier subscribers write 1 and 2. A subscriber to the later noenemy writes 4. In cancel the second recipient also registered endon for noenemy. The later event cancels an already queued recipient. The original delivery orders were:

| Condition | Writes | Conversion entry |
| --- | --- | --- |
| Ground changes, normal drain | 4, 1, 2, 3 | +50 ms |
| Ground changes, cancellation | 4, 1, 3 | +50 ms |
| One omitted scheduler call | 4, 1, 2, 3 | +100 ms |
| Ground unchanged | 4 | Not reached during observation |

The delay is an isolated control. [REFERENCE.json](REFERENCE.json) distinguishes the actor and drain sequences. In this isolated series no stage 7 position copy occurs, so the trajectory can remain stale. In particular three early-exit cases issue an extra outer link before conversion. The full phase runs above resolve the discrepancy.

The state tail links after +500 ms on the reached continuation. The enclosing Actor Think compares current position and angles with trajectory bases, writes the angular base and type 1, and conditionally links at return PC 2004E68F. At 500 and 550 ms the walking fixture reached both calls, and the stationary one reached only the state tail. An angle-only difference required one outer link. Opposite signed zeros compared equal. The 20 outer and four inner requests belong to this isolated set. [g_cod1_actor_outer_transform.h](g_cod1_actor_outer_transform.h) stages the finite transform comparison and angular write after final dispatch. It does not merge links, make callback lifetime decisions or copy position early.

## Port and remaining scope

[probe.c](probe.c) uses the E0471 production Session, native zero-argument entity notifications, R237 and the three VM configurations from E0465. The same receiver and subscriber order are supplied by a synthetic root. The test controls the points at which GAME posts the events and drains the open frame. The actual state 6 host and cross-frame Actor producer are still missing. No prediction-only method was used. In each build 18 sessions produced orders 4123, 413 and 4 under uninterrupted and task-sliced execution. The 24 partial returns in each build showed the expected prefix, remaining ready count and no duplicate completion. A VM slice boundary and a service 122 partial are different boundaries.

Plain x86 and ASan each matched the 36 transform outcomes, including the 20 outer links. A nonfinite late coordinate left output untouched. Four translation units, 363 local inputs per configuration and six existing warnings each. The initial plain link lacked the diagnostic G_Printf symbol. A fail-closed unused stub and the final transform consumer were compiled into the host and linked against the unchanged three objects. ASan compiled all four final units directly. Final outputs agree. The 1936 source files and internal DLL still match E0471. ABI 85/61 and protocol 60 apply to the unchanged candidate. No live retry, performance estimate or hardware FPS result.

To reproduce, use the E0475 environment in the same private checkout. Keep iteration-0463 session_fixture.inc and plain-inputs.json and iteration-0469 candidate-src and game-fields. Copy the evidence into ignored build/native-game-runtime/iteration-0474. From checkout root invoke original.py and phase.py with the fixed ENGINE, prior ENGINE and GAME paths in that order. Run fixture.py, probe.cmd plain, probe.cmd asan and check.py using their checkout-relative paths. [BUILD_INPUTS.json](BUILD_INPUTS.json) pins dependencies. No original images or resources are included.

Next inspect 2004D4D0 and 2004C550 through conversion with current Actor, Sentient, claim, animation tree and entity ownership recorded before and after each callback. Reconcile stage 7 and the next-frame VM cursor with the actual port host. The state 6 script used here is synthetic. The E0462 preparation failure at maps/pathfinder:1338 still blocks natural script startup.
