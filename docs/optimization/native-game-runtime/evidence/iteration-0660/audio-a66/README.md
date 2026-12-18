# A66 • Dense ancestor reachability in ordinary E0662 GAME

For a fresh ordinary owner following the pinned GAME transitions, **current zero with positive goal is unreachable** on 0, 4, 5 and 254. Thus neither leaf reset fires in the accepted A63 commands. This is a deduction from the program, installed topology and receipts. A63 does not measure those four rows or oldPhase. A65's injected states remain valid counterexamples for arbitrary imported trees.

## Induction over writes

Use E = binary32 0x3a83126f and T = 0x358637be. For these ordinals the goal is zero or at least E, the current is zero or at least T, and positive goal implies positive current. Signed zeros count as zero. For finite accepted rows the operations in src/qcommon/cod1_actor_tree_clock14.h preserve the invariant.

* SetGoalInner lines 16–23 drops a request strictly below E. For an explicit root it forces weight one and duration zero. A snap copies the effective goal. A continuing blend preserves nonzero current or seeds from zero with the float conversion of goal times E. Even the smallest positive effective goal yields T under nearest rounding. This is about 1e-6, far above binary32 underflow. SetGoal saves the x86 environment and selects nearest rounding. Rejection before publication cannot introduce a half-written pair.
* AdvanceWeightInner lines 42–48 snaps for dt + E greater than remaining. Equality interpolates. In that branch the denominator is positive and the expression is evaluated in double. Even a downward cancellation below T selects goal times E. Otherwise conversion of a value at least T stays at least T. The argument does not require the interpolated result to lie strictly between endpoints. A zero goal permits current to vanish. Very small requested weights cannot introduce subnormal positive goals. ClearGoalInner lines 156–161 either zeros both or drops the goal while retaining current. The inactive subtree path in cod1_actor_frame_weights14.h:10–18 snaps current to goal.
* Ancestor promotion in cod1_actor_generic_tree14.h:133–134 reaches zero itself before ending the loop. A zero goal is raised even during fade. A positive goal is already backed by positive current. No assumption of an always-active root is needed. The SetWeight private path in cod1_actor_aim_weight14.h:8–16 copies just the selected row after SetGoal. The alternate path uses the same arithmetic on a full stage. Generic, flagged, knob, ancestor, Aim and Look operations use these primitives or move time, flags and names independently. None supplies raw positive goals.

## Whole rows and ownership

Paths below are relative to src/game/gsc_host with the g_cod1_actor_ prefix unless indicated.

|Source or publication|Reason the induction closes|
|---|---|
|generic_host.inc:142–163,239–251 and clone_storage45.h:32–56|Fresh allocation zeros both fields before setting rate. Pooled clone storage is overwritten from the old tree. Retire/reset drops the owner. Spawn references metadata. No save image supplies an independent clock pair.|
|generic_host.inc:415–583,776–794|Old rows are cloned or fresh, advanced by AdvanceWeight, mutated and fenced before exchange. Look-only borrowing changes metadata. The previous-tick script admission only changes which valid image is used. Turret commit also uses SetAnim.|
|generic_host.inc:257–274,309,539,792|All three foreign MG substitutions use the same name map. The ATR audit reproduces unique case-insensitive lookup and parent checks for both groups. Its 50 rows span 1397–1446 and miss all nine ordinals under study. No invariant on the incoming MG clocks is needed.|
|face_frame.inc:394–421,512–592 and scripted_frame.inc:204–226|A clone commits whole, or C1ClockWriteNode journals complete nodes. C1ClockExchange swaps complete nodes in either direction. Frame weights use the snap/advance rule. Generic clock writes phase/cycle. Named and scripted clock steps preserve weight pairs from their input rows.|
|scripted_prefix.inc:211–223, named_notify.inc:55|Scripted replacement clones the owner and runs SetAnim. Named advancement uses the existing node clock. Neither reconstructs weights from a pose packet.|
|xanim.inc:92–162,218–231,268–302,342–385|Optional native import starts from the same dense server rows, including materialized ancestors. Project, publish, and restore use complete server clocks or saved dense clocks. No client-to-server import.|
|face_frame.inc:456–481 and qcommon/cod1_xanim_{instance,commands,clock}.h|Mirrors install complete numeric rows, or empty rows on removal. Failed closure restores the committed view. Ensure uses zero initialization and SetGoal. Command stores use SetGoalInner/ClearGoalInner. Frame advance snaps or interpolates. Clock edits change time. Client publication copies away from server.|
|Current-root, locomotion sample, DObj, pose and scripted record projections|Weight exports feed consumers and do not write back into the dense common rows.|

These cases cover the pinned source writers under ordinary owner isolation and valid storage. The review includes the optional native route without relying on a cvar inferred from log silence. It assumes the installed catalog, normal FP environment, source-to-module binding by the integration owner, and no external memory writes. The fingerprint protects the reviewed source set against drift. It does not mechanically prove absence of aliases in arbitrary C.

## Applying the invariant

The installed catalog gives 282 → 281 and 284 → 283, both then 254 → 5 → 4 → 0. No sync flags occur. The two forced-restart arguments are zero. Both leaves receive goal one. Each SetAnim raises every missing ancestor goal before Active. A leaf is its own descendant. All currents on each path are now positive. The second call cannot change the first leaf or its immediate parent. Thus both Active tests succeed. Later SetWeight targets 283, 255 and 281 have 1, 19 and 1 children, bypassing leaf reset. This does not exclude restarts by unrelated commands, prove an old time value or infer anything about client presentation.

The header ordinals are 282,284,283,255,281. A63Rows stores snapshots in order **283,255,281,282,284**. The first audit trial incorrectly used header order for snapshots and rejected the unchanged-leaf assertion. Correcting the offsets gives bit-exact replay of the three post-SetWeight current/goal pairs from Mid, including the float rounding of delta and remaining. The count of commands and distribution of inputs are outputs. Neither a per-owner count nor a split by tick is an acceptance rule.

|Target|Zero request|Positive below E|Positive effective|
|---|---:|---:|---:|
|283|7|14|7|
|255|0|0|28|
|281|21|0|7|

The retained input yields 28 commands, 56 leaf decisions and 84 non-leaf decisions. All five visible pairs satisfy the invariant at all three checkpoints. The isolated test rejects nine checksummed corruptions and separates 81 admissible patterns from 175 containing an impossible row among four representative states per ancestor. No GAME change or further G_Printf payload is needed. No game, compilation or new instrumentation was used.

## Recheck

Supply the ordinary-src directory of iteration-0660, installed pak5.pk3 and the retained E0662 observer console. The raw SHA binds the result to that capture. The catalog member and all 468 files in the two source directories are independently bound. Run the separate campaign admission and completeness checks before interpreting the result.

~~~powershell
$a = 'docs/coordination/work/audio-a66'
python -I -B "$a/audit.py" $ordinarySrc $pak5 $consoleLog
if ($LASTEXITCODE) { throw 'audit' }
python -I -B "$a/test.py" $consoleLog
if ($LASTEXITCODE) { throw 'negatives' }
~~~
