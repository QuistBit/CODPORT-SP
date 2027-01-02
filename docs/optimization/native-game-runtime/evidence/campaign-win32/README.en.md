# Win32 campaign progress

[Русский](README.md) · [Map registry in Russian](../../CAMPAIGN_STATUS.md) · [Data for all 33 runs](routes.json)

**2 January 2027.** The game reached the next map after **21 of 26 playable missions** and **all six briefings**. Of the successful gameplay runs, 4 used no invulnerability and 17 used it to test the script under fire. Another 5 missions have partial coverage. Credits ran separately.

These are individual runs across several development builds. Each test started on the named map. A continuous run from Training to the finale on a single build remains unverified.

## Unfinished missions

| Mission | Last confirmed checkpoint |
| --- | --- |
| Dawnville | The church defense and mortar crews are complete. Objective 7 closed and objective 8 opened at 673,050 ms. Boarding the car and reaching CarRide remain unverified. Run `m852d` cleared the earlier cover failure. At 479,200 ms during objective 6 the combat route for actor 649 stopped. |
| Stalingrad | Objective 1 completed. The second marker advanced inland. At 222,900 ms a soldier yielding to another actor could not start a scripted cover action. |
| Pavlov | Objectives 1–7 completed. The player destroyed tanks with both anti-tank rifles. After the four-minute defense, objective 9 opened at 1,047,000 ms. Allied tanks could not find a target despite a live enemy tank. A follow-up run is testing the lookup fix. |
| Tank Drive Country | The player passed two enemy groups and entered the next fight. The player tank was destroyed at 273,250 ms. The town transition remains unverified. |
| Berlin | All four charges were planted. Objective 1 completed and objective 2 opened at 144,500 ms. With the radius write fixed, the script reached pose selection at 170,050 ms. The isStanceAllowed query stopped the run. |

## Observed transitions

A gameplay run counts after the victory screen, a map change and the start of the destination GSC. Briefings require the map change and script start. Every listed run also recorded frames on the new map, reached the test finish marker and exited with code 0. None recorded a player death.

The frame count is the number of frames observed on the next map. Times are game-clock milliseconds. The run ID links each row to the launch data.

| # | From → to | Invulnerability | GSC start, ms | Frames | Run |
| ---: | --- | --- | ---: | ---: | --- |
| 1 | Training → us_intro | No | 259500 | 164 | `m431` |
| 2 | us_intro → Pathfinder | — | 118250 | 160 | `m150` |
| 3 | Pathfinder → Burnville | No | 325200 | 153 | `m205` |
| 4 | Burnville → Dawnville | Yes | 291750 | 153 | `m305` |
| 6 | CarRide → Brecourt | No | 424000 | 160 | `m247` |
| 7 | Brecourt → Chateau | Yes | 634400 | 162 | `m402` |
| 8 | us_mid → Chateau | — | 66750 | 162 | `m150` |
| 9 | Chateau → POW Camp | Yes | 463050 | 159 | `m553` |
| 10 | POW Camp → uk_6ab | Yes | 364800 | 164 | `m380` |
| 11 | uk_6ab → Pegasus Night | — | 107350 | 163 | `m156` |
| 12 | Pegasus Night → Pegasus Day | Yes | 458150 | 162 | `m467` |
| 13 | Pegasus Day → uk_sas | Yes | 783750 | 129 | `m814` |
| 14 | uk_sas → Dam | — | 106450 | 161 | `m150` |
| 15 | Dam → Truckride | Yes | 453900 | 159 | `m520` |
| 16 | Truckride → Airfield | Yes | 235800 | 161 | `m643` |
| 17 | Airfield → Ship | Yes | 213700 | 161 | `m563` |
| 18 | Ship → ru_stalingrad | Yes | 409500 | 163 | `m605` |
| 19 | ru_stalingrad → Stalingrad | — | 62950 | 158 | `m150` |
| 21 | Red Square → Trainstation | Yes | 334300 | 160 | `m804` |
| 22 | Trainstation → Sewer | Yes | 138500 | 156 | `m539` |
| 23 | Sewer → Pavlov | Yes | 161300 | 158 | `m552` |
| 25 | Factory → Railyard | Yes | 176750 | 161 | `m822a` |
| 26 | Railyard → Tank Drive Country | Yes | 149250 | 150 | `m825r` |
| 28 | Tank Drive Town → allied_start | No | 192050 | 163 | `m825k` |
| 29 | allied_start → Hurtgen | — | 81150 | 163 | `m150` |
| 30 | Hurtgen → Rocket | Yes | 235650 | 162 | `m738` |
| 31 | Rocket → Berlin | Yes | 325900 | 160 | `m731` |

The observed **Brecourt → Chateau** route skipped the briefing. **us_mid → Chateau** started independently. The Brecourt → us_mid transition remains unverified.

## Test conditions and limitations

- The development runs used `spdevmap` and `g_skill 1`. The harness supplied player input and the continue click. The installed game supplied the mission scripts.
- The runs used `r_skipBackEnd 1` and some disabled sound. Graphics, audio, performance and release builds require separate checks.
- **Mid-mission saves remain incomplete.** The log reports rejected saves because GSC VM/Session state is missing. Tank Drive Town logged four such refusals. Resume restores mission entry during regular campaign play. Test launches with `spdevmap` leave those saves unchanged.
- **Tank Drive Town.** The player finished without invulnerability. Tank health fell from 7,500 to 3,500. Of the 13 Pz IV tanks destroyed, the player landed 12 final hits and an ally landed one.
- **Credits.** Launched separately. The script started at 650 ms with 621 recorded frames through 31,700 ms. Entry from Berlin and the normal exit remain unverified.

## Separate rifle checks

Pathfinder ran on [2615a20d](https://github.com/QuistBit/CODPORT-SP/commit/2615a20d063e8696295fa54eb67fcb33011cda85) with software OpenGL rendering. The `m855r` run used regular `spmap` and OpenAL and recorded 13 shots, a reload and 13 surface impacts. In `m855a`, `spdevmap` recorded two aimed shots at 16,100 and 16,650 ms. Both processes exited with code 0. The UI module automated the menu. The EXE, both gameplay DLLs and OpenAL matched the archive hashes. Coverage excludes other graphics drivers and shots hitting enemies.

## Reading the data

[routes.json](routes.json) records the SHA-256 hashes of the four runtime modules and log, launch settings, GSC timestamps, map transitions, deaths, save refusals and frame counts. The `objectives_done` entries are logged events. The same objective can occur repeatedly and some older builds logged only a subset. The counts above use map transitions.

The report excludes game data, local paths and test binaries.
