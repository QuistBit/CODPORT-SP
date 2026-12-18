# A53 • Ordinary GAME owner verification

Revision c84f39ca943a668ba16130e8de1b0002080ad905. The generated option redirects one include in g_cod1_actor_aim_at_pos.inc to a private 53-line GAME input. The following prone include sees the same static implementation. Only the two files named by manifest.json under delta are staging inputs. Both original src/qcommon/cod1_actor_aim_weight14.h and tools/tests/xanim_commands_test.c keep their original Git bytes. The latter was not run.

## Decision

Use the private projection if the common file must remain byte-identical and the integration already generates an isolated build tree. It is generated from verified A45 and A48 inputs. No parallel maintained copy of SetWeight is checked in. The generated file contains the 49-line A45 header with a relative dependency and the A48 configuration guard, plus the original include as fallback. Both wrapper and inner function retain internal linkage. A53 has no instrumentation in the selected GAME code. The counted allocator and callback fixtures belong only to owner.c.

A48 remains smaller for a permanent ordinary source change when a conditional change to the shared header is acceptable. A53 trades that edit for an extra generated input. Do not maintain a second handwritten function or install both variants. A leaf-only shortcut would have to repeat the FP scope, validation and sync selection and would leave different behavior on synchronized paths. No extra optimization of that kind is proposed.

## Reproduction

Use an existing checkout containing the pinned Git object and A45, A48 and A53 helper files. Choose fresh private paths $probe and $tu. Stop after any unexpected process failure. Capture the three indicated stdout files as bytes or UTF-8. Avoid a UTF-16 PowerShell redirect.

```powershell
$a = 'docs/coordination/work/audio-a53'
python -I -B "$a/prepare.py" $probe
& "$a/probe.cmd" $probe
& "$probe/driver.exe" | Set-Content -Encoding ascii $runLog
python -I -B "$a/unit.py" $probe $tu | Set-Content -Encoding ascii $depMap
& "$a/unit.cmd" $tu | Set-Content -Encoding ascii $compileLog
python -I -B "$a/verify.py" $probe $tu $depMap $compileLog $runLog
```

The driver ran under MSVC x86 /O2 /GL /fp:precise /MP1 with checked allocations. The ordinary g_cod1_entity_host.c compiled separately with the pinned GAME recipe plus /MP1 and include tracing. 392 private input files were collected, including fallback headers. The active include trace selected the private weight file exactly once. Of 2077 compiler warnings, 2070 were C4102. None named either changed input. No baseline warning comparison or GAME link was performed. Rebuild the consumer as part of the leader's own closure and verify final ABI there.

## Why the transaction can use this

The ordinary mutation bodies set up all notify and resource checks before calling 109 and 110 in order. SetAnim 109 must continue raising ancestors. The change applies only to SetWeight 110. After target and whole-tree validation the allocation can still fail at the same ordinal and size, 66496 bytes for the dense GAME owner. Only one 32-byte target is initialized in that storage. The existing SetGoal runs against that target. Its refusal leaves all nodes unchanged. On success the target is copied into the private outer stage. At this point every node equals the reference temporary array, byte for byte. The rest of the identical sync tail reads that complete state. It has no refusal or callback. It resets inactive phases and cycles or propagates the same sync values through descendants and the ancestor path. All subsequent operations see the same post-state under the same FP scope.

The logical transfer per successful inner call drops from 132992 to 64 bytes. Allocation size, count and the outer ownership transfer stay in place. Timing and actual memory bus traffic are unmeasured.

Keep C1AGT14 validation, its disjoint ranges and bounded ancestry, a sole mutable writer, stable definitions and unchanged FP restoration. No borrowing of published nodes, escaped scratch, callback during the sync tail, allocator alias or later fallible operation within that tail is allowed. A second or third weight can fail after modifying earlier targets or sync descendants. Core must retain the private ActorGenericClone or fresh storage and discard it after any failed mutation or postcheck. Preserve the ordinary same-tick restrictions, revision guards, callback checks, active assets, face, MG, command and lease checks. Map-specific authorizations from E0660 do not extend to this revision.

## C evidence and limits

owner.c exercises actual extracted owner record types, clone storage, two-entry pool, name lookup, ActorAimApply, ActorProneApply, the currentFence predicate and the non-Look publication statement. Aims use six original calls, active prone uses three, updates use two plus three. The typed owner uses 2078 nodes and a 266008-byte owned block. Frame and update requests are synthetic. Resource callbacks, the Aim context, actor/entity snapshots and lease lookup are reduced fixtures. The isolated test omits time advancement, full resource checks, direct and Look paths, MG, face and command publication. Compiling the real TU separately checks source integration.

532 differential cases produced identical results, allocation sequences, node bytes, notify state, active name and revisions. The matrix crosses three mutations, four synthetic topologies and both clone pool states. It includes no sync, active and inactive sync, and a descendant propagation case. The latter exercises the kernel and does not assert availability of that exact asset topology. There were 24 ordinary commits, 484 refusals and 24 deliberately unsupported epoch-only counterexamples. All allocation failure positions, post-closure refusal, blocked note paths, invalid phase, invalid weight, stale lease, changed context, changed snapshot, cancellation and revision conflict are covered. FP control modes are checked after each pair.

The initial assertion expected a bare epoch write inside current(ctx) to refuse. Both variants accepted it. Lines 557–561 of g_cod1_actor_generic_host.inc compare the generic epoch before that callback. The later predicates check cancellation, identity, snapshots and revision. A synthetic epoch-only callback that reports success and leaves all remaining checks valid passes this isolated fence. The harness now retains that counterexample and separately verifies refusal for an epoch change before the check, a changed lease generation, and an epoch change accompanied by cancellation. The ordinary reset and retirement paths set cancellation when busy, and ActorGenericBuild rejects busy entry. ActorGoalLease also rechecks allocation. This counterexample does not demonstrate a reachable live reset race. Any future authority able to change epoch alone while busy would require a separate review.
