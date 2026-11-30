# Repeating the Stage 1 Training measurement on Windows

Use an x86 Native Tools Command Prompt for Visual Studio, Python 3.10+ for Windows and a retail Call of Duty installation with the stock PK3 files. Run from the Stage 1 checkout. The commands below create two local build copies. Replace STAGE1 with the full revision containing Stage 1. Use that revision for the candidate even after the development branch advances.

~~~bat
set "STAGE1=<stage-1-commit>"
set "LAB=C:\cod-actor-lab"
set "ASSETS=C:\Games\Call of Duty"
set "KIT=%CD%\tools\tests\actor_owner_observer"
git clone --local --no-checkout . "%LAB%\control"
git -C "%LAB%\control" checkout --detach a149786
git clone --local --no-checkout . "%LAB%\candidate"
git -C "%LAB%\candidate" checkout --detach %STAGE1%
git -C "%LAB%\control" apply --check "%KIT%\observer.patch"
git -C "%LAB%\control" apply "%KIT%\observer.patch"
python "%LAB%\control\tools\build_windows.py" --output "%LAB%\build-control"
python "%LAB%\candidate\tools\build_windows.py" --output "%LAB%\build-candidate"
~~~

The patch adds a Win32 memory-mapped QPC recorder and instruments the original capture points in SV_FrameWithBudget, SV_FinishFrameSlice, SV_SpawnServer, Com_Frame and GLimp_EndFrame. The normal x86 build produces the observed WolfSP.exe. Use the same MSVC toolset and optimization options for both GAME DLLs. If using PGO, supply the same compatible database with --game-pgd to both builds. The measured pair uses the same observed EXE, CGAME and UI throughout. To use an OpenAL Soft DLL, pass --openal to the control build or keep the same x86 soft_oal.dll in build-control\bin for all runs.

~~~bat
set "ENGINE=%LAB%\build-control\bin"
set "A=%ENGINE%\qagamex86.dll"
set "B=%LAB%\build-candidate\bin\qagamex86.dll"
python "%KIT%\capture.py" --engine-bin "%ENGINE%" --game "%A%" --assets "%ASSETS%" --output "%LAB%\run-A"
python "%KIT%\capture.py" --engine-bin "%ENGINE%" --game "%B%" --assets "%ASSETS%" --output "%LAB%\run-B"
python "%KIT%\report.py" "%LAB%\run-A" > "%LAB%\A.json"
python "%KIT%\report.py" "%LAB%\run-B" > "%LAB%\B.json"
~~~

Repeat with B then A in two new output directories and record background CPU. Each invocation stages the selected binaries in an isolated directory, verifies both map script hashes inside pak4.pk3, records module hashes and passes the archived cvars from control.json. Start with a stock game directory that has no loose overriding scripts or mod PK3s. The tested settings include 640×480 windowed, a 60 FPS cap, the stack VM, frame and tick profiling, and g_debugMove 0. The sampler records the PID, command line, timestamps.bin, CPU counters and process memory at approximately 250 ms intervals. Close the game normally after the route. The raw trace starts with a 24-byte header and contains 20-byte event rows. Its 524,288-event capacity is checked by the reader. Use a short ANSI-representable output path for the archival recorder.

## Player input and measurement boundaries

Click through the Training diary. Listen to Foley, look at the ordered targets, move on foot through the barriers and wire, climb the ladder, collect both M1 carbines with Use (F), then complete the shooting, grenade and explosives lessons. Choose Next Level on the original victory screen. Wait for the first Foley briefing line in us_intro and its client response before quitting. Use the same route and camera choices across runs. Manual play uses the ordinary window, keyboard and mouse. An existing input driver may send those same actions to the game window. The profile binds F9 to execute course_action.cfg for drivers that issue normal input commands through the console. The archived automated driver used a private desktop, switched off mouse capture for keyboard-directed view control, and waited for actual game events. A fresh manual run varies with the player, the game and background load.

The start marker is the first completed active Training tick on or after the first line containing the literal 'z:        here.'. The two inclusive end markers are 'z:        got2carbine' (second M1) and 'ORIGINAL_VICTORY_SCREEN_REQUESTED'. Only whole five-tick stage windows inside each interval contribute. report.py checks the 50 ms logical tick spacing, both map starts, the scripted victory transition, the first briefing line and a subsequent client response. It matches the logical endpoints to completed QPC server entries and reports active server time, contiguous server entries, main-thread segments, render frame distribution, per-stage inclusive time, CPU and memory. Inspect route.json for the ordered archival route and the original client acknowledgement. For a dedicated visual pass, use the separate diagnostics described in the measurements document.

