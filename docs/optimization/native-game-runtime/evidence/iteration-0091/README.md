# E0093 — bounded native model registration gate

Iteration91. Parent `e7e5573ede174bc1d47149008e1928a56f102532`, active source `12b5419d4e10b6f8eb05fbe5ddccda78e2bb8222` unchanged. Proposed source `b65648909c9dde8d31479da89ca8a2be2f1054d7`, **NOT_APPLIED**. [Separate full patch](proposed-factory-model-registration.patch) · [original/phase contract](native-registration-contract.json) · [commands/results/pins](validation-summary.json).

13 actual original-DLL resolver44600 cases establish the remaining lookup policy: empty0, existing ASCII case aliases (also prefix case), late missing-name error before mutation, initial resource→model-table→CS→dirty publication, first-gap termination, slot255 and full late miss. The original resolver also accepts bare registered names and does not normalize slash/backslash. Original code is executed with authored configstring/resource/error leaves; real ENGINE resource loading, VM recovery and GAME initialization are not accepted. The local commercial DLL remains hash-identical; only authored source and metadata are published.

Targeted direct flag xrefs qualify startup interval1ED30..1EE00 and additional temporary windows. This flag is not simply “map is loaded”. The proposed GAME operation now finds existing entries through a read-only, map-cache-epoch-checked first-gap lookup, preserves the canonical resource name for ASCII case aliases and permits creation only under its captured initialization permission. Missing CS or resource cannot reopen initialization on a late call. A registered CS with no matching bank receipt refuses even during initialization, rather than inventing resource authority. Existing repeated/changed/empty native field prefix, keyed cleanup and copied-owner/reentry fences remain.

This is a bounded implementation: original bare names/general coercions are not yet supported; safe xmodel paths remain the resource domain, and new registrations keep the old lowercase-prefix create rule. The current initialization flag still comes from legacy modes28..43 around the real GAME SessionStart. **Independent declaration startup has no dedicated registration interval yet.** The next step is an explicit current map/Session-owned startup scope, not a broad level.spawning check or permanently enabling the legacy profile. Constructor activation remains off; genuine current tags/pose and independent original frame ownership are also pending.

140actual-proposed-source cases plain +140ASan =280PASS. The real read-only lookup is extracted alongside actual proposed ENGINE/GAME setter/lifecycle code. Added cases cover late reuse/case aliases, missing CS/resource and first gap, lookup callback owner deletion/reuse/reentry, initialization changes and model-cache epoch/retirement. Existing120lifecycle cases rerun because the setter's lookup and phase dependencies changed. Configstrings/resource/allocator/physics/DObj results remain authored leaves; this is not genuine GAME bootstrap/pose or a full historical R43–R57 replay. Full GAME is not ASan.

Changed GAME compiled with the unchanged standard MSVC x86 target/groups/header sets;7input snapshots, real g_spawn/entity-host/test dependency records, dllEntry/vmMain exports and no C4013 checked. GAME wall63.375s. Unchanged ENGINE/CGAME/UI are reused from the E0092 paired build after actual dependency records confirm none reads the three new GAME inputs; this is not a fresh four-module build. Active E0090 GAME/182checks and delivered796d1dc archive remain unchanged. No repeated game/frontier attempt or performance A/B.

Reproduce in a separate checkout/copy; keep the active branch untouched:

```powershell
git apply --check docs/optimization/native-game-runtime/evidence/iteration-0091/proposed-factory-model-registration.patch
git apply docs/optimization/native-game-runtime/evidence/iteration-0091/proposed-factory-model-registration.patch
python docs/optimization/native-game-runtime/evidence/iteration-0091/run_proposal.py --proposal-root C:\path\proposal-copy --build-dir build/native-game-runtime/repro-e93-plain
python docs/optimization/native-game-runtime/evidence/iteration-0091/run_proposal.py --proposal-root C:\path\proposal-copy --build-dir build/native-game-runtime/repro-e93-asan --asan
python C:\path\proposal-copy\tools\build_windows.py --output C:\path\proposal-build
```

Initialize the accepted MSVC x86 environment first; invoke the evidence runner in the automation checkout against the separate source copy. Original oracle compile/link/run commands and local DLL hash are in the summary; no original DLL/resources are included. Technical91/count27; E0071 attempt69/passnull and observed86 spawnTurret4/ATR0/postlink absent unchanged. Master, Pathfinder, original GSC, client/renderer and50ms/20Hz unchanged.

A user log arrived during publication: [bounded diagnostic metadata](user-proton-log-diagnostic.json). Direct launch without PowerShell reached Training and GSC startup, then lookAtTarget refused at the source-correlated face/generic clock guard. No full pass or binary identity proof. This new functional blocker takes next-iteration priority; the independent registration-startup scope remains queued.
