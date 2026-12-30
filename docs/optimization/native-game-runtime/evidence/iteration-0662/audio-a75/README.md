# A75 · E0664 late audio after the M67 cuts

Run `python -I -B verify.py BUILD` beside audio-a73. The script hashes both complete console inputs, A73 path.py and iteration-0657/sound.py before using the two readers. The new input is the E0664 console alone. No new manifest, process identity or binary composition is inferred from it. Twelve in-memory changes exercise wrong ACK status, lost, generation, retirement, STOP predecessor, second cut, event timestamp, due time, missing and duplicated refresh, moved INIT and truncation. No raw lines are written.

## Clock and order

The first cut at line 2141 (frame 19, 1150) and second at 2147 (frame 20, 1200) carry epoch 1, player 2, rows 22 and issue/grant zero. All 22 M67 events carry frame 18 and time 1100. They are buffered observations printed before the first cut. No extra M67 rows appear in the suffix. This does not exclude operations outside the observation sites. Apply M81 to the complete motion semantics separately. Both cuts precede the stock click at 2337, first scene at 2340 (snap/time 2250, cmd 1050), and ambient at 2341 (CG time 2450).

| ACK | E0659 CG time / loop frame | E0664 CG time / loop frame | E0664 printed line |
|---|---|---|---|
| 5 | 8194 / 118 | 8184 / 106 | 2399 |
| 6 | 8593 / 120 | 8586 / 108 | 2407 |
| 7 | 8760 / 122 | 8910 / 110 | 2416 |
| 8 | 18184 / 275 | 18226 / 231 | 2591 |

For sound owner 178, sound epoch 2, allocation and generation 1, incarnation 3, E0664 contains 136 consecutive records with lost zero. The 128-entry limit applies per drain. For each live sequence, the number of REFRESH records equals the distance in loop frames to the next ACK minus one. The measured counts are 1, 1, 120 against 1, 1, 152 before. All 32 fewer refreshes occur on sequence 7. Both runs cover every loop frame with an UPDATE, REFRESH or STOP. A different loop-frame count alone gives no missing-event evidence or timing improvement.

INIT 914 at 2394 precedes the first live witness. INIT 913 at 2586 precedes the direct STOP at 2587 and inactive RETIRE at 2588. The buffered queue, STOP of sequence 7 by 8 and ACK8 print at 2589–2591. The A73 source review applies to this record format. ACK records successful encoding before sending the command. No GAME receipt or per-voice PCM measurement is present. INIT 912 returns at 2606, then the last scene at 2625 shows snapshot 24700. Refusal at 2626 matches **all 16** E0659 refusal fields, including game frame 492, relative frame 473, t=24800, ready=-1, state 4 and due=1150. Host refusal, owner error and shutdown follow at 2627, 2629 and 2631.

This establishes later progress past retirement and the same recorded failure. The deadline is retained GAME state. Comparing it with a CG clock does not measure ACK latency or show that audio caused the refusal. Six aggregate PCM reports precede server shutdown in each run. Thirteen E0664 reports and two E0659 reports occur after shutdown. These samples cannot be attributed to the retired voice or to the earlier cut.
