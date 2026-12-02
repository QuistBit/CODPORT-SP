# OPT R57A2D — resolve the pregame player by completed ClientBegin

Base commit `3f5bce09f92dff6222379c27937f7a8ad0b7ee80`.

`G_Cod1CompletedLocalPlayer` is owned by the player lifetime code and
borrows slot zero only while its allocation and completed ClientBegin are
current. Both pending-save startup and `g_playerStart` use this query in
the admitted native campaign without RTCW cast characters. The query
validates the existing receipt in place. A disabled native campaign,
a fast restart, or a map with RTCW cast uses the legacy pregame lookup.
The cvar manager handles a raised edge using the bound `vmCvar_t`.
A zero edge no longer searches Cast AI for a player.

The handler retains the legacy sequence for a resolved player:
`playerstart` dispatch with the pending flag set, map autosave,
cast script dispatch, optional current autosave, render release and cvar
reset. The camera still suppresses the current autosave. Premature edges
with no completed player are consumed as before for unresolved requests.
The cvar check remains before GSC in the server tick.

## Verification

- GCC x86-64 compiled `g_main.c`, `g_save.c` and `g_client.c` with
  their GAME feature defines and header groups. A relocatable link
  resolved the new player query across modules.
- A fixture used the actual cvar handler, campaign admission and player
  lifetime implementation with mocked engine calls. Compared traces for
  Training, us_intro with an active camera, fast restart, mixed RTCW cast
  and a legacy BSP. The effects and their order matched the base. The
  native route skipped legacy player lookups, and an incomplete or
  recycled slot produced no release. The ASan/UBSan run passed.
- The reproduction covered call order, not the contents of a disk save
  or a live pregame menu. The latest Training profile predates this
  change. Windows x86 gameplay, loading and GAME timings are unmeasured.

## Next boundary

The pregame handler still dispatches Cast AI events. Inventory transfer
still accesses the player cast slot through the persistent save layer.
Trace the persisted fields and consolidate their ownership before
reducing the Cast AI allocation.
