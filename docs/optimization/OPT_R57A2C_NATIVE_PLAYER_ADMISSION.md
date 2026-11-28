# OPT R57A2C — native player admission at SP startup

Base commit `f2ca0247d2dbebc115dd495d7f0b93c00c6d1045`.

For the admitted native campaign and a fresh game with no scheduled or
active RTCW cast, the startup check reads the slot-zero allocation and
its completed `ClientBegin` receipt. The current map epoch, allocation
generation, client identity and spawn count are checked by the existing
entity and player lifetime owners. This avoids the Cast AI player-name
lookup and wait for the legacy spawn count in that campaign path.

Raw save loading and maps with any RTCW cast retain the legacy readiness
conditions. The existing campaign profile admits Training and us_intro
on full map loads. Fast `map_restart` uses legacy admission because
`C1CP47_OwnerArm` refuses a native profile for that path. The frame
position of the check, inventory transfer, counters, fade, server
commands and cast script dispatch retain their previous order.

## Verification

- Compiled the save, cast and player modules under Linux x86-64 GCC with
  the GAME defines and 609A header overlay. The GSC host preprocessed
  successfully. Its full compile requires MSVC-style x86 inline assembly
  already present in the base revision.
- Exercised the production receipt implementation and new selector with
  modeled connection and entity allocation. Cases covered first connect,
  spawn before and after completion, normal activity, slot replacement,
  disconnect, epoch change Training → us_intro, fast restart, raw save,
  mixed cast and maps outside the admitted profile. The fixture passed
  under ASan and UBSan.
- The feature-disabled build produced the same pending-save trace as the
  base in 120 scenarios. Existing R47D/R47E/R47I campaign tests passed
  15,726 cases in total.
- Windows gameplay and runtime performance were outside the local stand.
  The newest available Training profile predates this change.

## Next boundary

Trace the native `g_playerStart` path and detach it from Cast AI name
resolution while preserving pregame release and RTCW autosaves. The
persistent transfer and raw save paths still reference the player cast
slot. Remove those dependencies in a separate step before reducing the
legacy allocation.
