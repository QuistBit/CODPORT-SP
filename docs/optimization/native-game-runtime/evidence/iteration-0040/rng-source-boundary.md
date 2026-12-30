# E0042 — pre-native public GAME RNG boundary

Source review only. Parent `ac7b9d0a6a82ebc449d5b745267b75c85d546305`, production src-tree `73dc8ae6befdfcec9b1cdab81f223295b60dd173`. No production edit, original-resource access, compiler or native child was used by this review. [Machine receipt](rng-source-boundary.json) records source pins, actual compiler contexts and all sixty reused object hashes matched against the published E0041 opaque inventory.

The owner is the actual private `cod1RngOwner` included by [g_main.c](../../../../../src/game/g_main.c), not a standalone replacement. Its [public implementation](../../../../../src/game/g_cod1_rng_owner.inc) admits a no-save SP map incarnation and keeps the full DWORD clock seed. Draw15 and DrawPair share that one state. The independent expected LCG belongs only to the fixture; the component must infer consumption through later public draws and never inspect or seed private owner state.

## Public initialization cut

The source-grounded cold cut is `dllEntry` with a strict QDECL diagnostic ENGINE service, public EntityMapBegin, authentic `trap_Cvar_Register(&g_gametype,"g_gametype","0",CVAR_SERVERINFO|CVAR_LATCH)`, then public RngOwnerBegin. The registration row is in g_main.c173. Filling the complete public vmCvar_t reply as SP2 reflects an ENGINE response; it does not initialize entities, MapReady, actors, a graph, player or full GAME.

A successful Begin performs exactly savegame_loading0 / milliseconds seed / savegame_loading0. Unknown restart values or non-SP stay legacy without those imports. Initial loading refuses before clock; a late loading change refuses after clock. Every externally callable step is fenced by epoch, busy, SP, restarted and unchanged level time. A repeated Begin on the attempted epoch performs no imports and cannot reseed or revive an End/refusal.

Ready requires fresh policy, ready/nonbusy owner, its nonzero epoch equal to public EntityMapEpoch, SP and not-restarted. It does **not** require MapReady, G_Cod1MapEntities, Actor or world completeness. Cold `level.time==0` and `level.restarted==0` may be asserted but must not be written. The real map cleanup reaches no engine teardown when factory/vehicle/loop/actor/ammo banks have no present/published rows; the fixture must still reject any unexpected import rather than silently supplying it.

Public MapEnd clears the active map epoch and retires owner readiness through epoch comparison; it does not itself call RngOwnerEnd. A later MapBegin advances the actual map incarnation. MapEnd from the milliseconds callback makes BeginSame fail before the second save trap, so no stale seed is published. These are cold owner transitions, not a loaded-world teardown test.

## Exact header and object compatibility

The E0041 actual sixty-TU build has contexts54 historical609A /5 current /1 historical713A. g_main and the entity host are current; g_syscalls is historical609A. All three nevertheless used byte-identical actual `g_local.h`, `q_shared.h` and `bg_public.h`, matching the current headers that the new main will include. Thus the directly accessed level and g_gametype declarations and public vmCvar_t come from the same layout generation.

Only their g_public.h differs. The current and historical541A headers have the identical initial import enum: print0, error1, endgame2, milliseconds3, cvar-register4, update5, set6, integer-query7. The source receipt separately pins both generations. The expected Win32 vmCvar_t layout is272 bytes, offsets handle0/modificationCount4/value8/integer12/string16, string256; serverinfo4|latch32 gives36 and SP is2. Fresh main must enforce the sizes/offsets/constants through compile-time assertions; this review did not execute a new layout compiler.

All sixty objects are from the actual E0041 plain `/MT /GL` GAME build. The fresh main must match `/MT`, and the standalone link must retain `/LTCG` and winmm.lib while replacing DLL/DEF startup with its console main. No second G_Printf, dllEntry or GAME global is permitted. Plain and ASan use the same actual GAME object bytes. ASan fresh main is compiled without `/GL`; no GAME-source ASan compile is performed, and coverage is guaranteed only for the fresh main, not all GAME bodies or LTCG transformations.

## Acceptance boundary

Actual public owner draws through a typed diagnostic Session adapter can prove shared-state ordering, complete seed handling, no Session reseed, wait/resume and consumed late failure. The Session entity/query/sink services still are diagnostic. Such an adapter does not execute the static full GscTestRandomFloatSame live host. Actual GameInit/world, original ENGINE getter/coercion/ambient FP, whole-GAME ASan, campaign completion and full server tick remain unproved. CPU/wall/memory describe whole functional children; no performance claim follows from this component.
