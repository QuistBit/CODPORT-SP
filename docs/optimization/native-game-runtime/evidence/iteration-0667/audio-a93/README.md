# A93 · E0669 Training · clocks around objective 10

Run `python -I -B clocks.py ROOT` and `python -I -B test.py ROOT` here with the integration checkout as ROOT. No game required. The pinned iteration-0667 recovery/training/outputs.json authenticates the closed report and console by size and SHA256. The reader checks natural exit, isolates Training before us_intro, uses A70 receipts and A83 objective groups. Eleven damaged variants exist only in memory. All line numbers below are one-based in that console.

## Independent observations

|Step / line|CG time|snap|cmd|last pose tick|tower frame|10 / 11|
|---|---:|---:|---:|---:|---:|---|
|1191 release 130608|518852|518850|518616|518850|10358|4 / 1|
|1214 sample 131409|528598|528550|528515|528600|10553|4 / 1|
|1215 sample 131438|528817|528800|528761|528850|10558|3 / 4|
|1191 to 1215|9965|9950|10145|10000|200| |

26 consecutive groups from 1190 each contain all 12 objectives. The first changed pair appears at 131448–49. Pose publisher 174 provides 206 consecutive 50 ms stamps from 518600 through 528850. Tower touches independently give tick = 50 × frame + 950 at observed boundaries. Touch coverage is intermittent. No interpolation across missing touch records is required.

At source_head 9ac023f63f760d4de3f3733bccf8baa3caafea53 see docs/optimization/native-game-runtime/evidence/iteration-0335/cg_e0330_route.inc lines 53–60, 79–84 and 129–135. Release samples immediately after submitting the command. The sample reads CG time, snapshot serverTime, player commandTime and current client configstrings. Server publication uses src/game/gsc_host/g_cod1_objective_host.inc lines 100–105. The log bounds observation on the client only. The last GAME work printed before sample 1215 leads its snapshot by 50 ms. This accounts for the entire discrepancy between the two intervals.

## Activation and timing

Line 130581 has tick 518600. Press V at CG 518569 (130582) requested 160 ms, with 283 ms until release sampling. Line 130583 selects trigger_use 191. src/game/g_cod1_use_select.inc lines 327–341 prints selection before final validation and use. See src/game/g_trigger.c lines 305–343 and src/game/gsc_host/g_cod1_gsc_test.c lines 2447–2463, 2512–2514 for queued or direct trigger notification. The selection supplies no tick, queue receipt or timer identity.

The 518650 voice dispatch shares its tick with frame 10354 and body 881. Adding 10000 gives 528650, observed frame 10554 at 131423 between the two client observations. Adding 10000 to the preceding 518600 also fits the snapshot interval. Line 131422 validates current trigger_multiple 175/1 and rejects deliberately stale references (g_cod1_script_thread_authority.inc 95–106). It contains no timer stamp or link to 191. These facts allow a ten-second interval. They establish neither a specific start or expiry nor premature completion.

## Voice and response

Training slot 174, generation 1 on CG and ENGINE records. Ordered dispatch, receive, start, drain, finish, GAME notify lines follow.

* explosives05 seq 635 — 130585, 130596, 130597, 131257, 131262, 131279. GAME 518650 to 527600 (8950 ms), CG 518672 to 527517. ENGINE 189951 frames at 22050 Hz, rounded duration 8615 ms, clock advanced 195146 frames.
* explosives06 seq 636 — 131281, 131289, 131290, 131474, 131479, 131480. GAME 527600 to 529350 (1750 ms), CG 527576 to 529273. ENGINE 34815 frames at 22050 Hz, rounded duration 1579 ms, clock advanced 37448 frames.

Each finishes with result f and animscript facesound waking one waiter. See g_cod1_script_sound_notify_host.inc lines 272–277 (dispatch) and 145–147 (session, allocation and notification). The first wake precedes the last old objective sample. The next request follows within that GAME tick. The second drain, finish and wake follow the first completed sample. Separate faceanim dialogue/end notes 1688 at 518700/527550 and 1689 at 527650/529250 each wake once per edge, with additional end receipts waking zero. No task identity connects those waits to the objective. Dispatch, engine progress, finish submission and GAME notification establish the observed chain only. Speaker output, exact transport latency, waiter execution and the timer origin remain unmeasured.
