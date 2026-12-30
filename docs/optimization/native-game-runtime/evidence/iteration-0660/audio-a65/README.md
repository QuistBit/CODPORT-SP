# A65 • When a zero phase reveals nothing about a reset

## Result for the retained E0662 observation

The input has 5395499 bytes and SHA256 beb077a44abccf87d634c796f25434cffc8e7df35705a6998876c9dad9e0029f. The scope is the 28 checksummed A63 successes. Use the lead's independent admission and log checks for the surrounding campaign. In each record ActorProneApply called SetAnim on 282 and 284, then SetWeight on 283, 255 and 281. The A61 component used different weight targets.

* **All 84 SetWeight calls bypassed both reset branches.** The installed generic_human.atr has the SHA256 9c3f0585d21ddd196ee695f554c48ee432f4759c5104fba4b72e47d8b1ae774c. The catalog order and ActorGenericBuild flags give 1, 19 and 1 children for 283, 255 and 281 respectively. No target path contains a sync branch. In the non-sync arm the leaf predicate fails before Active is even called. A zero current or goal on 281 or 283 after these writes says nothing about either earlier leaf decision.
* **Both SetAnim reset decisions coincide within a command.** The common unresolved input is whether any of 254, 5, 4 and 0 entered with zero current and a positive goal. If so, both reset. Otherwise neither resets. There is no independent choice for the second leaf.
* **A63 alone cannot decide that input.** The observation lacks the four common rows and both old time fields. The counterexample below concerns admissible inputs to these C functions. It does not show that an inconsistent ancestor occurred during gameplay.

## Source argument

The chain for 282 is 281, 254, 5, 4, 0. For 284 replace 281 with 283. All flags on these paths are zero. Force restart is zero. Descendant includes the node itself, so for a leaf Active is true exactly when the leaf and its whole parent path have nonzero current weight. The test occurs after SetGoal and ancestor propagation. The 28 recorded intermediate snapshots show positive current on both leaves and both immediate parents. The second SetAnim does not touch 282 or 281.

The first SetAnim raises every zero-goal common row to goal one. At the observed blend of 0.1 a zero current becomes the positive epsilon seed, and a root set explicitly snaps to one. A positive goal causes the call to be skipped, leaving a zero current at zero if already present. The second SetAnim sees the same common currents and nonzero goals. Only after both tests do the three SetWeight calls run. A taken reset writes phase, oldPhase, cycle and oldCycle. A63 reads only phase and cycle. Even observing oldPhase zero would be insufficient when it already held zero.

### Reachability condition

The ordinary setters strongly constrain the missing input. Starting from cleared rows, SetGoalInner clamps requests below epsilon to zero, snaps short blends to their goal and seeds a positive new goal at zero current with goal times epsilon. ClearGoalInner cannot create a positive goal. AdvanceWeightInner snaps to goal or replaces sufficiently small interpolation results with goal times epsilon. Starting with positive goals at least epsilon, that product is normal binary32. The native snap in C1XAnimWeightNode copies goal to current. Exact clones preserve this property. Under this closed family of writes a positive goal implies a positive current, so the two resets cannot fire.

C1AGT14_Valid validates component ranges independently. It does not enforce the implication. A full historical conclusion needs either a retained pre-command view of the four rows per owner or a proof that every row import, full-node replacement, server projection, rollback, restore and owner transition on this route preserves the invariant. An audit would start at fresh actor allocation, follow ActorGenericClone, native metadata import and mirror, specialized command publication, and exclude overlap with unrelated replacement maps. Replaying only the emitted command series cannot bridge unobserved intervening revisions. The present result does not assume this exhaustive provenance.

## Check without another game

The x86 /MP1 component executes unchanged E0662 tree and private weight headers. A parser consumes only the pinned ATR text member in memory. An anonymous pipe carries topology and the numeric receipts. Each input starts independently with its five visible rows and a controlled completion of unobserved state. All six arms pass C1AGT14_Valid, reproduce all five rows at each of the three checkpoints, and preserve the exact logged phase and cycle.

|Initial common rows|Inactive leaf decisions across 56 calls|
|---|---:|
|All current and goal one|0|
|Only 254 has zero current, goal one|56|
|Only 5 has zero current, goal one|56|
|Only 4 has zero current, goal one|56|
|Only 0 has zero current, goal one|56|
|All current and goal zero|0|

There are 336 isolated combinations (28 × 6 × 2). The first pass has zero old time. The second injects oldPhase .25 and oldCycle 7 on the five observed nodes as observable markers. The exact leaf reset clears both markers only in the four inconsistent arms. The three weight targets preserve theirs. Calling Active immediately after SetAnim observes the same currents because the reset only writes time. This test isolates branch semantics and does not recreate a complete actor, owner or VM transaction.

Set the ordinary source root, original console path and installed pak5 archive. Use a fresh private destination. The existing p1 result can be checked by the last command alone.

```powershell
$a = 'docs/coordination/work/audio-a65'
$d = 'build/worker/a65/replay'
python -I -B "$a/stage.py" $ordinarySrc $d
if ($LASTEXITCODE) { throw 'source' }
& "$a/probe.cmd" $d
if ($LASTEXITCODE) { throw 'compile' }
python -I -B "$a/reset.py" $consoleLog $pak5 $d
```

Compiler and component returned zero. C4244 concerns the test assigning integer zero or one to two float fields. Both values are exact. Input stream SHA256 is 093f05a433da43d86d23243a838b40f0574fd830ee594b3e0012109ca6e592a1. The output log SHA256 is 4a6c9320dd7353f8411ecf79a65595c05ca5c877feae1295713c8118106ed479.