[Archived measurements and QPC event meanings](../../../docs/optimization/evidence/native-actor-runtime/stage-1/MEASUREMENTS.md) · [Stock route markers](../../../docs/optimization/evidence/native-actor-runtime/stage-1/route.json)

## Native AnimTree comparison

Apply the observer patch to each isolated checkout as described above. It covers both publication signatures. Use the same executable for both runs. Select the matching GAME module and supply `--native-anim 0` or `--native-anim 1` to `capture.py`. Use a new profile for each pass. The settings in the profile must match the launch receipt.

To check the sparse clocks on the input of a live step, run `python same_input.py --native <isolated-source-copy>` before building the diagnostic GAME. On a quiet run use `python same_input_report.py <console-log> --clock-only --archive <evidence.log.gz>`. This mode verifies every packet, resume and receipt before the second M1 pickup. Use the full course markers in a separate movement diagnostic for the per-actor ladder assertions. The diagnostic GAME must be excluded from frame-time comparisons.

## Server DObj comparison

For timing, use the production GAME and CGAME modules and pass `--native-anim 1 --native-dobj 1` to `capture.py`. Use the same CGAME and observer executable with the control GAME. In the separate pose check, copy the Stage 3 source tree, run `python dobj_group_shadow.py <isolated-source-copy>` and build GAME from that copy. The hook compares each requested world matrix and every available model-space quaternion and matrix with the dense result during the same call. The return value and caller-visible output come from the ordinary query. Run `python dobj_shadow_report.py <rtcwconsole.log> <output-directory>` to write a summary and a compressed request trace. [First TAG_EYE run and retail x86 oracle](../../../docs/optimization/evidence/native-actor-runtime/stage-3/paired/eye-first/README.md)

## Server DObj comparison

Use a common CGAME and observer executable for both runs. In the capture commands above add `--native-anim 1 --native-dobj 0` for the full-skeleton control and `--native-anim 1 --native-dobj 1` for requested server bones. Both settings take effect before the Training server initializes. Each run records the selected DObj setting in `profile-settings.json`. [Measured binaries and results](../../../docs/optimization/evidence/native-actor-runtime/stage-3/paired/README.md)

## Shared SP DObj measurement

Clone the Stage 4 revision into a separate source directory. From that directory run the commands below with the same x86 toolchain as the production build. The adapter preserves both new server ABI includes where they appear adjacent to the archived observer declarations. The original QPC event types, call sites and binary format are unchanged.

~~~bat
python tools/tests/actor_owner_observer/prepare_shared_observer.py . --check
python tools/tests/actor_owner_observer/prepare_shared_observer.py .
python tools/build_windows.py --output "%LAB%\observed-stage4"
set "ENGINE=%LAB%\observed-stage4\bin"
set "GAME=%LAB%\production-stage4\bin\qagamex86.dll"
set "KIT=%CD%\tools\tests\actor_owner_observer"
python "%KIT%\capture.py" --engine-bin "%ENGINE%" --game "%GAME%" --assets "%ASSETS%" --output "%LAB%\shared-off" --native-anim 1 --native-dobj 1 --shared-dobj 0 --shared-compare 0
python "%KIT%\capture.py" --engine-bin "%ENGINE%" --game "%GAME%" --assets "%ASSETS%" --output "%LAB%\shared-on" --native-anim 1 --native-dobj 1 --shared-dobj 1 --shared-compare 0
python "%KIT%\report.py" "%LAB%\shared-off"
python "%KIT%\report.py" "%LAB%\shared-on"
~~~

Use the same CGAME, GAME and UI from one production build for both runs. Copy its CGAME and UI into the separate observer bin if they have different hashes. The profile setting selects the path before Training starts and prints its value to the console. For both timing runs, complete the on-foot route through the original victory menu and wait for the connected client to answer the first Foley voice in us_intro. Use a third run with `--actor-events 2 --shared-dobj 1 --shared-compare 1` for visual evidence. Its per-map `[shared pose]` rows are cumulative. On the last level run `cg_sharedDObjReport` before quitting. Retain the closing pose and model rows of each map, including their reason and message number.
