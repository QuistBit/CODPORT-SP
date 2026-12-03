# E0038: actual Burnville boundary after module identity repair

The fresh dedicated ENGINE probe is **ADVANCED_PAST_ACTOR_DECLARATION_PREPASS**, qualified by actual source control flow and a positive later diagnostic. It does not complete map startup. [Machine-readable proof](engine-boundary.json) binds four actual source files/ten bodies, the executed probe, and the reviewed console. Candidate src-tree: `5bb7b8dfe6028421ce9cb716b87eb7c968baf131`.

The owned child PID13980, creation FILETIME134408069526778772, exited0 and was reaped. The private runtime loaded the fresh plain GAME module, SHA256 `ed4d4d91d059b3aed84b631dec6a3e1902d877769e898e0ec91dc8f9d0e10b66`; source, runtime, general-profile and16 original PK3 identities passed the launcher’s before/after checks. The report records11.140625s whole-child CPU and11.7367895s wall time, including startup, refusal and shutdown. These are execution accounting, without a performance comparison.

The119-line console, SHA256 `4093a9827423d4fe97cce6cbbc7ef5003a76e63cc43ebf3923a5fd445625e7f9`, contains this ordered sequence:

1. `[GSC R203] original actor constructor prefix selected; full AI controller remains unavailable`
2. `[GSC R77] load/preflight failed: line 563: unresolved/unsupported call magicbullet`
3. `ERROR: CoD1 early program preparation refused`

The empty stdout/stderr and the entire console were reviewed by root before approval for lossless retention. The approval receipt binds all three exact log hashes and states that they contain port diagnostics/resource metadata, with no original script or asset payload. Completion command markers describe the console command batch; they do not prove a running map.

## Why this proves a later boundary

[G_SpawnEntitiesFromString](../../../../../src/game/g_spawn.c#L1208) invokes `Cod1ActorPrefixPrepass` before `G_Cod1GscTestPrepareBeforeBsp`, which itself precedes `SP_worldspawn` and BSP entity construction. [The actual prepass](../../../../../src/game/gsc_host/g_cod1_actor_bootstrap_host.inc#L527) checks every parsed declaration, rewinds the genuine ENGINE parse cursor, then sets `prepassReady`.

The exact general profile selects enable1/mode43/ActorPrefix1. [GscTestEarlySelected](../../../../../src/game/gsc_host/g_cod1_early_program_handoff.inc#L33) therefore selects the early preparation lane. [PrepareBeforeBsp](../../../../../src/game/gsc_host/g_cod1_gsc_test.c#L2047) cannot call `GscTestInitPhase(...,1)` without a non-NULL current `G_Cod1ActorProgramPlan`. [That getter](../../../../../src/game/gsc_host/g_cod1_actor_bootstrap_host.inc#L568) requires a nonempty plan and [Cod1ActorProgramCurrent](../../../../../src/game/gsc_host/g_cod1_actor_bootstrap_host.inc#L545), including actual owner, enabled, declarationsReady, prepassReady, and nonclosed/noninvalid state.

Inside `GscTestInitPhase`, the observed R203 message follows another successful current declaration-plan lookup and actor-program selection. The unique R77 load/preflight diagnostic is later in that same body, at `gsc_session_prepare_program`. The ordered positive observations thus establish passage through the declaration prepass and plan admission. They do not rely solely on absence of the old canonical-domain error. The private flags are **inferred necessary conditions**, not directly sampled runtime fields or a public lease receipt.

## Next refusal and remaining limits

The next actual barrier is the unsupported `magicbullet` call at source line563. The selected original `pak4.pk3/maps/burnville.gsc` is54680B, SHA256 `91bdabbbf0a5f539c8406ef37582596a447db00afa106200bb647f2d735e948c`; direct in-memory source readback confirms a `magicbullet` call on that line, without publishing original text. Attribution to this selected root is an inference from its static source and the selected script. The runtime diagnostic does not identify a VM module ID.

Neither the exit0 of ENGINE’s command batch nor this later refusal proves completed BSP Actor construction, original stock GSC execution, warm Actor/DObj/Generic authority, graph publication, full-tick operation, campaign completion or a speed gain. The spawner raw-class comparator has component coverage; full `ActorSpawnerHookCurrent`/`ActorEntityPhaseCurrent` callback, reset and reuse certificates remain source-proof/handoff limits, as recorded in [the ownership scope](ownership-validation-scope.md). No additional native job was invoked by this qualification.
