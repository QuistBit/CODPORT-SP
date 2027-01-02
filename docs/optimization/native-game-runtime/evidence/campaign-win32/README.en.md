# Win32 campaign progress

[Русский](README.md) · [Map registry in Russian](../../CAMPAIGN_STATUS.md) · [Data for all 33 runs](routes.json)

**2 January 2027.** The game reached the next map after **23 of 26 playable missions** and **all six briefings**. Of the successful gameplay runs, 5 used no invulnerability and 18 used it to test the script under fire. Another 3 missions have partial coverage. Credits ran separately.

These are individual runs across several development builds. Each test started on the named map. A continuous run from Training to the finale on a single build remains unverified.

## Unfinished missions

| Mission | Last confirmed checkpoint |
| --- | --- |
| Dawnville | The church defense and mortar crews are complete. Objective 7 closed and objective 8 opened at 673,050 ms. Boarding the car and reaching CarRide remain unverified. Run `m866d` passed the previous failure involving actor 649. At 536,650 ms during objective 7, actor 650 stopped while moving past a squad member. |
| Stalingrad | Objective 1 completed. The second marker advanced inland. Actors 1503 and 1270 started their cover routines. At 223,200 ms the engine refused a scripted action while actor 1587 was yielding. |
| Berlin | The player planted four charges. Objectives 1, 3 and 2 completed, the last on the roof at 377,100 ms. The final film started at 399,250 ms. Credits did not load. The game reported a lost map change at 519,550 ms. |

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
| 24 | Pavlov → Factory | Yes | 1960600 | 159 | `m8591` |
| 25 | Factory → Railyard | Yes | 176750 | 161 | `m822a` |
| 26 | Railyard → Tank Drive Country | Yes | 149250 | 150 | `m825r` |
| 27 | Tank Drive Country → Tank Drive Town | No | 325650 | 153 | `m870c` |
| 28 | Tank Drive Town → allied_start | No | 192050 | 163 | `m825k` |
| 29 | allied_start → Hurtgen | — | 81150 | 163 | `m150` |
| 30 | Hurtgen → Rocket | Yes | 235650 | 162 | `m738` |
| 31 | Rocket → Berlin | Yes | 325900 | 160 | `m731` |

The observed **Brecourt → Chateau** route skipped the briefing. **us_mid → Chateau** started independently. The Brecourt → us_mid transition remains unverified.

## Test conditions and limitations

- The development runs used `spdevmap` and `g_skill 1`. The harness supplied player input and the continue click. The installed game supplied the mission scripts.
- The runs used `r_skipBackEnd 1` and some disabled sound. Graphics, audio, performance and release builds require separate checks.
- **Mid-mission saves remain incomplete.** The log reports rejected saves because GSC VM/Session state is missing. Tank Drive Town logged four such refusals. Resume restores mission entry during regular campaign play. Test launches with `spdevmap` leave those saves unchanged.
- **Pavlov.** All ten objectives completed, including the four-minute defense, clearing the area and rallying the squad. Factory started after the victory screen.
- **Tank Drive Country.** The tank reached the exit with 3,500 of 7,500 health. The objective completed at 321,850 ms and Tank Drive Town loaded. Invulnerability was disabled.
- **Tank Drive Town.** The player finished without invulnerability. Tank health fell from 7,500 to 3,500. Of the 13 Pz IV tanks destroyed, the player landed 12 final hits and an ally landed one.
- **Credits.** A standalone run requested Training at 344,500 ms. The game remained paused after the victory click. Automatic entry from Berlin and exit from the credits remain unverified.

## Separate rifle checks

Pathfinder ran on [2615a20d](https://github.com/QuistBit/CODPORT-SP/commit/2615a20d063e8696295fa54eb67fcb33011cda85) with software OpenGL rendering. The `m855r` run used regular `spmap` and OpenAL and recorded 13 shots, a reload and 13 surface impacts. In `m855a`, `spdevmap` recorded two aimed shots at 16,100 and 16,650 ms. Both processes exited with code 0. The UI module automated the menu. The EXE, both gameplay DLLs and OpenAL matched the archive hashes. Coverage excludes other graphics drivers and shots hitting enemies.

## Reading the data

[routes.json](routes.json) records the SHA-256 hashes of the four runtime modules and log, launch settings, GSC timestamps, map transitions, deaths, save refusals and frame counts. The `objectives_done` entries are logged events. The same objective can occur repeatedly and some older builds logged only a subset. The counts above use map transitions.

The report excludes game data, local paths and test binaries.
