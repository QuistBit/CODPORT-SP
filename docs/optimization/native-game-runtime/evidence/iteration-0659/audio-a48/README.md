# A48 - ordinary GAME SetWeight proposal

The only proposed source delta is src/qcommon/cod1_actor_aim_weight14.h from c84f39ca943a668ba16130e8de1b0002080ad905. Functions in this header have internal linkage. No DLL API, GSC, scheduler, tree layout, server clock or probe is added. No tracked production file was changed.

## Reproduction

Run in the existing repository. The destination must be fresh. Use only build/worker/a48/set01/src/qcommon/cod1_actor_aim_weight14.h from the checked private result. The six other headers are pinned test inputs.

    $a = 'docs/coordination/work/audio-a48'
    python -I -B "$a/prepare.py" $fresh
    & "$a/probe.cmd" $fresh
    & "$fresh/driver.exe"
    python -I -B "$a/check.py" $fresh

Stop on a nonzero exit. The generator uses git show on pinned blobs, checks the direct-reference list outside documentation and verifies all seven qcommon headers against A45 after explicit LF to CRLF conversion. The two selected projections match the ordinary header and the non-instrumented A45 header after LF normalization. RESULT.json lists both line endings. A second generation matched. A46 instruments an alternate include and requires its earlier pinned header. Keep that experiment separate.

## Consumers

* g_cod1_entity_host.c:21 gates the host body on COD1_GSC_TEST_WIP. Lines 1494 and 1495 include g_cod1_actor_look_host.inc, then g_cod1_actor_active_prone.inc. Look line 147 includes g_cod1_actor_aim_at_pos.inc whose line 2 introduces SetWeight for both consumers. Aim line 37 issues three weights after three SetAnim operations, prone line 32 issues three when weightsChanged after its optional two SetAnim operations.
* Only game in tools/windows-x86.json lists the host TU. Its group has no header substitution. Both tools/build_windows.py and tools/build_windows.ps1 use this recipe and tools/windows-headers.json. No mapping redirects the weight header, as key or value. No direct reference appears in wolf, CGAME, UI, renderer, botlib or splines. CGAMEDLL is distinct from GAMEDLL. Rebuild the entity host and relink GAME, checking actual /sourceDependencies and flags before reusing other objects. A47's 57-object receipt belongs to a different measured tree.
* src/game/game.vcxproj lists Debug and Release Win32, both defining GAMEDLL, with the entity TU set to C11. The adjacent Strict setting belongs to author_fog. src/CoD1.Build.props defaults to water50 with GSC enabled. scene, water, water50 and packed allow GSC on or off. base defaults off and rejects on. With GSC off this consumer is absent. Runtime cvar selection is separate. The proposed branch requires GAMEDLL, MSVC x86, non-Clang and active COD1_GSC_TEST_WIP. Other builds retain the original branch. Debug, non-Windows, PGO, user property sheets and alternative toolchains were not built.
* Additional consumer tools/tests/xanim_commands_test.c:7,74 uses SetWeight as its reference for C1XANIM_SET_WEIGHT. A global unconditional edit would also change this oracle. Its checked runner defines neither GAME nor the GSC switch on cl or cc. It still obtains the original dense body. A custom build defining both could select the candidate and must not serve as the independent oracle. The test clears flags before calling SetWeight, then processes cursors separately. Kernel refusal alone does not undo those caller-owned effects.

## Failure, aliasing and FP

The first gate remains target < count and C1AGT14_Valid. The full validity check bounds count to 1-4096, rejects overlapping definitions and node spans, verifies parent chains to depth 64 and validates the node domain. The cached topology branch still checks ranges and falls back for exceptional node values. Valid allocated arrays and nonconcurrent ownership are preconditions. Count times 32 cannot overflow here. malloc is still requested for the whole array. NULL returns zero before any output write. Only the target is initialized in that temporary storage. The existing SetGoal runs there. Its rejection reaches free without publishing to n.

After the final possible refusal, a successful target replaces n[target] on the caller's private stage. All other nodes still equal their control counterparts at this point. C1AGT14_Active and C1AGT14_Descendant receive this complete array. No change to root treatment, target rate, traversal, sync lookup, phase/cycle resets or ancestor writes. This tail has no rejecting operation or external callback. A new late refusal, reentrant observer, aliased storage, concurrent reader, or access to uninitialized scratch rows would invalidate the proof. A change to SetAnim cannot follow by analogy because it can still reject while raising ancestors.

The original noinline wrapper still saves the x87 image and MXCSR, installs 0x027f and 0x1f80 and restores both on return. The nested SetGoal wrapper remains intact. The small /MP1 /O2 /fp:precise /GL /LTCG x86 test uses actual malloc and no counters. It compares all 2,078 rows and checks x87 control and MXCSR under nondefault rounding, including bad weight and target rejection. It does not measure exception traps, the entire x87 register stack or elapsed speed. The local MSVC 14.52 map and disassembly show count shifted by five, malloc followed by a NULL branch returning zero, and free in each kernel. The control has two direct memcpy calls and the selected arm has none. This is a compiler-shape test. A45 already injected allocation failures. A different linker, whole-program context or PGO may require a new inspection.

## Rollback and migration limits

ActorAimTransaction selects Core or its ordinary wrapper. ActorProneRun calls Core. Neither ActorAimApply nor ActorProneApply qualifies for direct generic/face commands or Look-only borrowing. Existing rows take ActorGenericClone at Core line 467. Mutations stay private through postchecks and currentFence. Owner, lease, cancellation, epoch, revision and snapshots still govern publication. Lines 583-585 replace the owned row on success or release the stage. An accepted first weight followed by a second allocation failure leaves a changed private stage. Borrowing the live nodes or undoing only one target would leave earlier edits and potentially sync descendants exposed. The outer transaction must survive intact.

Ordinary Core:426 grants animationCommand to generic, scripted and face mutators only. In this branch a selected face clock with old tick before now can refuse Aim or prone at line 499. The measured branch can authorize early VM prone explicitly. Ordinary prone:95-96 also lacks ActorMapInitialProne. Do not transfer initial_map counts, timing, call frequency or acceptance from E0658. An ordinary game acceptance still requires matched live coverage of Aim and prone including failed transactions, correct ownership, animation and notifications. Revert by selecting the original pinned header and rebuilding its consumer.
