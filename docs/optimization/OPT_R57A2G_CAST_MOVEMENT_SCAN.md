# OPT R57A2G — skip the empty Cast AI server movement scan

Base commit `c6eb69ad97df52a2a880d740276d7e7c75e6cb76`.

`AICast_StartServerFrame` separates the actor movement scan from the
server tick and runs it for legacy or mixed maps. An admitted native
campaign with zero scheduled and zero instantiated RTCW cast now skips
this client-slot scan. The guard runs after the player's legacy script
callback, so any cast scheduled or instantiated by that callback still
uses the existing movement path. Native GSC actors are separate entity
allocations and are processed on their own frame path.

The call still advances BotLib/AAS, ages the run clock in its existing
position, evaluates the player's legacy script status, updates the
distinct-tick tracker and emits the existing debug active count.
`AICast_ScriptRun` can clear an empty legacy event index. The old
initial frame delta clamp had no consumer in the movement loop, where
elapsed time is recomputed for each cast. Restart, pregame,
intermission and save/reload gates retain their call order.

## Verification

- Compiled baseline and candidate `ai_cast_think.c` on Linux x86-64
  with GCC, the GAME feature defines and 609A headers. The modified
  module also compiled with the GSC feature disabled.
- Compared 15 server-frame cases with production movement and dispatch
  logic and stubbed effects. Covered distinct, equal and backwards
  ticks, loading and cvar gates, inactive and active cast, and cast
  appearing during player script dispatch. The significant call traces
  and final state matched. With eight client slots, the empty native
  frame dropped from ten to two Cast state lookups. The ASan/UBSan
  run reproduced the candidate trace.
- Windows x86 gameplay and timings are unmeasured. The current Training
  profile predates this change.

## Next boundary

BotLib still starts AAS worlds and invalidates entity records even when
a map has no usable AAS. Check the unloaded-world path and the other
callers (`AICast_StartFrame` and `BotAIStartFrame`) before eliding
that work. Preserve clock and script housekeeping at the marked
server-frame point.
