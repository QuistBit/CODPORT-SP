# E0097 / iteration0095 — native actor-head eye cache

Parent `649dde20f327383a8d3d37e60a3dfc704d664b3a`; previous source `1783170e2969885e211c66f39498d31b60d8fc98`; accepted production src `a42968fc7275a622209bda81e95341123f2a3e4b`. One GAME-private include changes. The native positive GetEye contract qualified in E0096 is implemented; the early pre-animation first-pose boundary remains open.

## Implementation

The actor GetEye branch requests BIP01 HEAD through the real tag/skeleton path. A separate private cache holds only world XYZ and the complete current Actor allocation lease plus physical GAME time. A successful repeated read in the same tick returns that result even after placement/tree changes, matching the original native timestamp fast path. New ticks or a different allocation require a fresh real pose. ActorLookReset cancels an active owner and clears the cache. Private-range checks cover the new storage.

Cache hits still validate request/map/current/lease and full Actor/Entity snapshots. Cache misses keep the existing pose/clock/resource/range/FP checks. Cache and caller output are published only after the last fallible check; refusal cannot attach a new timestamp to old XYZ. No phase reorder, timestamp substitution, lazy animation update or bind/static eye was introduced. The separate revision-keyed model-space DObj cache remains in place. Player dispatch is unchanged. The native helper's heading-cache side effect, missing-head fallback, fresh-time0 initialization and save/load history remain outside this bounded implementation.

The original GAME witness is reused from [E0096](../iteration-0094/original-eye-contract.json), not rerun without a changed original dependency. Its native registered getter consumes a sentient and caches head world XYZ per GAME time; it does not establish a general old-clock exemption. [Implementation contract](head-cache-contract.json).

## Verification

[Receipts](validation-summary.json): 834 inherited cold request/owner/range/FP cases plus41 new warm-cache cases per executable, plain and ASan PASS. Warm faults cover all13 retained Actor/entity/deletion/reuse/map/time/request/current/receipt/reentry mutations at both actual caller callbacks, plus reset/private-alias/stale-cache-lease checks. The controlled two-bone ABI fixture names its bone after the actual native head query.

Original-resource composition:17cases plain+17ASan on actual GetEye→Unmounted→Face sample/resource/matrix services, real ATR2078, four models/eight model-parts files and47 original clips. It compares head matrices/replies bitwise between permitted paths, verifies warm world-space reuse after real tree/placement changes, next prepared-tick refresh, reset and failed resource/owner publication. The actual initializer permits `(nativeAnimTree,nativeDObj)=(0,0),(1,0),(1,1)`; the first expanded fixture incorrectly forced0/1 and correctly failed. The fixture was corrected to the real gate without changing production. Initial/old receipts are distinct from final source-pinned17-case receipts. No new standalone resource infrastructure was added.

The resource runner reuses E0030 extraction/fixtures but compiles a new declared primary and new main. Its explicit adapter accepts the current E0094 classifier instead of overlaying the old E0025 helper. Actual functions/generated inputs/dependencies and final primary are verified; intermediate manifests are lineage, not claims about the compiled new primary. The old TAG_EYE77 frozen numeric/performance receipts remain references for that tag, not golden head coordinates.

Standard MSVC x86 GAME build PASS (66.756s wall); source snapshot, actual host dependency, dllEntry/vmMain exports, and no C4013 checked. GAME SHA256 `6f76db6cab2fa50204b480d989adc68fc1b8f0fa6f3b989cab9e09e119f1b8ba` (4051968B). Unchanged ENGINE/CGAME/UI reused after105 actual dependency records exclude this GAME include. Whole GAME is not ASan. Component CPU/wall/memory/commands are retained, but no speed/SV/FPS claim or performance A/B was made.

Reproduce in the pinned x86 MSVC developer environment, using fresh output directories:

```text
python tools/tests/run_actor_eye_cache_test.py --build-dir "<repo>/build/native-game-runtime/<fresh-abi>"
python tools/tests/run_actor_eye_cache_test.py --resources --main "<Call of Duty>/Main" --build-dir "<repo>/build/native-game-runtime/<fresh-resources>"
```

Add `--asan` with another fresh directory for each suite. Resource preparation uses original archives privately and cleans the temporary payload. No original binaries, commercial resources, disassembly or credentials are published. Standard GAME build uses the repository windows-x86 target/header configuration and the recorded GAME-only driver derived exactly from tools/build_windows.py.

## Integration and next step

NCR-200B2A DONE bounded production head/cache restoration. Split from phase ownership because this native contract is independently qualified and retains the current cold-pose guard. NCR-200B2B IN_PROGRESS: explicit current Session/map/Actor phase-owned read of real committed animation state before the dedicated actor update, with host time distinct from tree tick and unchanged reentry/generation/notify/mutating-owner protection. Existing real scripted/Face/source samplers must consume that explicit authority; do not simply remove PreparePose. Then compile changed GAME and replay this changed path once.

No new game run: the known first cold selected950→host1000 preparation failure is unaffected, so repeating it cannot accept this positive-pose change. Actual full Training/us_intro remains unaccepted: attempt69/passnull, cadence31 since64. E0071 input and E0095 pose boundary remain. Independent native spawnTurret frontier is separate. Current user download still contains E0094 b0d905 GAME; this internal intermediate module does not replace that archive or claim a complete startup fix. The seven-file common factory proposal remains NOT_APPLIED and must be adapted to this current source on resumption.
