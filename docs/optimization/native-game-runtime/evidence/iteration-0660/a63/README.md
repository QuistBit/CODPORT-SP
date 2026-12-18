# A63 • Ordinary E0662 UPDATE_PRONE receipts

## Evidence boundary

The 28 reported method 9 lines establish that ActorProneRun reached its debug print with ok set for a script request. The print precedes ActorControllerGenericSourceFinish. It has no generation, animation ordinals, tree tick, revision or weights. ActorProneMath first calls C1APR14_Active. An absent start, disabled state or expired exit can bypass the mutation while the script path still prints. A nonzero start alone does not exclude disabled. When active, forced evaluation computes three goals. ActorProneApply validates the notify-free paths, calls SetAnim twice, then SetWeight three times if weightsChanged. A successful command can reproduce the old values or overwrite its own intermediate targets. A61 demonstrated both real writes and stable goals at the component boundary.

E0333 build_prone_command.py used the saved graph header and the live graph after ActorProneWrite. Its POSTURE_COMMIT distinguishes ticks, ordinals and revisions. The earlier NATIVE_PRONE_COMMAND.json gives 14 previous and 14 current commands for each of two profiles. Neither split establishes the current E0662 order or individual weight results. Follow-up data are needed for that claim.

## One private include

Use a fresh isolated output. Keep the matching CHANGE.json beside ordinary-src and all siblings of this directory in place.

```powershell
$a = 'docs/coordination/work/audio-a63'
python -I -B "$a/stage.py" $ordinarySrc $out
python -I -B "$a/test.py"
python -I -B "$a/read.py" $completedConsole
```

Check each exit. The generator verifies the E0662 manifest and 12 source pins. Only src/game/gsc_host/g_cod1_actor_active_prone.inc changes. Input SHA256 is 2915c39cce65ca26d03d9199d21af353b534b01663b0ddaea5a9ddca755773a8. Output SHA256 is 3d08c1b7ca1ea975ef375f8dc6094f7f1e63ad3527c660950b0ca2f4434e43ed. Verify that g_cod1_entity_host.c consumes this include and the same GAME private SetWeight path, compiler flags and ABI. Revert by omitting the overlay. No production or A61 files changed.

The overlay adds 384 bytes to a private stack mutation and a 776-byte print buffer. It counts only calls returning success. No clock read, host query, allocation, new callback or new logging site is added. The existing debug print retains its guard and first line. An active command with two and three returns appends one 775-byte line in the same call. Combined conservative formatted size is below 1000 bytes for x86 field widths. Check actual downstream print limits and line ordering before acceptance. Stack space, copies, formatting and log volume are additional diagnostic costs. The observations do not set success, skip a check or change the outgoing script result. This is a text-only proposal, without compiler or live validation.

The saved graph is a shallow header. Only tick and revision are read from it after commit. Snapshots come from the validated private stage before the first SetAnim and after both, then the live dense graph after the guarded commit and paired numeric publication. The stage must already carry the same tree tick. The selected early path additionally requires ActorPhaseCommandBegin and revalidation of the lease, prior phase, frame and resources. A frame itself lacks the VM command grant. The reader accepts a prior row only at level.previousTime with a 50, 100 or 150 ms gap and a current row only at host time. Ordinary selected script commands must leave the tree tick intact and advance its revision by one. The sampled prone tick can stay unchanged on a repeated numerical pose.

## Record and verification

Each of 96 words is eight hex digits. Word 95 is the FNV-style rolling checksum over words 0–94. Multiword integers use low then high. Binary32 values remain raw unsigned words.

|Words|Meaning|
|---|---|
|0–8|Sequence, slot, generation, epoch, lease serial and staged tree identity|
|9–13|Host, previous GAME, saved graph, live graph and private stage ticks|
|14–19|Saved and live revisions, previous and current prone ticks|
|20–30|Two SetAnim ordinals, three actual SetWeight targets in call order, three requested weights, three script scalars|
|31–34|Successful SetWeight and SetAnim counts, live lease/runtime/catalog/tree identity check, actor index|
|35–94|Three sets of five rows, in weight-target then script-pair order. Each row gives current weight, goal weight, phase and cycle|

The reader requires one fresh diagnostic module, g_debugMove above 1 and a complete original log. Require separate process, map, input and supervisor receipts, absence of failed commands and proof of subsequent clocks. This is a success-only witness. It cannot detect an earlier failure that produced no success line or prove extra paired lines were never lost beyond the expected tail. It rejects missing adjacent receipts, inactive updates, malformed data, gaps, rebindings, inconsistent repeated ordinals and impossible revisions. It requires four commits each for 141 and 220–225, named pair 282/284 and three distinct weight targets. It reads target order rather than assuming 280/282/284. The 14/14 historical split is reported separately. A different valid route outside this shape needs its own scope review.

The oracle follows C1ATL14_SetGoalInner binary32 rounding, the 0x3a83126f cutoff, immediate and initial weights. It checks the three requested weights and each intermediate and final current/goal pair. The two observed phase/cycle endpoints and the intermediate state show visible changes only. A reset writing zero over zero remains invisible. Neither actual replay, next Step, native reimport, pose rendering nor VM origin is certified. A61 counted reset branches directly on its own inputs.

The synthetic suite passed two distributions, exercised temporary and persistent changes and rejected 27 corruptions. No E0662 log was consumed and no actual 282/284 change in that run is inferred.
