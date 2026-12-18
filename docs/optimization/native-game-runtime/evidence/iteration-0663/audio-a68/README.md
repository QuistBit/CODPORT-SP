# A68 • First nested SOURCE capture on the E0660 baseline

## Integration handoff

The prepared directory build/worker/a68/set01/overlay has exactly six replacements. Apply those relative paths over iteration-0658/baseline/profile-src in a private diagnostic composition. Preserve the baseline A42, A43, A46 and game controls. No production changes were made. The prior directory contains intermediate A54 inputs only. The host directory holds a byte-identical copy of the test host for the local include search.

* Rebuild gsc_fixture.c with gsc_vm_r237_frame_buckets.inc, gsc_vm_r243_thread_start.inc, gsc_vm_entity_entry.inc and gsc_vm_results.inc from the overlay.
* Rebuild g_cod1_gsc_test.c with the new g_cod1_vm_profile53.h. It owns the A52/A54/A64 storage and flush. Reusing the unmodified host object will not supply those symbols. In a separate overlay build ensure the original quoted header cannot take precedence. Check actual dependencies on both units.
* Keep the leader's normal object provenance, link, ABI, map admission, original input and complete shutdown gates. No link, code generation, binary inspection or game run occurred here.

The parent baseline link references iteration-0655's fixture object. The first dependency record comes from that build. The host comes from the E0660 baseline. Both compiler argument prefixes coincide. The syntax probe removed /GL and added /Zs, /MP1 and /showIncludes. One cl invocation processed the two inputs sequentially. Exit was zero. D9030 confirms that /showIncludes turns off multiprocessing. Existing C4101 in the turret spawn include and C4005 for INFINITE remain. The first offline verifier rejected C4005's continuation note. It now accepts that specific note and rechecks the original trace without rerunning cl.

The VM trace has 305 entries (295 distinct), including four changed includes. A52 moves the guarded gsc_r237_profile53.h and gsc_source_profile55.h from positions 251–252 to 245–246, zero-based. The remaining order agrees. The host has 504 entries (406 distinct), including one changed header, with unchanged order. The union covers 505 project inputs including the two sources and 127 external files. All were checked before and after. The trace SHA256 is 264d21ac5200ccb6b18f315d52c7563df26367c60a91811fe260c2a0db55ceea. The private inputs.json SHA256 is 1f75b67908fd191ad819e838d0437f3a50a29f87278fb2ce9dd70454e68d63dd.

## Preflight and replay

Use the same directory layout as the retained baseline. Use a fresh kit only to reproduce staging and compilation. verify.py can directly check the preserved set01 and its local input records. Check the original compiler exit separately in build/worker/a68/logs/x86.json. The dependency trace alone cannot certify process success.

~~~powershell
$a = 'docs/coordination/work/audio-a68'
$p = Join-Path $iteration0658 'baseline/profile-src'
$kit = 'build/worker/a68/replay'
python -I -B "$a/project.py" $p $kit
if ($LASTEXITCODE) { throw 'projection' }
& "$a/compile.cmd" $p $kit
if ($LASTEXITCODE) { throw 'syntax' }
python -I -B "$a/verify.py" $p $kit
if ($LASTEXITCODE) { throw 'closure' }
python -I -B "$a/test.py" build/worker/a54/set01/rows.txt
if ($LASTEXITCODE) { throw 'join' }
~~~

Use the accepted E0660 controls including g_cod1FrameProfile=1, g_cod1AnimProfile=1 and g_cod1VmProfile=1. Verify g_cod1VmSource and g_cod1VmBreakdown are both zero. Either detail selector at one takes a different R55 source dispatch and bypasses the selected root hook. Do not change queue settings. The projection uses a single GAME owner thread. Preserve all early passes including empty trigger waves and resumptions. A64, A54, A52 and A43 groups must be contiguous in that order. Do not truncate before normal flush.

After the leader has admitted a complete log and its accepted COST.json, run

~~~powershell
python -I -B "$a/source.py" build/worker/a46/profile46-v2.pyz $completedLog $costJson
if ($LASTEXITCODE) { throw 'evidence' }
~~~

The reader reruns the pinned A46 parser once, checks that the log did not change, checks the COST interval and frequency, and uses A60 conservation and A64 decoding. The windows are the whole observation, the complete ladder bins and the settled-to-17 bins determined for that same observation. They overlap. Do not add across windows. The E0660 baseline had 6222 early SOURCE invocations across 2220 early CURRENT calls, with 148242688 SOURCE QPC ticks. These historical figures provide sizing context only. No A64 data exist for that run.

## Reading the result

Each invocation has a one-based id and a direct parent id or null. Use generation, tick, early CURRENT call, root ordinal and serial together. A52 opens around the actual selected task after the task guard and dead-task exclusion. A54 times one synchronous thread site and two entity entry sites. A64 supplies the real preorder, helper counts, first Results dispatch, status and self. Later resumptions of the same task serial are distinct entries. Missing or extra children, mixed parent identity, invalid depth, negative residual, checksum failure, overflow or missing closure invalidate the measurement. An early helper return before selection can have no child interval. A task may also execute no Results statement. These states remain visible.

The reader checks every inclusive interval against its own disjoint remainder plus only direct children's inclusive times. root_remainder plus direct_ticks must equal the window's early SOURCE. An observed_children value of false gives no positive evidence of child costs. has_nested indicates depth beyond one. A stable entity self requires the A46 epoch and generation. A different self in the same invocation yields mixed. Method receivers, CPU, per-opcode time and exact causal responsibility remain unknown. No statement, non-entity self and unmatched identity are separate cases.

The test joins retained synthetic x86 A54 rows with newly constructed A64 metadata. Parent ids are null, 1, 2, 1. Of 55 ticks, 38 belong to direct children and 17 to the root remainder. Five edited parent inconsistencies are rejected. This covers the parent join. A genuine complete live capture, cost windows and storage headroom for children still need verification. The two 16384-row limits are independent. The combined 32768-row receiver buffer is sufficient only if both limits hold. Total static ledger storage is 3801144 bytes on x86. Two timer calls per child, Results visits and shutdown traffic perturb the observation. The A62 untimed control omits this A64 work. Any later observer-cost comparison needs identical A64 observation on both arms and matching task order and workload.
