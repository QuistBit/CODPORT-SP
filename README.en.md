<p align="center">
  <img src="docs/images/logo.png" width="100%" alt="CODPORT-SP">
</p>
# CODPORT-SP — Call of Duty (2003) Single-Player Port

[Русский](README.md) · [Campaign progress](docs/optimization/native-game-runtime/evidence/campaign-win32/README.en.md) · [Releases](https://github.com/QuistBit/CODPORT-SP/releases) · [Development journal](docs/devlog/training.en.md) · [Active development](https://github.com/QuistBit/CODPORT-SP/tree/optimization/native-game-runtime)

> An independent, work-in-progress engine restoration project. Not a complete campaign release.

## About the project

CODPORT-SP is an effort to bring the single-player campaign of **Call of Duty (2003)** to a reconstructed engine, using the open-source **Return to Castle Wolfenstein: Single Player (RTCW-SP)** codebase as its starting point.

The goal is not simply to make the original maps run. We aim to reconstruct the original game's engine architecture and behavior as closely as possible, progressively replacing incompatible RTCW systems rather than relying on permanent compatibility workarounds.

The port reads maps, original GSC mission scripts, models, animations and audio from a legitimate installation of Call of Duty. The original game is required.

![Training obstacle course in CODPORT-SP](docs/images/training-wire-ladder.jpg)

## Project goals

- Restore the complete original single-player campaign without rewriting its mission scripts.
- Reconstruct native scripting, actor behavior, animation, entity state transfer, audio and client/server systems.
- Approach the original game's loading times, responsiveness and frame pacing without simplifying gameplay.
- Support modern displays, including ultrawide aspect ratios.
- Establish a portable engine foundation, with a native Android port as a core long-term goal.

## Current development status

**2 January 2027.** The game reached the next map after **24 of 26 playable missions** and **6 of 6 briefings**. Of the successful gameplay routes, 5 ran without invulnerability and 19 used it to test the script under fire. [Full map report](docs/optimization/native-game-runtime/evidence/campaign-win32/README.en.md) · [Technical registry in Russian](docs/optimization/native-game-runtime/CAMPAIGN_STATUS.md).

| Area | Status |
| --- | --- |
| Training (Camp Toccoa) | In an automated run from spawn, the player picked up the grenades and hit three distinct targets in three throws. The game completed objectives 9, 10 and 11. The run used no invulnerability, teleportation or weapon grants |
| Training → us_intro | The victory screen led to the US briefing and its script started. A repeat with the game and client game DLLs from `a7ef6554` confirmed all three hits and the transition |
| Player grenades | A test on `a7ef6554` automatically clicked Start and used a console grant to throw one grenade on each of 21 on-foot combat maps. All 21 recorded the explosion and continued running. In a separate Training run, an early blast near the instructor was followed by three target hits and the briefing |
| Briefings | All six transitions into playable missions verified with both full and skipped briefings |
| Pathfinder → Burnville | All five objectives completed in a Windows test build. Inventory and health carried into Burnville and survived a mission restart |
| Burnville → Dawnville | With invulnerability enabled, the player destroyed all three flak guns, completed both objectives and entered Dawnville with player and script state carried over |
| Dawnville | Invulnerability enabled. Objective 7 closed after the church defense and the mortar crews. Objective 8 opened at 673,050 ms. Boarding the car and reaching CarRide remain unverified. |
| CarRide → Brecourt | A separate run without invulnerability completed all four objectives. Brecourt started after the victory screen |
| Brecourt → Chateau | With invulnerability enabled, the player completed all five objectives, including covering the evacuation, destroying three flak guns and recovering the documents. Chateau started after the victory screen |
| Chateau → POW Camp | With invulnerability enabled, the player opened the secret passage, destroyed the radios and completed all seven objectives. POW Camp loaded |
| POW Camp → uk_6ab | With invulnerability enabled, the player completed all three objectives and entered the British campaign briefing |
| Pegasus Night → Pegasus Day | Invulnerability enabled. The squad took the bridge, repaired the gun and destroyed the tank. The night defense ended. |
| Pegasus Day → uk_sas | Invulnerability enabled. The player defended the west bank and fell back to the bridge. The SAS briefing started after the victory screen. |
| Dam → Truckride | With invulnerability enabled, the player planted 13 charges and completed all four objectives |
| Truckride → Airfield | With invulnerability enabled, the truck reached the end of the route and Airfield loaded |
| Airfield → Ship | With invulnerability enabled, the player destroyed the dive bombers. Price boarded the plane, and the game recorded both objectives as complete |
| Ship → ru_stalingrad | With invulnerability enabled, the player completed all seven objectives and reached the Soviet campaign briefing |
| Stalingrad | Invulnerability enabled. Objective 1 completed. The second marker led inland to the sniper. Actors 1587, 1266 and 1270 changed their cover actions. At 231,550 ms the game stopped while actor 1591 resumed his route. |
| Red Square → Trainstation | Invulnerability enabled. Objectives 2, 3 and 1 completed. The station loaded. |
| Trainstation → Sewer | With invulnerability enabled, the player cleared the station and reached the first autosave in Sewer |
| Sewer → Pavlov | With invulnerability enabled, the player completed objective 1 and reached the next mission |
| Pavlov → Factory | Invulnerability enabled. All ten objectives completed, including the four-minute defense, clearing the area and rallying the squad. Factory started after the victory screen. |
| Factory → Railyard | Invulnerability enabled. Objective 1 completed at 173,950 ms. The next script continued after enemy contact. |
| Railyard → Tank Drive Country | With invulnerability enabled, the squad killed all six required enemies. The captain reached the meeting point and the tank mission began after the dialogue |
| Tank Drive Country → Tank Drive Town | No invulnerability. The tank reached the exit with 3,500 of 7,500 health. The objective completed at 321,850 ms and Tank Drive Town loaded. |
| Tank Drive Town → allied_start | No invulnerability. Thirteen Pz IV tanks were destroyed. The player landed 12 final hits and an ally landed one. Tank health fell from 7,500 to 3,500. The Allied briefing started. |
| Hurtgen → Rocket | Invulnerability enabled. Objectives 1 and 2 completed. Rocket loaded. |
| Rocket → Berlin | Invulnerability enabled. Six objectives completed. The Berlin assault started. |
| Berlin → Credits | Invulnerability enabled. After the charges and the climb to the roof, objectives 1, 3 and 2 were complete. The final film began at 399,250 ms. Game time stayed there for 5,209 frames. At the end of the film the engine queued `spmap credits` exactly once and the credits started automatically. |
| Credits | In the standalone run the script requested Training at 344,500 ms. The exit button executed `disconnect`. The local server stopped and the main menu received focus. The normal `ERROR: Disconnected from server` message tripped the generic error check. The log then reached `CHECK_DONE` and the process exited with code 0. |
| Resume Game | Builds made with `--campaign` restore the last mission from its start at the selected difficulty |
| Pathfinder and Railyard rifle fire | On `3e210494` the player fired 13 shots and reloaded in Pathfinder. On `8e9ded7d` [all 16 Railyard runs](docs/optimization/native-game-runtime/evidence/campaign-win32/railyard-win32.json) completed three shots without errors. Invulnerability was off |
| GSC runtime, actors, AnimTree and DObj | Working foundations; architectural reconstruction and validation ongoing |
| Rifle butt | A head strike in Burnville killed an enemy. A subsequent miss dealt no damage |
| Audio | Gameplay audio waits for the click on the loading screen. Pausing freezes playback and resuming continues from the same position |
| Performance and client timing | Optimization ongoing; parity with the original not achieved |
| Android | Early gameplay tested on REDMAGIC 11 Pro via DroidDeck; native Android build remains a goal |

These were individual runs with automated input across several Windows x86 development builds. Arrows mark observed map changes with the destination script running. A continuous campaign run on one build and equivalent Android checks remain unverified.

The published 724A release is an older Training preview. Its verified route ends at the firing range after picking up both carbines.

### Resuming a campaign

After restarting the game, choose **Resume Game** in the main menu and confirm. The console command `spresume` also works from the main menu. The mission starts over with any inventory and script data carried over from the previous mission. Progress within the level is not saved yet.

The engine alternates between `save/mission_a.c1m` and `save/mission_b.c1m` in the game profile. If a write is interrupted, the previous intact copy is used. Briefings, credits and launches through `spdevmap` leave these files alone.

## Why engine reconstruction matters

A recent early-port Training recording measured approximately **38 seconds** to load the level, compared with **3.3 seconds** in the original game. This illustrates why compatibility alone is insufficient. These are observed timings, not a standardized cross-platform benchmark.

The current focus is replacing architectural mismatches, redundant processing and legacy paths with behavior supported by research into the original executable. Component tests and compilation are followed by integration and gameplay validation; passing isolated tests does not establish campaign readiness.

## Roadmap

- [x] Establish the RTCW-based port and load original game assets.
- [x] Reach a complete Training playthrough and transition into us_intro in development builds.
- [ ] Reconstruct and integrate original engine subsystems.
- [ ] Resolve campaign blockers and validate missions sequentially, including Pathfinder.
- [ ] Improve loading, actor processing, client timing, rendering and stability.
- [ ] Complete campaign regression testing, save/load support and platform compatibility.
- [ ] Develop and validate native Android support; prepare release documentation.

These milestones overlap; no release date or overall completion percentage is claimed.

## Downloads and gameplay

- [All releases](https://github.com/QuistBit/CODPORT-SP/releases)
- [724A Windows x86 preview](https://github.com/QuistBit/CODPORT-SP/releases/tag/724A)
- [Training development update and screenshots](docs/devlog/training.en.md)
- [Current architecture work and evidence](https://github.com/QuistBit/CODPORT-SP/blob/optimization/native-game-runtime/docs/optimization/native-game-runtime/STATE.md)

## Play the 724A Training preview

1. Install the original Call of Duty (2003) on Windows. Its installation folder must contain `CoDSP.exe` and `main\pak0.pk3`.
2. Download **CODPORT-SP-724A-Windows-x86.zip** from the release page. Extract the complete archive into a separate writable folder.
3. Open **Play-Training.cmd** and select the original game's **CoDSP.exe**. Start a new game from the main menu, select a difficulty and click the diary page to enter the mission. The 32-bit port runs in a window and stores its settings and log in `profile\main`.

## Historical 724A development notes

The recruits vault the fence, crawl under the wire, get back on their feet and run to the ladder. Each recruit starts climbing at its base. Captain Foley walks beside the wire as he watches them. The diary opens in silence. Once you enter Camp Toccoa, you can hear the camp behind Foley's voice and after the intro music ends.

The Training map also loads faster. Two normal runs to the first M1 at 1280 × 800 averaged 55.5 and 56.7 FPS. The wire section averaged 52–55 FPS. The [development update](docs/devlog/training.en.md) includes the loading figures and a screenshot from the obstacle course.

Testing for 724A covered a new game through picking up both carbines at the range. Restoring the running mission script from a checkpoint and supporting the rest of the campaign, including Pathfinder, are still in development.

## Build from source

Install Visual Studio or Build Tools with **Desktop development with C++**, the x86/x64 MSVC tools and a Windows SDK. The build uses **Windows PowerShell 5.1**; Python is not required.

When updating the campaign, use `WolfSP.exe`, `qagamex86.dll`, `cgamex86.dll` and `uix86.dll` from the same build. Contact checks against tilted objects require GAME ABI 89. The expanded actor model table requires CGAME ABI 69.

Double-click **Build-Windows.cmd**, or run it from the repository root in an ordinary Windows Command Prompt:

```bat
Build-Windows.cmd
```

The script finds Visual Studio and initializes its x86 environment. The command window waits for a key after completion or an error so the message remains visible. A successful build produces `WolfSP.exe`, `qagamex86.dll`, `cgamex86.dll` and `uix86.dll` in `build\bin`, with Training launchers in `build`. Choose a new or empty directory with `-Output` for another build.

Put the **32-bit** `soft_oal.dll` in the output `bin` directory, or provide it when building:

```bat
Build-Windows.cmd -Output build_opt_r30 -OpenAL "C:\path\soft_oal.dll"
```

The prebuilt 724A Windows release includes [OpenAL Soft 1.25.2](https://github.com/kcat/openal-soft/releases/tag/1.25.2).

The published `qagamex86.dll` uses profile-guided optimization (PGO) from a Training playthrough. The default source build uses link-time code generation (LTCG). A local build can therefore differ in DLL size and frame rate.

```bat
build\Play-Training.cmd "C:\Games\Call of Duty"
```

Without a game path, the launcher opens a `CoDSP.exe` picker.

To select a Visual Studio installation explicitly, pass its root directory. An existing compatible PGO database can be supplied with `-GamePgd`:

```bat
Build-Windows.cmd -Output build_opt_r30 -VisualStudio "C:\Program Files\Microsoft Visual Studio\18\Community"
Build-Windows.cmd -Output build_opt_r30_pgo -GamePgd "C:\path\training.pgd"
```

To run without the final keypress, invoke the PowerShell script directly:

```bat
powershell.exe -NoProfile -ExecutionPolicy Bypass -File tools\build_windows.ps1 -Output build_opt_r30
```

The existing Python builder remains an optional alternative: `python tools\build_windows.py --output build_opt_r30` from an **x86 Native Tools Command Prompt for Visual Studio**. Python is needed only for that alternative or the Python development tools.

### Comparing execution modes — R30

The R30 source adds `single` and `multi` execution modes (multi is the default). The build script copies **Play-Training-Single.cmd** and **Play-Training-Multi.cmd** into the build directory for double-click launching. Choose the mode before starting the game.

```bat
Build-Windows.cmd -Output build_opt_r30
build_opt_r30\Play-Training-Single.cmd "C:\Games\Call of Duty"
build_opt_r30\Play-Training-Multi.cmd "C:\Games\Call of Duty"
```

`single` executes game/render computation on the main thread; `multi` enables the renderer thread and one shared pool for independent model, lighting and collision-loading work. Logging policy is identical; audio and log service threads can still exist in `single`. R30 still needs a native MSVC build and gameplay validation; the published 724A archive does not contain these changes. See [OPT R30](docs/optimization/OPT_R30_MULTITHREADING.md) for scope, checks and the comparison procedure.

The [game module](src/game) contains actor movement, weapon handling and the [GSC runtime](src/game/cod1_gsc). The [client game module](src/cgame) handles poses, mission audio, the HUD and the compass. The port uses the original game's `maps/training.gsc` mission script and the [Training configuration](main/training_player.cfg).

Based on [id Software's RTCW-SP source release](https://github.com/id-Software/RTCW-SP). The engine license and third-party notices are in [COPYING.txt](COPYING.txt) and [README.txt](README.txt).
