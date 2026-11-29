# OPT R57B5 — split the connected player's first GSC start

Base commit `70a0d83e4d695e5a3ae242ce36e35f281d5b7d01`.

At game time 750 ms in the baseline Training run, `OPT_FRAME`
reported a 21,993.8941 ms GAME tick and 21,993.5846 ms in its
GSC scope. That frame contained actor startup and original script
entry. The existing runtime frame lanes measure later advances.
The earlier 24,141 ms server initialization stage is separate.

The existing `com_cod1LoadProfile` switch now reports two scopes.

| Scope | Timing boundaries |
| --- | --- |
| `gsc_client_start` | Scene setup and localized startup admission, prepared item work, synchronous Session start, and finalization |
| `gsc_actor_start` | Entity hooks, placed aitype and original INIT calls, the optional post-cohort phase, and actor finalization |

For connected startup, `gsc_actor_start` is inside
`gsc_client_start/session_start`. Compare the child and parent
without adding them. The remaining time in `session_start` can
include VM admission, the original map root and its synchronous
callbacks. It is not an exclusive map script timer. Compare
the complete tick using `OPT_FRAME` and the separate cold phases
using `game_init` and `game_map_spawn`.

The connected outer scope reports on successful startup. The
actor scope records a `refused` tail if it reaches cleanup on
failure. Failed attempts still follow their original refusal
paths. The disabled observer uses no timestamps. The new
measurements add no clock calls to steady-state ticks.

## Verification

- Compared the production startup call chain in 64 scripted
  scenarios, with profiling enabled and disabled. Callback order,
  short circuiting, registration and result matched. The enabled
  test recorded the expected individual synthetic phase durations.
  ASan and UBSan reproduced the same trace.
- The GAME load profile fixture passed, including nested records,
  timer wraparound and disabled profiling. Baseline and candidate
  `g_spawn.c` compiled with the GAME flags and 713A headers using
  a scratch adaptation of existing MSVC-only assembly.
- GCC gave identical errors in the full GSC host at the base and
  candidate. The production build needs MSVC x86. No game timing
  or improvement was measured here.

## Next boundary

On a cold Training run, compare the placed actor, post-cohort and
Session start scopes together with the full first GSC tick. Choose
which startup path to optimize from those measurements. Keep later
GAME ticks and the seven-actor ladder segment in the separate
steady-state comparison.
