# E0665 — early SOURCE by VM invocation

Use Python 3.11+ with adjacent earlier audio readers. I is iteration-0663, P is the accepted iteration-0658/profile46-v2.pyz, L the finalized E0665 console and K installed pak5.pk3. From this directory run

```
python -I -B ../audio-a77/transport.py I L
python -I -B ../audio-a76/windows.py --require-keys I P L
python -I -B calls.py I P L K
```

All three exited 0. Archive and private inputs are not included. pins.json locks this particular sample. scripts.json identifies original source members by digest, including SetPoseMovement as in ENTRY. No runtime source dictionary is assumed. The last reader reruns A68 capture, checks the pre-order stack against A54 and A64, and joins the 431 starts by serial, owner and order. Output group arrays contain invocation count, own ticks, inclusive ticks, distinct serials and Results visits. Only sum inclusive times across disjoint subtrees.

A77 saw 5,364,021 bytes, 2,116 host ticks and 11 X71 entries. A43 counted 2,120 early calls including 19 with no SOURCE. 6,016 roots plus 7,879 synchronous selections reconcile exactly to 152,973,197 QPC ticks (10 MHz). Own time removes each immediate child's inclusive interval once. It includes ordinary inline calls, wrapper costs outside the child's timer, instrumentation and possible descheduling. No per-task CPU attribution follows.

|Root|Calls|Serials|Own ticks|Direct children inclusive|Total ticks|
|---|---:|---:|---:|---:|---:|
|431|2300|26|64401620|3492600|67894220|
|94|1518|16|46072561|25843639|71916200|

Together these trees cover 91.395% of measured early SOURCE. Individual maximum own charge was instead 733 at tick 1100 (383354 ticks). In the complete 6-13 bin 29, root 94 led 431 by own ticks 2471649 to 1154081. In settled-17 bins 35–39 the figures were 8283935 and 6193175. Different window lengths, task counts and owners preclude a speed comparison.

## Attribution and source checks

In the projected gsc_fixture.c run_selected_task saves the outer row. gsc_vm_results.inc records the first visited instruction and stable self across visits. gsc_vm_r243_thread_start.inc passes line, selected fn and serial around the actual child execution after acquisition and binding. A54 therefore records a spawning line within a task. Ordinary intermediate functions can intervene. An entry number is local to this program. The following names are consistent with multiple original script anchors. These traces cannot by themselves authenticate a module lookup or time an individual GSC line.

* 426 line 38 → 431 first PC 8283 line 125 for 26 starts matches look.gsc lookAtTarget. These starts belong to other trees. All 2300 later roots first visit PC 8309 line 169, with the same earlier serial and self. 199/228 (also named by Foley course) accounts for 2100 and 59398154 own ticks, 223/1 for 200 and 5003466. Epoch words are [0,1]. Status counts are 2277 TASK_SLEEP and 23 TASK_DEAD. Within these roots 2277 children at 191 → 218 first line 644 match utility.gsc drawDebugLine. Their 3492600 ticks include the check irrespective of actual drawing.
* 94 first lines 322/346/353 (414/452/652) match run.gsc main. The seven A46 identities at generation one account for 1330 roots, 40453047 own and 62308707 inclusive ticks. The remaining 188 cover several generations of 233 and 240. A64 self identifies a frame owner, not every method receiver.
* Inside those 94 trees, lines 311/335 and SetPoseMovement 877 → 96 line 444 match UpdateRunWeights (408+445+6 children, 12614073 ticks). A resumed 96 root is separately charged. Lines 320/344/351 → 272 line 373 match shared DoNoteTracksForever (1498, 1884176 ticks). SetPoseMovement 1182 → 350 line 1223 matches waitSetStates (14, 14911 ticks).
* 94 → 282 at line 198 with first line 208 matches face PlayFaceThread (1518, 11330479 inclusive). Inside this interval 282 → 283 at 337 first line 416 matches WaitForFacialAnim (1518, 1708617). Adding this inner cost again would overstate the total. These are VM function numbers unrelated to animation node IDs.

For the course, investigate the run group and the two large child paths first. Count actual calls, cache hits, bytes and nested intervals for weight and face host operations before selecting an optimization. For the persistent 431 cost check look.gsc 185/194 eye and tag requests. g_cod1_actor_look_host.inc ActorEyeInvoke takes a heap snapshot of actor and body before cache use and validates snapshots repeatedly. Measure allocations, copies, validations and matrix misses separately. No call count or benefit for this specific host routine follows from first-line evidence. Retain owner, lease, time, invalidation and failure checks. Neither suppressing scheduled work nor changing script behavior is justified.
