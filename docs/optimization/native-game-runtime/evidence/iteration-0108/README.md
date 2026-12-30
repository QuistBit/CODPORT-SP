# E0110 — factory rows and thread certificates own the actual journal

Iteration108, parent `37b6ef7d24bcea92cc2d09f0e342af9c7fbe3cda`. Active source `c4a6dffb4b87f22659a52ca016ed6f7a8421a1ef` unchanged. Current [13-file NOT_APPLIED patch](proposed-registration-owner.patch), proposed tree `11fc34d909665a4d7c13705a00e2d079adf1f765`, supersedes E0109. [Validation](validation-summary.json) · [source proof](source-readback.json) · [pins](proposal-inputs.json).

One changed candidate file: g_cod1_turret_factory.inc. At the existing successful resource-row assignment, Prepare now copies journal kind/binding serial and CI epoch/incarnation from its captured item lease. A new pure JournalBody requires the row's actual binding/map identity. It neither invokes callbacks nor manufactures completion. Public/module/syscall/resource/receipt ABI and constructor selector remain unchanged/off; private row storage grows to hold the binding identity.

Old ThreadCurrent checked only the body and never called the live journal owner. Control1 uses actual initialized/published/bound map state, cancels the real binding and reproduces an old certificate grant. The new function snapshots borrowed reference, row, entity and journal **before** actual ItemCurrent; after that callback it compares all snapshots, current time/Session and pure allocation/body/binding predicates. No callback follows the final comparisons. Existing certificates expire on cancellation, reset, deletion, reused allocation or row replacement. Normal later completed reads remain valid after initialization closes; unrelated entity changes remain outside this owner. Private certificate outputs cannot overwrite row or common binding storage.

**Final30thread +35actual-model-owner +195model-lifecycle cases per plain/MSVC-x86-ASan configuration =520candidate PASS**, plus old-control1. New thread cases run the actual shared initializer/publisher/binding/ItemCurrent and actual row/body/certificate prefix. Resource completion is produced, not filled by the fixture. Row/entity/allocation, Session/map/module/CAR metadata/resource traps and admitted precache public-buffer privacy are authored boundaries. The prefix ends before the separate model implementation; model composition is exercised separately by the changed35case actual-owner fixture and195case actual setter lifecycle regression. Their previously documented authored boundaries remain; no genuine constructor/current pose/VM or campaign acceptance.

The change affects the row consumed by setmodel, so repeating the35+195model suites is justified. The real map-owner fixture now sets row binding fields to its actual initialized journal; legacy model fixture rows correctly retain kind0/serial0. Existing negative ENGINE Build/no-ticket, replacement/reset/link/cleanup and reused-slot tests pass. Original13/VM/math, unchanged E0109precache102/map adapter122 and E0107legacy compatibility are reused. First new fixture compile failed on a duplicate authored helper name; renamed only that fixture helper. Model preparation initially used an overwritten helper-script path variable; corrected the package reference. Accepted final-owned reports use unchanged production source; no guard or criterion was relaxed.

Final standard MSVC x86 GAME **PASS**, 63.735s wall,60actual dependency records/13source snapshots/48affected TUs/exports dllEntry+vmMain/noC4013. Prototype4068352B SHA`dad4dfeb8b06904568de56e03d9b27d2a87948e07ac5d8a3d01a23f936295977`. Whole GAME notASan; ENGINE/CGAME/UI not rebuilt. No new game run or performance A/B. The logical ThreadCurrent snapshot is row20064+entity3128+journal360+reference16 =23568B. These are native sizeof values/source-level snapshots, not measured memory-bus traffic or CPU cost. Cost and frequency must be profiled before production integration; no speed improvement or fullSV result is claimed.

This closes the **row/thread certificate part only**. Existing Direct still contains ItemCurrent and Prepare still uses the legacy initialization flag; FrameFence still needs actual owner admission before its final pool comparisons. Those are the next independently verifiable part. Do not treat this patch as completed independent factory/bootstrap, enable the selector, force ready/complete bits or repeat unchanged legacy Training as independent acceptance.

Reproduce on a separate fresh current checkout/copy; initialize MSVC x86. Components need no commercial resources:

```powershell
git apply --check docs/optimization/native-game-runtime/evidence/iteration-0108/proposed-registration-owner.patch
git apply docs/optimization/native-game-runtime/evidence/iteration-0108/proposed-registration-owner.patch
python docs/optimization/native-game-runtime/evidence/iteration-0108/run_thread_owner.py --proposal-root C:\path\proposal-copy --build-dir build/native-game-runtime/repro-e110-thread
python docs/optimization/native-game-runtime/evidence/iteration-0108/run_thread_owner.py --proposal-root C:\path\proposal-copy --build-dir build/native-game-runtime/repro-e110-thread-asan --asan
python docs/optimization/native-game-runtime/evidence/iteration-0108/run_model_owner_fence.py --proposal-root C:\path\proposal-copy --build-dir build/native-game-runtime/repro-e110-model
python docs/optimization/native-game-runtime/evidence/iteration-0108/run_model_owner_fence.py --proposal-root C:\path\proposal-copy --build-dir build/native-game-runtime/repro-e110-model-asan --asan
python docs/optimization/native-game-runtime/evidence/iteration-0108/run_model_lifecycle_regression.py --proposal-root C:\path\proposal-copy --build-dir build/native-game-runtime/repro-e110-lifecycle
python docs/optimization/native-game-runtime/evidence/iteration-0108/run_model_lifecycle_regression.py --proposal-root C:\path\proposal-copy --build-dir build/native-game-runtime/repro-e110-lifecycle-asan --asan
$env:CODPORT_PROPOSAL_ROOT='C:\path\proposal-copy'
python docs/optimization/native-game-runtime/evidence/iteration-0101/build_proposal_game.py --output C:\private\e110-game
```

Optional original-code control: reconstruct E0109 separately and add `--control-source C:\path\e109\src\game\gsc_host\g_cod1_turret_factory.inc` to the thread component with a fresh build directory. It expects one reproduced old stale certificate grant.

Original GSC/resources/Master/Pathfinder/client/renderer and50ms/20Hz unchanged. User archive/downloads unchanged. Technical108/count44/fullattempt69/passnull/frontier86. Next `NGR-0117B4T2B2B2B2RFP`: actual owner/initial phase in Direct/Prepare and frame fences, original partial ticket cancellation retained. FullTraining/us_intro/Proton/performance and B1C independent route remain unaccepted.
