# A47 - E0658 and two SetWeight builds

## Exact local inputs

Use the preserved iteration-0656 directory under build/native-game-runtime with its original sibling iterations on Windows. The Word recorder and A40 must already be present. Keep the scripts under adjacent audio-a42, audio-a43, audio-a45, audio-a46 and audio-a47 directories. The scripts use private, immutable response and dependency files. The absolute build paths inside those files are never emitted into the committed report.

From sp-audio, with PowerShell variables for the E0658 directory, a fresh output directory and private A38 input directory, the generation sequence is

    $a = 'docs/coordination/work/audio-a47'
    python -I -B "$a/audit.py" $e0658 $auditJson 'build/worker/a38/set01/inputs'
    python -I -B "$a/stage.py" $e0658 $pair
    python -I -B "$a/test.py" $e0658 $pair 'build/worker/a46/baseline/mode0.log'

The optional final argument to audit.py verifies all 100 active A38 CGAME input files. stage.py rechecks their manifest, identity of the DLL and the baseline copies. Read-only pins in PINS.json include the actual link response, 60 MSVC dependency files, seven module manifests and LF-normalized prior helpers. The MSVC receipts are location-specific. A different checkout, tool regeneration or changed dependency paths may invalidate these pins. This is a recreation from retained evidence, not a generic source checkout builder.

Two generations matched byte for byte in all 17 files. Use build/worker/a47/pair01/{baseline,candidate} and the adjacent PLAN.json. Each side contains seven replacements and one new header under src. Use the complete E0658 profile-src as the input tree for each side, including tools. A sparse overlay on an include path alone cannot override quoted relative includes in unchanged files.

## Closure

| GAME translation unit | Retained local inputs including source | Changed or redirected files |
| --- | ---: | --- |
| g_main.c | 53 | g_cod1_frame_profile35.h |
| g_cod1_gsc_test.c | 280 | g_cod1_frame_profile35.h, g_cod1_native_thread_frame.inc, g_cod1_vm_profile53.h, g_cod1_trigger_queue_host.inc |
| g_cod1_entity_host.c | 453 | TU, g_cod1_actor_aim_at_pos.inc, g_cod1_actor_active_prone.inc, private weight header |

All three belong to the same compile group without revision substitution. Rebuild them against one coherent tree. Verify the three dependency JSONs in a dedicated directory after each build

    python -I -B "$a/after.py" "$pair/PLAN.json" baseline $stagedBaseline $baselineDeps
    python -I -B "$a/after.py" "$pair/PLAN.json" candidate $stagedCandidate $candidateDeps

The dependency check passed on a model derived from the exact MSVC files and rejects the original weight header, foreign revision, missing TU and duplicate TU. There are no new compiler receipts yet. Require the complete source digest, matching local paths and the E0658 compiler, target, external toolchain, warning policy, link order, ABI 86/61 and exports before any runtime comparison. after.py checks the staged src digest and local dependency sets only. Use the leader's checks for actual object, toolchain, response and DLL provenance.

The original 60 linked objects matched GAME.json and reused.json. The 57 outside this delta may be reused with the same checks. The two measured sides differ only in g_cod1_entity_host.c (variant tag) and cod1_actor_weight46.h (kernel). Reuse of the other two newly compiled objects between sides also requires matching inputs and compile settings. The old cod1_actor_aim_weight14.h stays on disk but the entity TU must no longer include it. The predicted count stays at 1,117 GAME inputs with a one-for-one swap. The source count rises from 1,999 to 2,000.

A42 starts with the A40 frame header. A43 consumes the A42 header, using the existing GSC profile API. A46 consumes the A40 entity host and A34 prone include. A45 is applied in memory to the original weight header only for the candidate. A46 instruments that result as a private include in both variants. Do not separately install A45 into the old public header for this experiment.

### Other modules and copies

None of the changed inputs appear in the CGAME, wolf, renderer, botlib, splines or UI manifests. The GAME copy of cod1_actor_generic_tree14.h differs from A45's component input by two A29 phase hooks in SetAnim after LF normalization. Removing just those hook insertions gives the original digest. Never replace that header in the measured build. The common node clock is unchanged.

CGAME group 572A and wolf group 541A refer to the distinct 541A generic-tree copy. The 100 active A38 inputs match the recorded DLL source closure. After alias resolution and LF normalization, four A38 files still differ from the profile tree. They are listed in RESULT.json. Keep the accepted A38 CGAME, diagnostic ENGINE and UI DLL. Do not derive a replacement CGAME from profile-src. No independent new binary or ABI verification is claimed.

## Transaction authority and rollback

Both AimAtPos and ordinary ActiveProne invoke this SetWeight implementation. A45 prepares one target before the last fallible operation. It retains full admission, the same malloc size, failure and free, FP scopes and existing sync traversal. A successful edit can change the target, sync ancestor, path and descendants. Only the private outer stage may be modified. The post-goal tail has no callback or rejection site. A new fallible step there would require a new rollback design.

Neither earlier SetAnim commands nor later writes are covered by a single-row undo. Allocation failure on the second weight, owner replacement or a failed final current must still abandon the whole stage. Never borrow the live tree. Initial map commands use their existing journal. No new permission to write live notification state, change clock ownership or skip current is implied. To revert only A45 use the baseline overlay including its tag. To remove the experiment entirely select unmodified E0658 and its original binaries.

## Complete raw logs

Preserve the existing E0658 setup including g_cod1FrameProfile=1 and g_cod1AnimProfile=1. Use one complete raw file per run, including shutdown, with only one measured Training interval in each. Supply the entire path first to the raw reader. No --first or --last filtering, concatenation or reconstructed events. The supported analyzer is build/worker/a46/profile46-v2.pyz. Generate it if needed with the original profile43.pyz

    python -I -B docs/coordination/work/audio-a46/pack.py build/worker/a43/profile43.pyz $reader
    python -I -B $reader $baselineLog
    python -I -B $reader $candidateLog

The following wrapper runs the same reader, stores stdout bytes intact and checks the file hash before and after against the accepted interval. Use a fresh destination each time. The first form accepts either tagged side. The second requires baseline followed by candidate.

    python -I -B "$a/report.py" $reader $singleReport $oneLog
    python -I -B "$a/report.py" $reader $pairReport $baselineLog $candidateLog

Require exit zero and summary.json. The wrapper preserves all A38/40/42/43/46 checks. Its paired comparison also requires equal counter groups and argument-order digest. A collision remains possible. Require comparable work windows, owner histories, output projections and proven binary identity separately. complete_emission does not establish full_profile_proven. Treat a failed profile_request_span_match as a bar to attributing whole-run costs.

Inspect difference_by_lane by path and verdict. The synthetic joined fixture differs by 398,784 bytes solely in aim/pass. The retained x86 failure fixture also contains 598,464 control bytes in aim/fail, including a failure after all three inner successes. These fixtures do not establish nonzero Aim traffic in a future Training run. no_calls, started_without_three_successes and outer_failed_after_three distinguish separate cases. An input copy before SetGoal refusal remains real work. A nonzero byte difference alone proves neither a changed weight nor a change in wall or CPU time.
