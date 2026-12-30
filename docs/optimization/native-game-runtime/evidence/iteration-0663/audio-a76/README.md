# A76 · GAME peaks and early SOURCE in Training

**The largest early SOURCE and GAME tick durations occur on different ticks in each retained full ladder window.** This rules out simply assigning the two maxima to one event. Early SOURCE remains a substantial component of accumulated active time.

| E0660 arm | whole 6–13 window | A30 GAME ms / thread CPU ms | SOURCE calls / ms | largest SOURCE ms at tick | outer GAME peak ms, possible ticks | SOURCE ms on that peak |
|---|---|---:|---:|---|---|---|
| baseline | 62000–63950 | 939.3753 / 843.750 | 163 / 491.1868 | 29.1813 at 62100 | 64.8875, 62300–62500 | 2.8462–25.8764 |
| candidate | 66000–67950 | 992.9551 / 953.125 | 164 / 536.2848 | 23.7370 at 66300 | 36.5796, 67300–67500 | 6.8297–20.4865 |

Crawl settled–17 has five complete baseline windows with 688 early calls and six candidate windows with 842. Group edges matter. In baseline bin 40 the outer GAME peak could be 31.8437–36.4922 ms because a group crosses into bin 41. Do not compare unequal work, sum overlapping stages or infer a speedup.

## Inputs and checks

Run in audio-a76 with adjacent A69 dependencies. Retained input is iteration-0658 with both arms. A new accepted arm needs full46.json, full38.json, full35.json, fulllink.json, INTERVAL.json, COST.json from the same unedited console and original active-profile admissions.

```
python -I -B windows.py ITERATION_0658
python -I -B test.py ITERATION_0658/baseline/profile-src
python -I -B windows.py COMPLETED_ARM profile46-v2.pyz CONSOLE
```

A69 checks movement and the retained hashes. Its A68 live path checks early SOURCE roots and disjoint child QPC by tick and generation. A76 exposes event IDs at every largest early SOURCE tick. Record IDs belong to one capture. A68 cannot supply absolute counter boundaries or per-task CPU. X71 samples blend submission in CGAME. A shared thread ID (4300 within baseline, 2096 within candidate) and identical reported 10 MHz QPC rates do not pair client frames with server slices. X72, projection keys, and snapshot clocks remain necessary for presentation. Do not divide QPC by a hardcoded frequency. All emitted durations except thread_cpu_100ns are counter ticks. Multiply by 1000/hz for ms. GetThreadTimes units divide by 10000 for ms independently. CPU has coarse quantization. No instantaneous FPS, actor CPU share, observer cost or causal attribution follows.

g_main.c 3070–3086 surrounds A30Start/Finish and G_RunFrameSliceImpl with C1FP35_GAME. A30 raw fields 5–7 accumulate inner active QPC and thread kernel/user deltas. Outside-slice waits are excluded. Early CURRENT and its SOURCE calls are nested inside that work. A43 records early SOURCE at field 18 (calls) and 22 (ticks). Empty passes count. g_cod1_frame_profile35.h 109–143 retains sums and maxima of per-tick sums and individual calls per independent 250 ms group. The GAME group 62300–62500 overlaps two host groups, including 62250–62450. Use actual first and last, never row index or a common rounding origin.

Only 40 completed steps at 50 ms spacing inside a full common 2000 ms movement window are used here. Maximum over contained groups is a lower bound. Maximum over touching groups is an upper bound. Any tick in a touching group whose maximum reaches that lower bound remains possible. The resulting range of SOURCE cost is conservative. Repeated slices and ties cannot be assigned arbitrarily. Incomplete bins stop interpretation.

## Optional exact tick key

Only needed to identify the outer GAME peak tick. No compilation or live use here. The default A68 and X71 approach remains usable for bounds. For a separate diagnostic composition generate a new overlay and apply both files together.

```
python -I -B stage.py ITERATION_0658/baseline/profile-src NEW_DIRECTORY
python -I -B windows.py --require-keys COMPLETED_ARM profile46-v2.pyz CONSOLE
```

Output SHA256

* src/game/g_main.c `5d1e7f88bc8173f67e0c3e219a00e34b8a3c8b00e347fdec3c0ca380a7991de3`
* src/game/gsc_host/a76_main_profile.h `2c64136e0ee0f254a8efafd42c5ea4d70f3e21da1a05de26f92ba18119a873a1`

Only g_main.c uses the private include. Verify actual include provenance and existing WIP x86 macros before accepting a build. A76 stores the tick and the elapsed value already used by the main GAME accumulator after sampling, without new QPC reads. Cost includes one bounded store operation per slice, 65544 static bytes and up to 342 packed data lines plus a trailer before A64 at shutdown. Each data line fits 446 bytes with CRLF. Capacity is 8192 calls, elapsed must fit uint32. Reject overflow, broken ordering, missing trailer, checksum or aggregate mismatch. Retain the A72 whole-log limit. Use --require-keys whenever projected so omission of the entire block fails. The decoder compares exact grouped call counts, first/last tick, sums, maxima and unique tick counts, combining repeated slices per tick. New measurement overhead remains unquantified. Revert by restoring the original g_main.c include and omitting the private header.

The retained analysis and deterministic projection passed. Python synthetic tests cover tied peaks, repeated slices and a different QPC rate with eleven deliberate rejections. Neither the C output nor the full combined live reader has been tested on an actual A76 capture.
