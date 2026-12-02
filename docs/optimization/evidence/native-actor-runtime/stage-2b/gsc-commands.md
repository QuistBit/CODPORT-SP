# Specialized GSC animation commands in GAME

In the B02 Training run Foley (owner 199, generation 228) issued 17,907 eye `SetAnim` calls through the compatibility transaction before the second M1. A different actor (223/1) issued 1,004 additional native eye calls. Original `maps/training.gsc` lines 1630–1643 instruct Foley to look at the player and later alternate between the player and runners. Original `animscripts/look.gsc` lines 163, 246–282 update four directional clips and the straight-eye branch every 0.05 simulated seconds. Lines 288–294 clear four directional goals on exit. In the log, 3,495 logical ticks have five calls and 48 ticks have nine. The nine-call ticks include four clear goals and five regular goals. All 3,543 ticks fall on the 50 ms boundary. The sum of Foley’s measured eye transactions on these active ticks averaged 0.4841 ms (p95 0.7777 ms). The source ordinals 1610–1613 identify leaves. Ordinal 1614 identifies a branch that can contain a dialogue registration. These identifiers are used only for reporting. [B02 command trace](../stage-2/gsc-command-seam-candidate.log.gz)

| Original GSC from the local research archive | SHA-256 |
|---|---|
| `maps/training.gsc` | `bb86a2a21f3fa39c8e53ecc59d47c099095a719aa11e59c56d7f87eb24170315` |
| `animscripts/look.gsc` | `46bc655a0a035d47fd57ade91f27e8ac0f7e910c896ad8c17ea99a89e9e6bead` |

## Ownership and publication

The published actor's lease, same logical tick, unmounted state, tree revision and indexed registration state determine whether a GSC request can use the sparse transaction. An unflagged `SetAnim` on an unsynchronized branch or leaf needs no foreign cursor data. The source command first clears its target token, then rephases the target. A sync ancestor can also rephase descendants and reset cursors on the ancestor path. That case requires available metadata for the current registrations. A specialized actor lacking the preconditions takes the compatibility route before staging. [Command admission](../../../../../src/game/gsc_host/g_cod1_actor_locomotion_resources.inc#L305) · [Transaction selection](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc#L434)

The FACE provider accepts its two flagged knob methods on leaves of its published resource bank. The bank maps ATR ordinals to the original note metadata. A sync ancestor selects the compatibility path because a registration in that group could require a different bank. Direct FACE uses the same atomic transaction as specialized SET and checks its own resource revision after the caller's final authority check. The selected frame is initialized only when publication succeeds. [FACE admission and mutation](../../../../../src/game/gsc_host/g_cod1_actor_face_frame.inc#L142) · [Final authority check](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc#L512)

