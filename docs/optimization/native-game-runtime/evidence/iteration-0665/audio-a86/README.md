# A86. Training input isolation and us_intro continuity

From this directory with sibling A74 and A67, use pinned, closed files privately.

```
python -I -B briefing.py E0598_CONSOLE E0666_CONSOLE
python -I -B test.py E0666_CONSOLE
python -I -B briefing.py NEW_CONSOLE EXPECTED_SHA GUARDED_ROUTE_INC REPORT_JSON
```

The last command checks a future strict run. Supply a separately sealed console hash and the exact compiled cg_e0330_route.inc. Bind these inputs to the same process, module dependencies and report externally. This check supplements the pair, action manifest, supervisor, initial map and stop receipts. It does not derive executable provenance from console text.

## What repeated

E0666 has 1358 Training steps and then **143 steps matching the initial Training prefix exactly** on us_intro. The comparison retains each indexed action, button case, requested duration, standalone requests and paired release. It ignores per-map timestamps, position and inventory. There are 101 samples, 41 presses with 41 matching releases, and a crouch request at sequence 102. Press counts include 11 forward, 11 slow right, 5 slow left, 5 right, 4 left, 3 slow lookdown and 2 slow lookup. These are command observations, not proof of actual movement. The last sample (143) is at snap 742300. The last associated objective row is line 136436, during the tenth voice (alias suffix 12). Eleven completions, including that voice, and ten fresh starts follow. Step 144 exists in the Training log. There is no evidence specifying why the visible prefix stops at 143. Identical replayed command data cannot alone prove the same physical files were opened.

E0598 has 2224 Training steps, 602 balanced presses and no route-family rows after victory. Its route binding is independently reproducible. In both runs the final Training forward press has a release sample before fade. The E0337 pregame UI click in each map is a distinct expected event. E0331 PCM, the overlapping slide body sound and the regular briefing are not route activity.

## What survived the transition

The reader imports A74's six grammars and scopes the keys to us_intro. It checks ordered S/R/E/D/F/W, one wake for each sounddone, epoch and transport generation, increasing sequence (gaps are legal), single-map time continuity, duration ceiling, full source-frame count against separate E and D clocks at equal rates, matching F duration and a pinned 20-row digest of alias numbers, frame counts, rates and durations. Both consoles agree on every tuple. Alias suffixes run 1–7 and 10–22. The first S follows GAME start by 1000 ms, each of 19 subsequent S follows W by 500 ms, fade follows final W by 500 ms, deadline follows by 1000 ms and queue is strictly later. These are replication criteria for this profile, not a universal scheduler contract. GAME times are never subtracted from CG or device clocks.

|Run|Last W|Fade|Deadline|Queue|Pathfinder|
|---|---:|---:|---:|---:|---|
|E0598|1974250|1974750|1975750|1975800|Script started and later reported a frame failure|
|E0666|801300|801800|802800|802850|Server and stock UI observed, no GSC R77 script start|

The boundary in g_cod1_changelevel_host.inc:35–62 queues a map after its deadline. Require the actual Pathfinder Server and stock UI before shutdown. The check never credits Pathfinder script success from that boundary. The control demonstrates that these 20 observed replies can occur without visible repeated Training commands. No claim follows about which individual commands affected E0666, direct GAME acceptance of each f command, VM execution of a particular task, audible output or sample-perfect playback.

## Preventing reuse

* E0337 route code (iteration-0335/cg_e0330_route.inc:65–95) uses static sequence, held state and a step filename starting at one on fresh module initialization. The historical string gate accepts "1" on any playable map. Use the existing iteration-0593/observer.py:30–34 guarded text instead. Widen enabled to MAX_QPATH+1 and require nonempty, exact equality with cgs.mapname. Set cg_e0330Route to maps/training.bsp as in iteration-0596/live.py:30. The two substitutions on the pinned LF input reproduce SHA256 `58061a00bd8707dc884bed2bb76847e5b51263db775dd1f517030739ce48251f` in E0598 PAIR.json. No observer rewrites or production edits are needed here. Check actual cg_view.c dependency, fresh module initialization, cvar and map identity, no later cvar override, and no new driver submissions at transition. Under these premises the map mismatch returns before opening a step file. A missing file by itself would not produce a route marker.
* The held branch queues release even if playability disappears but logs the release sample only while playable. A lost release marker is inconclusive and rejected. cg's trap passes text to Cbuf_AddText (cl_cgame.c:513–515). A printed release does not establish execution. cl_input.c:57,70–119,1053–1055 uses separate static buttons, synthetic key -1 and a no-argument release clearing down and active. That branch does not clear wasPressed. CL_ClearState clears cl, and Key_ClearStates handles physical keys. Neither alone proves neutral synthetic buttons. End the last timed step while playable, observe release, prefer a later neutral sample if legally available and verify a separately observed input state if actual neutrality is required. A map guard cannot retroactively release a key. The 102 stance command has no paired release by design.
* Require complete Training action numbering, sample companion rows and balanced held pairs. Independently compare all scheduled inputs including any unconsumed suffix to their sealed manifest. The strict mode rejects any route-family observation from victory through the next two maps, including requests and orphan rows. No rows alone cannot establish no polling, no open attempts, no residual physical input or no lost logging. The negative control erases the entire control family only in memory and leaves the exact same dialogue digest. Never accept filtered logs. Twenty negative tests cover the gate, real replay, missing/duplicate terminal markers, releases, sample rows, generation, drain and deadline. The future clean integration has not been run.
