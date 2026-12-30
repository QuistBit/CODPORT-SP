# Elder greetings in ordinary Training

Run from this directory with siblings A67/A70/A74/A83 available. Use a closed console and report with independent external digests.

```
python -I -B elder.py CONSOLE CONSOLE_SHA256 REPORT REPORT_SHA256
python -I -B test.py E0667_CONSOLE
```

E0667 console 15259964 bytes SHA256 `7b34a194f7802c44a8e732dbd8969229ae44f001937a0fcaa370cc778a2ff464`, report 33833 bytes `7c0c689b368ffa27364cb37cb7ab8eef6b707cd00e1d5a1b2cbd974c5d04a8e8`. Natural exit 0. A83 validates the route samples and A74 groups a single Training section (lines 167–161292). Later maps do not participate. For this roster require unique slot 223 and sequence per tag with transport generation 1 throughout, explicit GAME aliases and no unmatched Elder records. Reject ambiguous reuse. GAME S and W carry no generation, so this association assumes no silent reuse. Verify module, campaign and archive continuity independently.

| Sequence | GAME S → W | CG R → F | ENGINE frames / 22050 Hz | DMA clocks E → D | dialogue note tick |
|---|---|---|---|---|---|
| 125 | 47350 → 52000 | 47328 → 51854 | 97279 (4412 ms) | 1060980 → 1162021 | 1691 at 47500 |
| 143 | 52000 → 54350 | 51979 → 54153 | 44031 (1997 ms) | 1164825 → 1212733 | 1692 at 52150 |

Both runs of S R E D F W are ordered. A70 checks duration rounding, clock coverage and animscript facesound with one waiter. W1 and S2 are adjacent lines 21951–21952. Both dialogue notes were accepted with one wake, independently of audio sequence. No subtraction across clocks. R indicates decode before final selection, E a start, D a drain, F successful finish encoding before the send trap. W records GAME notification, with no printed confirmation of the exact inbound command or identity of the next executing waiter. These records establish neither audible output nor the script's dialog_done instant.

## Course overlap

The first step-1 goal is 222 at 52350, 350 GAME ms after S2. Elder's own goal is 52800. All seven have first goals by 53250, 1100 ms before W2. The group did not wait for the second sound to finish. This bounds runner activation from above. No player input time, trigger time or onset of audible playback follows from these markers.

A71 checked maps/training.gsc 303–364, 1763–1780 and animscripts/face.gsc 147–150, 336–367, 403–429. The second greeting depends on started_run after the first dialogue wait. The independent duck_pipes path can signal start_obstacle while the dialogue is pending. The master sets the flag before launching runners, whose initial delays vary. The delayed dialogue path can also signal the event. Face completion has failure paths. W is no direct flag read. Script member SHA256 values are in A70 and A71 pins. This uses those earlier findings, without re-reading archives or proving active script precedence.

A71 observed six goals before W1 in single-greeting E0663 and none before W1 in either double-greeting E0662. E0666 candidate ENTRY.json at fec10e0ab8d566401efcc79c91af0cceeef19648, evidence iteration-0664 SHA256 `4b7f3e613a99f45cff9fb4933c71fb46fa44cd0a002b54dfeb55a6aa39ae11f0`, records only Elder1 at 47450 seq 96 and course completion. Its aggregate missing lists concern other slots. Its voice_sequence_equal compares selected aliases with the control, without proving identical timing, specific wake or first-goal ordering. No E0666 raw replay here.

## E0668 gate for this roster and logging configuration

* Replace the E0666 receipt's exact single alias and tick expectation for new trials. Keep the historical receipt pinned. Admit Elder1 alone or Elder1 then Elder2. Require the complete ordered chain per observed greeting, matching note set, correct resource durations, seven distinct first goals and W1 before S2 in line order with nondecreasing GAME time. Preserve independent course and mission acceptance.
* Review early goals before W1 together with a second greeting. A first goal after W1 cannot exclude an earlier flag write. Same-tick counts are excluded from strictly earlier totals. Do not prescribe sequences, exact times, adjacency, order among runners or equality of counts across trials.
* A rejection means a mismatch or insufficient evidence. Check roster changes, partial transport, truncation, cancellation and ownership before diagnosing a regression. The test rejects 42 omissions/duplications and five field mutations. Removing the entire second chain and note passes as one observed greeting. A closed hashed log protects retained bytes only. For unambiguous branch proof record the flag and branch result at the condition, attempted call and ordered trigger or flag write in the same lifetime. No such additions made here.