During external callbacks the established GAME read view and committed XAnim tree retain their old contents. The command journal remains private across reentry. Once callbacks have completed, the transaction projects its changed cells into the existing provider read view and verifies active assets, flags, selected frame, clock closure, owner identity and both revisions. A rejected check restores the original numeric cells, registration generations, pending receipts, sorted names and serial. Successful publication advances the owner revision once. The temporary storage scales with the changed rows; registration changes may also save the existing name prefix and one insertion slot. [Projection and restoration](../../../../../src/game/gsc_host/g_cod1_actor_xanim.inc#L330) · [Asset and frame validation](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc#L341)

## Original SET cancellation

Original ENGINE `47E5D0..47E691` has SHA-256 `0925d66df2432705c91d82f3da729e8c3b77e4336e0c9a2ea275845d5f127cd2` in image `4ab9724df2d2f85d9eeaece6982b5856ab4bab4c227d1673704eecd0c2ff2ef9`. Its call at `47E60A` enters the goal and registration setter. In the server context the following instructions update the shared registration.

```asm
0047E60A  call 0047DD90
0047DEB8  mov word ptr [esi+4], bp       ; supplied token
0047DED6  mov word ptr [esi+2], 0FFFFh   ; cursor before subsequent selection
0047DF0A  mov word ptr [esi], 0         ; clear selected descendant on this path
```

The original-code fixture sets an active leaf to weight 1 with token 21, then issues the same weight and rate with token 0 and a 0.1-second blend. The cursor changes from 0 to −1, token 21 becomes zero, and every recorded clock field in both contexts remains bit-identical. A separate instruction sequence sets the weight of an unsynchronized branch to 0.25 while its child owns token 21. The child's full row is identical before and after. Both witnesses repeat in two native child orders, comparing every present ordinal with the C implementation. B02 `ActorIndependentNamedSet` called a numeric setter and compared the clocks on each registered path. Numerically identical clocks could leave that target's name alive. B03 follows the original cancellation and retains names on unaffected descendants. [Original instruction fixture](../../../../../tools/tests/verify_retail_xanim_commands.py) · [Sparse goal setter](../../../../../src/qcommon/cod1_xanim_commands.h#L203) · [Control implementation](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc#L643)

## Measured Training commands through the second M1

Both B02 and B03 solo observer runs completed with exit 0. They used the same Wolf executable, CGAME visual observer and UI DLL. Both GAME builds use the same QPC instrumentation immediately around `ActorGenericTransactionCore`. The interval includes validation, nested operations, staging and publication, and ends before printing the sample. The ordered comparison aligns the same actor lease, dispatcher, method, target and stop, scalar bits, notification-name hash, most recent course assignment and acceptance. Physical keyboard input changes the length of the two routes. Of 30,871 and 30,454 calls respectively, 14,588 could be aligned by that rule. [Provenance, counts and measurements](gsc-dispatch-b03.json) · [B02 trace](../stage-2/gsc-command-seam-candidate.log.gz) · [B03 trace](gsc-b03.log.gz)

| Accepted calls through the second M1 | B02 native / compatibility | B03 native / compatibility |
|---|---:|---:|
| All observed GSC animation transactions | 6,995 / 23,876 | 28,507 / 1,947 |
| Foley eye SET (actor 199/228) | 0 / 17,907 | 17,439 / 0 |
| FACE provider | 0 / 2,264 | 2,249 / 0 |

| Ordered matched inputs | Count | Mean B02 → B03 (ms) | p95 B02 → B03 (ms) | Maximum B02 → B03 (ms) |
|---|---:|---:|---:|---:|
| Foley eye SET moving from compatibility to native | 8,724 | 0.08967 → 0.04264 | 0.1471 → 0.0738 | 1.0042 → 0.9499 |
| FACE moving from compatibility to native | 968 | 0.20977 → 0.05063 | 0.2984 → 0.0666 | 1.5354 → 1.3623 |
| Other actor's eye SET already native in both runs | 250 | 0.02449 → 0.05595 | 0.0433 → 0.0646 | 0.4498 → 0.6279 |

On each tick where Foley issued eye SET, the summed duration of these transactions averaged 0.4841 ms across 3,543 ticks in B02 and 0.2322 ms across 3,450 ticks in B03. The corresponding p95 values were 0.7777 and 0.3897 ms. These active-tick samples are measured separately in each run. A different actor had slower matched eye SET calls. This measurement covers the GSC animation transaction within GAME. FPS and the complete server frame need the separate quiet route measurements. [Quiet route comparison](paired/b03-initial/disjoint-game-stages.json)

```powershell
$Audit = "docs/optimization/evidence/native-actor-runtime"
python "$Audit/stage-2b/compare-dispatch.py" "$Audit/stage-2/gsc-command-seam-candidate.log.gz" "$Audit/stage-2b/gsc-b03.log.gz"
```

## B03a positive weights below the engine threshold

The GAME wrappers for `setflaggedanimknob` and its restart variant enter `0x20037620` from `0x200377B0` and `0x200377C0`. GAME checks the script-supplied weight against 0 at `0x200376E6..0x20037702`. Exactly zero raises the parameter error. A positive 0.0005 passes. The syscall at `0x20037786..0x20037788` enters ENGINE operation 100. GAME returns without reading its return value or pushing a script result. [FACE wrapper verification](face-commands.md)

For that same 0.0005, original ENGINE `0x47D8B0` clears the numeric goal at `0x47D8C9`, applies sibling handling at `0x47D8DD`, then calls `0x47E5D0` at `0x47D8F7`. If the target has no allocated row, its token has no destination. The original still updates the ancestors and the knob still cancels a named sibling. If the target already has a row, its replacement token and cursor are present at a zero goal. The separate SET test retains a sibling when a knob would cancel it. Both native child orders compare against the original instructions. [ENGINE witness](../../../../../tools/tests/verify_retail_xanim_commands.py)

B03 required a destination row for every flagged request and would discard valid sibling and ancestor effects in the absent-target case. B03a commits the original sparse changes and allocates a host generation only if the target owns the new token. The tests check absent, existing and re-registered targets, cancellation of another generation, an exhausted 64-bit host serial and the rejected exactly-zero script weight. Dense-control behavior is still separately selectable. [GAME adapter](../../../../../src/game/gsc_host/g_cod1_actor_xanim.inc#L239) · [Dispatcher fixture](../../../../../tools/tests/xanim_game_command_test.c)

In the final B03a combined visual and same-input run, 32,046 of 34,355 calls used the sparse dispatcher and 2,309 used compatibility. All requests were accepted. All 20,662 Foley eye SET calls and all 2,407 FACE calls used the native route. None of the 4,734 flagged requests supplied weight zero or a positive weight below 0.001. The component fixtures therefore provide the evidence for that edge case. This longer run also contains a reference clock observer, so the command timing comparison above uses the separate B03 run. [Final routing and module hashes](gsc-dispatch-b03a.json) · [Final command trace](gsc-b03a.log.gz)

```powershell
python "$Audit/stage-2b/compare-dispatch.py" --routing-only "$Audit/stage-2/gsc-command-seam-candidate.log.gz" "$Audit/stage-2b/gsc-b03a.log.gz"
```

## Reproduce the component checks

Run in an x86 MSVC developer shell with Python and Unicorn and the local original game assets. `$RetailImage` identifies the fixed-up ENGINE binary with the hash above and `$Game` identifies the original CoD installation. The SET suite also runs without `--retail`.

```powershell
python tools/tests/run_xanim_commands_test.py --retail $RetailImage
python tools/tests/run_xanim_face_command_test.py --game $Game --retail $RetailImage
```

The SET suite checks the producer, journal isolation during a real public predicate callback, pending receipt rejection, external revision loss, cancellation on a reached leaf and rollback after projected resource validation. A separate case sets a branch with an independently registered child and compares both registration and client clock. The common numeric differential checks 1,296 accepted inputs across 12,960 rows; the original-engine sequence checks 46 transitions across 302 present rows, followed by the reached-weight cancellation witness. The FACE fixture loads actual clip and ATR inputs to exercise both flagged methods. [SET test](../../../../../tools/tests/xanim_game_command_test.c) · [FACE test](../../../../../tools/tests/xanim_face_command_test.c)
