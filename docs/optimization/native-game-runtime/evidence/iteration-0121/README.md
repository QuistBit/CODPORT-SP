# E0123 / iteration0121 — actual GAME entity owner for factory rows

Parent `0e08373ddc650b2bb934453c81766f1f91dba5c7`. Active production source `c4a6dffb4b87f22659a52ca016ed6f7a8421a1ef` unchanged. **Current accepted proposal** is [32-file separate patch](proposed-entity-frame.patch), source `76da26c079f4c0febfa0e40b70cb4e1de99464e7`, NOT_APPLIED, independent selector OFF. Supersedes E0121/iteration0119 source `0c728c3735fb9e7e518760f9b40a842301c24327`. [Pins](proposal-inputs.json) · [compilation/components](validation-summary.json).

Implements the concrete [E0122 native per-entity phase](../iteration-0120/README.md), without repeating original scheduler/math work. Four proposed paths change: `g_main.c`, GAME-private `g_cod1_turret_factory.h`, `g_cod1_turret_factory.inc`, new `g_cod1_turret_factory_entity.inc`. The other28accepted files/ENGINE/VM/math/wire are unchanged. No client branch, original GSC, tick50ms/20Hz, Pathfinder or Master edits.

`G_Cod1EntityFrameRead` returns a16B synchronous value from actual GAME ENTITIES phase/cursor/frame number/time/previousTime and current allocation. It refuses outside that phase, a wrong cursor/time/frame, spawning/restart and stale allocation; refusal leaves output untouched. It is an internal scheduler readback, not a VM/pose grant. `G_RunFrameEntity` calls the exact factory allocation after existing structural handling and before donor Think. Not-independent returns preserve donor behavior. Owned refusal calls the existing error route and returns, never executing donor Think.

The new factory entry uses actual GscTestEnter/Leave and actual frame readback, requires running idle Session/current map/common journal/physical-logical/row identity, and checks them before and after callback-capable work. It stamps the row before owner callbacks. Successful exact-frame duplicate does no worker or external owner callback; failed/pending duplicate cannot become success; changed physical time/backwards frame refuses. Writes after callback use the same live private row serial/allocation, never a replacement. A common per-row worker preserves the previous legacy bulk order and native firstthink/no-model semantics. Legacy vehicle routing remains unchanged; no broad profile was enabled. Four integer stamp fields add16B per row, capacity32.

**Checks passed in plain and ASan:**

| Actual-source component | Cases/config | Principal boundary |
|---|---|---|
| Existing factory regression |162| Constructor/journal/model phases/whole-pool fences/firstthink and retained partial prefixes |
| New entity owner |55| Actual readback/router/entry/RunThink, once-frame, future due, external mutations, wrong phase/cursor/clock/Session/map, reentry, failed duplicate and no donor fallthrough |
| Existing paired legacy route |15 /16VM calls| Actual VM/traps/cases/pointers/ENGINE pool/pose/point wrapper after row-worker refactor |
| New paired entity route |15 /16VM calls| Same actual VM/ENGINE with actual g_main entity router/readback/new owner, coupled delete/reuse/retirement/nested nonframe and missing/refused pose |

The55case test intentionally swaps two real constructed factory rows relative to their entity slots: only the current entity is updated, then the next cursor updates its own row. Model firstthink still checks actual ENGINE matrices through ordered world rays and native negative-zero restPitch. Missing tags,31all-clear rays and late refusal preserve previous semantics. Registered-model steady handler12 remains an explicit refusal, independent selector stays OFF.

The components execute actual router/readback/RunThink/entry and actual GscTestEnter/Leave. Outer GAME script/entity-loop phase/cursor values, Session/CAR/CW/model data, unrelated movement/structural/script branches, DLL loader and terminal CM are authored. Fatal/Drop terminals are captured; full error unwinding is not claimed. Actual paired native VM/pool/pose/trap code runs, but this is not full GAME frame, real model FS/full collision/bootstrap/whole original Actor ordering. Existing grouped legacy Training Actors were not moved. Whole GAME is not ASan; component sanitizer coverage only.

GAME compile/link PASS in 52.745s:60actual dependency records,4changed input snapshots,3affected TUs (g_main/host/header consumer), dllEntry/vmMain exports, no C4013. GAME SHA`d25cbbbf2e520068e2f2766e174f92b7848d856e981fc15e9cadb85280b6db91`/4075008B. ENGINE/CGAME/UI source is unchanged and previous paired full-build receipts are reused. First private build lacked non-src build-support files; copied pinned current tools/header/profile inputs and rebuilt. Fixture-only missing map-current/spawnpoint/unlink declarations/leaves were corrected before final checks; production guards were not relaxed. Inherited component C4405 remains, no final compile errors.

Reproduce on separate parent checkout plus patch with x86 MSVC initialized:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0121/run_factory_frame.py --proposal-root <patched-source> --build-dir <repo>/build/native-game-runtime/<fresh-factory>
python docs/optimization/native-game-runtime/evidence/iteration-0121/run_factory_frame.py --proposal-root <patched-source> --build-dir <repo>/build/native-game-runtime/<fresh-entry> --entity-check
python docs/optimization/native-game-runtime/evidence/iteration-0121/run_frame_pair.py --proposal-root <patched-source> --build-dir <repo>/build/native-game-runtime/<fresh-legacy-pair>
python docs/optimization/native-game-runtime/evidence/iteration-0121/run_frame_pair.py --proposal-root <patched-source> --build-dir <repo>/build/native-game-runtime/<fresh-entity-pair> --entity
```

For each add `--asan` with another fresh directory. Full compiler/link flags/actual extracted bodies/dependencies/owned cleanup are in JSON. GAME uses existing build_proposal_game.py with CODPORT_PROPOSAL_ROOT and fresh output. No original commercial resources/disassembly are published.

No game launch: isolated implementation risks have sufficient actual-source components; independent selector/steady lifecycle/real model/CM are not ready, so unchanged bootstrap would not exercise the new path. No performance A/B or speed claim. Full Session snapshots, inherited whole-pool FrameFence per entity, increased row snapshots and fixed-pool probes from ordinary entities require representative profiling before activation; component timing is not server cost. E0120 lazy FP-save candidates stay rejected.

**Next** restore registered-model native steady handler12 using already qualified C1TU14/22960 evidence. Qualify only missing model-dependent effects, implement the general unoccupied path with correct ownership/events, keep unsupported domains explicit; do not redo closed numeric kernels or add P0 infrastructure. Then independent selector/real resource/trace/bootstrap readiness and representative profiling before production activation. Full Training/us_intro/input/Proton/performance remain open. User E0101 archive is unchanged; no user release for this unintegrated proposal. Technical121/count57/fullattempt69/passnull/frontier86.
