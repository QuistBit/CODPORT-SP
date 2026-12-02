# OPT R57A2 — load the shared AAS BSP data once

Base: R57A1, `f9bd20e18ed0e6bfd0cb4a91ef34d400d880b10c`.

The Training baseline attempted to open `maps/training_b0.aas` and
`maps/training_b1.aas`, and both files were absent. Before each attempt,
`AAS_LoadFiles` called `AAS_LoadBSPFile`, which copied and parsed the same
server BSP entity string into the shared `bspworld`. BotLib can clear
references to those Hunk allocations, but the Hunk retains the allocated
space until it is reset.

`AAS_LoadMap` now builds this shared table once per map load. Both AAS
worlds retain their own file attempt, error result, routing cache and
world initialization. Either world can load by itself. The shared table
is rebuilt for the next map even if both AAS files are missing.
`BotSetupDeathmatchAI` still consumes the table through the existing
BSP entity queries. The null-map guard now runs before the map name is
read. This is the load-side cleanup in R57A2.

## Verification

- Compiled and archived all 29 BotLib translation units with GCC 14.2
  on Linux x86-64 using the Windows BotLib target's 118C header overlay
  and feature defines.
- Ran the actual BSP parser and map loader against test doubles for AAS
  files and world initialization. Exercised both files missing or
  rejected, only world 0 present, only world 1 present, and both
  present. Alternated two BSP entity strings and checked the entity
  values, ordering, per-world errors, resets and initialization.
- The same fixture recorded two parses and six BSP Hunk allocations per
  load on R57A1, and one parse and three allocations with R57A2.
  ASan and UBSan also passed with aligned Linux allocator callbacks.
  The unadapted x86-64 fixture exposed the same pre-existing allocator
  alignment issue in both revisions. LeakSanitizer was unavailable in
  this environment.
- Windows x86 build, Training gameplay and wall-clock savings remain
  unmeasured.

## Next boundary

Keep the BSP59 GSC actor lifecycle separate from RTCW bot clients.
`g_cod1_actor_registry.inc` owns the native actors and rejects
`SVF_CASTAI`/`SVF_BOT` in their lifecycle. RTCW's `AICast_CheckLoadGame`
still drives player startup, fade and persistent inventory.
`g_save.c` still uses `caststates` directly for old saves and map
transfers. Establish a separate owner for those responsibilities
before removing the Cast AI allocation or skipping BotLib for a
native session. Account for legacy `ai_*` BSP constructors, movers'
AAS blocking calls, and BotLib frame and shutdown entry points.

The available baseline recorded 24,562 ms in `server_spawn`, of which
24,141 ms was `world_setup_game_init`. The later first GSC tick took
21,994 ms, almost entirely in GSC. The latter is a separate startup
cost. At game time 19,300–19,500 ms the GAME window peaked at 26.570 ms,
GSC at 26.504 ms, and RTCW AI at 0.019 ms. These are maxima within a
window and the stages can overlap. Profile the native actor/course
work inside GSC for the 2 ms GAME budget and split the load timing
before attributing a wall-clock win to this change.
