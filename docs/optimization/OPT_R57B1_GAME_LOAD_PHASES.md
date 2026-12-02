# OPT R57B1 — split the GAME_INIT load profile

Base commit `2e13a7900a63e1d6acdad5c0d5a6d3dbc5768907`.

The available Training profile records 24,562 ms in `server_spawn`
and 24,141 ms in its `world_setup_game_init` stage. Collision load
took 188 ms. The later first GAME tick took about 21,994 ms, nearly all
in GSC. The load stage and the later startup tick have different owners.

The existing `com_cod1LoadProfile` switch now also reports these
completed scopes from GAME.

| Scope | Timing boundaries |
| --- | --- |
| `game_init` | GAME setup, map entities, shared entities and media, bot setup and map load, map readiness, and the GSC host handoff after spawning |
| `game_map_spawn` | Campaign profile and format probe, script resource routing and spawn owner setup, actor prepass, early GSC preparation, BSP entity creation, placed resources including the replay finish check, and spawn finalization |

`game_map_spawn` is inside `game_init/map_entities`. The full
`game_init` scope is inside `server_spawn/world_setup_game_init`
on a fresh load. Compare each scope internally and avoid adding
child scopes to their parents. Keep `OPT_FRAME` for the later GSC
startup tick and established play. The observer reports at the end
of each completed scope. Its disabled path takes no timestamps and
writes no records.

## Verification

- Compiled `g_main.c` with GCC using the configured GAME feature
  defines and `g_spawn.c` with the 713A header overlay. The latter
  required a scratch GCC syntax adaptation for existing MSVC-only
  assembly in vehicle headers. The baseline and candidate built
  with the same adaptation.
- The engine profile fixture and the GAME adapter fixture covered
  disabled profiling, exact nested output, wraparound, capacity, and
  reset. The GAME fixture also passed ASan and UBSan.
- Removed the diagnostic additions in a comparison and recovered
  both original source files byte for byte. The launch, spawn and
  GSC call order is preserved.
- Windows x86 and Training gameplay are unverified. There are no
  new timings or measured reductions in this revision.

## Next boundary

Use `game_init` and `game_map_spawn` to locate the dominant cold
load phase. Attribute the later first GSC tick inside the connected
player startup and script entry path, separately from normal actor
ticks. Full saves still read and write `cast_state_t`, and their
load path resets AAS blocking data. Cast AI removal across this
boundary requires save and reload compatibility evidence.
