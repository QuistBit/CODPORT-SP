# E0150 — owned GAME loop alias projection

Iteration148; parent `84182b5124a1bf79a1392df190e90593a0539bce`. [Single-file GAME review patch](proposed-native-loop-projection.patch), [exact composition/pins](proposal-inputs.json), [commands/results/limits](validation-summary.json). Candidate source `3693b608c03ba5414c7b46c609015ed752076308`; **NOT_APPLIED/HOLD/selectorOFF**. Active server652b/code905ad91/user E0138 unchanged.

The real unoccupied C1TU worker already returns the original loop alias/timer projection. Factory adapters refused every nonzero loop and required public loopSound0. Replace that zero-only assumption with a private allocation-owned last loop alias and exact equality to the public field. Under existing real map/Session/frame/full-pool/alias-bank fences, accept only the genuine independent-map native namespace and a nonempty terminated valid alias. Commit the actual returned byte with native timer/control/due prefix, then use the existing actual C1NE allocation publication and closed-frame current query. No PCM/registration/selection/played-sound ACK is fabricated; no native index is translated to RTCW.

Both modeled/no-model admitted steady paths now project the original loop. Modeled steady still makes no pose/trace call. The qualified original timer/motion kernel is unchanged: timer decrements50ms; expiry without cooldown retains loop for that step and clears on the following step. Same-frame duplicates never repeat worker/publication. Failed later publication retains local native prefix and marks the frame failed; existing exact retirement compensation/live owner checks prevent stale use. Private loop equality rejects a forged public alias even if the request copies that forged field. Full original slot/generation/reentry/map/journal checks remain.

**Cooldown/event0xAC remains a hard refusal.** It plays a cooldown alias and cannot be implemented as stop or silently dropped. This bounded loop reconstruction is not an activatable audio pipeline. [Specific remaining event boundary](remaining-event-boundary.json): current entity event sequence/fields travel8bits, CG mutates event/eventParm while dispatching ring members, and existing snapshot/current-owner checks compare full state. Genuine event cursor/replay/wrap and stable snapshot provenance must be established before an actual CG loop/event caller can consume these helpers. Do not disable equality checks, invent a source centity or reuse unrelated event ordinals.

16 new loop groups/config plus162 factory and85 entity/current-query cases/config pass plain and ASan. New cases cover modeled/no-model timer/clear/duplicate behavior, no added pose work, closed-frame query, forged public alias, empty/unterminated alias, refused publication/failed retry, callback compensation and retained cooldown refusal. Actual production GAME owner/router/worker/state/request/query run with authored Session/bank/ENGINE-trap/model/CM leaves; no whole paired GAME or real audio device. Initial empty-alias admission was caught and fixed with explicit nonempty check; final source rebuilt/retested. No mathematical/owner check was removed.

Only changed GAME rebuilt: 56.487s wall, `12d023d7b098ed72d2eca545da02a6739871dd1952d792ac221ddeedf6ebd96e`/4080128B, dllEntry+vmMain exports, noC4013, one exact source snapshot and60 dependency records. ENGINE/CGAME/UI and closed selection/clock/source/kernel suites reused unchanged from E0149. No ABI/interface/protocol edit, game/Training/us_intro/Proton/performance claim or user artifact update. Whole module not ASan; component is ASan checked. New row field/validation cost unprofiled before activation; wrapper CPU/RSS not full compiler/SV cost.

Reproduce in qualified x86 MSVC developer environment:

```powershell
python docs/optimization/native-game-runtime/evidence/iteration-0148/run_loop_projection.py --proposal-root <composed-proposal> --build-dir <new-directory> --asan
python docs/optimization/native-game-runtime/evidence/iteration-0143/run_factory_frame.py --proposal-root <composed-proposal> --build-dir <new-directory> --asan
$env:CODPORT_PROPOSAL_ROOT='<composed-proposal>'
python docs/optimization/native-game-runtime/evidence/iteration-0101/build_proposal_game.py --output <new-build-directory>
```

Next: genuine cooldown event identity/transport and stable CG operation capture/caller, then existing native choice/Fresh/pool/backend plus per-frame pause/current integer-rate, seek/EOF and paired restart/unload. Keep all proposals HOLD/selectorOFF until the complete pair handles loop and cooldown without RTCW fallthrough. Existing native namespace occupation and user3800/full Training remain independent pending acceptance. No original resources are published.
