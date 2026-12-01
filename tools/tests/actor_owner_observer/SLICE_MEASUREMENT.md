# Server slices and client draw pacing

Run the following in a separate source checkout before making the Windows x86 observer build. The production build and the control use unmodified game scripts.

```console
python tools/tests/actor_owner_observer/prepare_slice_observer.py . --check
python tools/tests/actor_owner_observer/prepare_slice_observer.py .
```

For a new paired capture, build the instrumented tree using
`python tools/build_windows.py --output <build>`. Start the interactive launcher
twice with two fresh output directories, allowing each process to exit before
starting the next. Use the same native GAME, CGAME, UI, Wolf and retail PK3s.

```console
python tools/tests/actor_owner_observer/capture.py --engine-bin <build>/bin --game <build>/bin/qagamex86.dll --assets <retail> --output <off> --frame-smoothing 0 --native-anim 1 --native-dobj 1 --shared-dobj 0 --shared-compare 0 --shared-render 0
python tools/tests/actor_owner_observer/capture.py --engine-bin <build>/bin --game <build>/bin/qagamex86.dll --assets <retail> --output <on> --frame-smoothing 1 --native-anim 1 --native-dobj 1 --shared-dobj 0 --shared-compare 0 --shared-render 0
```

Play Training to victory, press Next Level, continue from the briefing diary
and wait for the first voice cue in `us_intro` before exiting. Both launches
print the selected scheduler and VM settings in their console logs. For the
predecessor, apply the original `observer.patch` to its clean checkout, run
`prepare_predecessor_observer.py <patched-checkout>`, and use
`--frame-smoothing 1`. Its QPC trace includes incoming packet work.

Set `CODPORT_ACTOR_TRACE` to a new file in the private output directory. The observer writes a version 2 header followed by 20-byte records. The header uses little-endian `version:u32/count:i32/capacity:i32/stride:i32/frequency:i64`. Each record contains `QPC:i64/thread:u32/type:i32/arg:i32`. The recorder uses the same timer and memory-mapped buffer as version 1. Render swaps can come from a separate thread.

| IDs | Scope | Argument |
|---|---|---|
| 1 | Return from swap | 0 |
| 2, 3 | Complete `SV_FrameWithBudget` call | Published server time at each end |
| 7, 10 | Main frame after initial cap, through frame end | Client frame number |
| 8, 9 | Explicit `Com_WaitForLocalDraw` inside the draw pacing function | Client frame number |
| 11, 12 | Server map creation | 0 |
| 13, 14 | Complete `SV_RunClientFrameSlice` before drawing | Published server time at each end |
| 15, 16 | Complete `SV_FinishFrameSlice` at a synchronous barrier | Published server time at each end |
| 17, 18 | Complete `Com_PaceLocalDraw` | Client frame number |
| 19, 20 | GAME open call | Game simulation target, in ms |
| 21, 22 | GAME partial call | Same target at entry and exit |
| 23, 24 | GAME full call in a deadline or barrier | Same target at entry and exit |
| 25 | Return value of preceding GAME partial call | 0 more work, 1 done, 2 tail |
| 26, 27 | Incoming server packet including GAME input handling | Client frame number |
| 28 | Tick profiler sample inside an outer server call | Profiler simulation target in ms |

Use the first and last logical tick of a measured interval from the server tick profile. The decoder resolves each endpoint against the wall clock for that map. The QPC window starts at the complete server call containing the first selected time and ends on completion of the call reaching the last selected time. In version 2 this anchor uses the outer server entry, which records published simulation time. The raw input covers the entire process, including startup and shutdown.

```console
python tools/tests/actor_owner_observer/slice_intervals.py timestamps.bin FIRST_TICK LAST_TICK --map 0 --output intervals.json
python tools/tests/actor_owner_observer/slice_intervals_test.py
```

`server_union_ms` measures contiguous portions of server entries on the main thread. It merges nested ranges at the same instant. `scopes_ms` retains inclusive per-entry distributions, including calls with no work. Determine the number of actual partials from GAME calls. `main_contiguous_excluding_wait_ms` splits each main frame around explicit draw-cap waits, including the time spent spinning inside that wait. Swap intervals include both waits and work. `renderer_swaps_between_partials_of_same_tick` and `renderer_swaps_after_last_partial_before_finish` associate actual swap returns with GAME intervals at the same simulation time. The renderer can return from a swap after the main thread queued the scene. This counter does not identify which scene the display scanned out.

The active time of a logical simulation tick is reported by the server tick profiler. Its accumulation spans individual visits. A standalone entry can also include host work around the GAME VM, and the main thread additionally performs client simulation and rendering. The decoder reports each of these populations with its own units and denominator. Missing pairs inside the chosen interval and saturated traces invalidate the analysis.

The extended packet-inclusive series uses successive completed tick reports as QPC boundaries. An idle profiling sample can already contain the *future* tick target. The decoder accepts a type 28 sample only when the enclosing server call returns with published time at or beyond that target, then checks uniqueness, monotonicity and the count against the recorded engine tick rows. The cumulative union of server and incoming-packet intervals is cut at those boundaries. A packet inside a server entry is charged once. Without type 28 records, the historical V1 data supplies only the entry and cap metrics.

QPC measures elapsed wall time while control is inside each bracket. A preemption or blocking call inside a bracket remains charged to that bracket. The external CPU samples aggregate all threads in the game process over the sampling interval. Neither series identifies the amount of on-CPU execution of an individual GAME call.
