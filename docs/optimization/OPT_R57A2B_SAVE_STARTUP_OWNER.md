# OPT R57A2B — save and player startup ownership

Base commit `18a60c7046d7b26de7a9698f41e40ec8b3e20d65`.

`G_InitGame` sets `saveGamePending` in the single-player initialization
path. `G_RunFrameSliceImpl` calls `G_CheckPendingSaveGame` in
`g_save.c` at the same point in the server tick, before cvar updates
and before GSC. The save module owns the flag, the pending save or
inventory transfer, and the rendering callback.

Keep the dependencies explicit for the next migration. Cast AI reports
whether its spawned count matches the scheduled count. It still
supplies the legacy player lookup, the three run statistics and the cast
script dispatch. The ordinary launch still loads persistent inventory,
clears the three statistics, sends `rockandroll` and sets the pause
before cast script dispatch. The save restore still clears the pending
flag before loading, schedules the rendering thinker, resumes fade and
sound, and dispatches scripts. The save function table retains both old
names, `AICast_CheckLoadGame` and `AICast_EnableRenderingThink`, as
aliases to the new implementations. Raw save layout and the persistent
transfer field list stay the same.

## Verification

- Compiled `ai_cast.c`, `g_save.c` and `g_main.c` on Linux x86-64
  with GCC 14.2, the corresponding GAME feature defines and the 609A
  header overlay applied to its build group. Combined the changed
  objects with a relocatable link and checked the cross-module symbols.
- Compared the original and moved startup functions with stubbed
  external calls in 120 cases. Covered six save modes, the reload
  flag, pending and completed startup, a mismatched cast count, missing
  player, absent client, connecting client and connected client.
  Both versions produced the same 594-line trace, including rendering
  callback, sound and fade order, and all final state. The new code
  reproduced the trace under ASan and UBSan.
- Windows x86, disk save loading and live Training performance require
  an engine run. This change establishes the ownership boundary with
  no measured timing result.

## Next boundary

Map the native player admission to its completed lifetime record before
replacing the cast readiness and name lookup for BSP59. Cover first
connect, fast restart and Training → us_intro. Account for
`g_save.c`'s use of the player cast slot during persistence and the
`g_playerStart` transition before changing the Cast AI allocation.
