# E0063 / iteration 0061 — first Training objective completed

Parent `7c63bec8131d7ef1ff4972c1dd33cfb0924f4664`; CoD production tree `0fe962e5eb7495f8727f177ddc42b0a228895658` unchanged. The separate client test branch remains `948386ad057908868f8ffc695abd0283ed21c415`, ENGINE `e406fbfce5e443ce97fb9f527bcc84119712158f600d3ed95c9b95a860c8b7f7`, with the three accepted DLLs. No branch integration or new CoD compilation occurred.

The actual port followed NewGame → Regular → diary → normal Training. After the introduction, real Sky mouse gestures centered the view on five distinct signs. The HUD displayed the next instruction. The numeric producer/consumer-bound log oracle then observed objective 1 DONE: command 766, slot 1648, state 3; objective 2 CURRENT: command 767, slot 1649, state 4. Native Training epoch 1 / compiled session 1 / script start 750 ms. The final complete log, collected after the owned game process was stopped and reaped, retains both states. This accepts the first look objective in this port run. No original live five-sign control run was performed this iteration.

This does not accept full Training, movement, the objectives screen, remaining actor lifecycle, sound/dialogue equivalence, saves/loads, Training → us_intro, original/port visual or numeric parity, or a GAME performance improvement. A visible caption is not proof of heard audio. Individual trigger hits were not instrumented; aggregate objective completion and successive numeric publications are observed. Raw screenshots, scripts, PK3s, saves, binaries and logs remain private. Public metadata contains no extracted objective strings or commercial payloads.

The engine's temporary capture path is compiled only under `CODPORT_TEST_MOUSE_CAPTURE` and enabled with `+set in_testWindowCapture 1`. It remains isolated in the client test branch. Prior E0060 tested focus release/recapture; this iteration adds a real gameplay result using that engine. External pointer position is not the game's internal UI cursor or camera state.

Actions were relative to the actual observed game window, never a reusable desktop route. Port menu center 321,271: drags (+200,+150), (+229,+72), then zero-delta center click opened skill selection; (-104,+8) selected Regular. After load, (+318,+235), then (+0,+230) dismissed the diary normally. A subsequent dy -220 leveled the changed camera pitch. No `g_playerstart`, `cg_norender`, objective state, actor state or original GSC was forced. Do not execute legacy `training_player.cfg`.

| Observation / private screenshot | Relative mouse drag from 321,271 | Numeric objective events in checkpoint |
|---|---|---:|
| After intro | — | 13; objective 1 current |
| Grenades sign | -150,-50 | 14 |
| Team sign | +300,-150 | 15 |
| First cover attempt, off center | +300,+150 | 15 |
| Cover correction, centered | +85,+5 | 16 |
| Reload sign | +300,-130 | 17 |
| Suppress/flank sign | +300,+120 | 20; objective 1 done, objective 2 current |

These event counts are objective configstring publications, not counts of individual look-at hits. Coordinates, timing and order must be adapted to fresh Sky observations. `private-checkpoints.json` pins the six unchanged private images; none is published.

The new offline collector is archived byte-for-byte as `objective_extract.py` (original SHA-256 `8ebfff69dab2c0711b1a2891f31a9ace7377e3b8c2878e464d4d929ea9ccf758`). Restore it to `build/native-campaign-runtime/e0063/objective_extract.py` before running: its private paths and exact module/source bindings are deliberately specific to this experiment. It reads only bounded complete log lines and actual on-disk producer/consumer module pins plus the launcher-owned identity receipt. It exports numeric objective states, not strings. It does not read process memory or claim a native atomic snapshot. Unobserved slots remain null; an observed empty record is state 0. The last ordered native-marker segment wins even if an epoch number repeats; an incomplete tail is explicitly excluded. A later map/epoch requires a fresh qualified observation. The final report hash differs from earlier live checkpoints because the launcher finished its process/cleanup report.

Source admission: `src/game/bg_public.h:197` defines the 1647 base and 16 slots; `src/game/gsc_host/g_cod1_objective_host.inc:100` and `:133` publish base+index and current=4; `src/cgame/cg_cod1_objectives.h:178` maps completed=3; `src/cgame/cg_cod1_objective_state.h:62` admits a single state digit 0..5. `src/game/g_cod1_trigger_lookat.inc:32` uses the real alive/connected player, eye origin/angles, finite ray and solid/body occlusion before delivering trigger(player). No positive per-hit WithPayload log exists, so missing hit logs are not treated as missing gameplay hits.

Nine reproducible offline oracle checks passed: no marker/no states, unobserved null, latest non-Training refusal, repeated epoch segmentation, partial-line exclusion, invalid state refusal, nonmonotonic command refusal, missing compiled session refusal, and the actual final done/current receipt. These validate the acceptance oracle, not the full GAME or VM. Independent read-only source review found no material acceptance error.

The other hypothesis was scan-preserving W through the installed Microsoft OSK. Windows `osk.exe` version 10.0.26100.9949 / SHA `62912e3b71aa85e04f3f7a9a2665b4b7894b6e05e9c87214572f362cdc879beb` had a valid Authenticode signature. After the owned W fixture was observed focused/active, one Sky UIA click on W activated OSK instead. The fixture lost focus and received zero W events, dropped 0. OSK was closed through its own Close control; a fresh inventory found neither OSK nor fixture window. The fixture ended on its 300 s deadline (receipt elapsed 301000 ms). Reject this UIA-click route; this does not prove all OSK modes fail or establish OSK scan codes. Do not repeat the same click without new evidence, introduce a production VK fallback, or write a homemade input injector.

The game ended by owned supervisor request, exit 1 / owned_termination, not a natural crash. Process reaped; all original/runtime/Steam/Mesa immutable pins passed. Whole-process wall 801.6722701 s, CPU 1265.953125 s (user 1087.703125 / kernel 178.25), peak working set 788299776 B / pagefile 1037283328 B. One functional workload includes GAME, renderer, UI, loading and waits; no control/candidate comparison or GAME-tick conclusion follows.

Native local RDP independently self-exited 0 after wall 1500.7613407 s, no outer timeout, owned job closed and child reaped. Three precredential session checks were WTSDisconnected. Its report sampled WTS state 0 at exit; a later independent query returned state 4. No session logoff or system policy change. The raw report retains its legacy experiment E0057; the game launcher retains E0060. The enclosing observation is E0063; labels are not rewritten to imply new launchers. The legacy `target_session_verified:false` field is preserved; no raw capture gate or arbitrary desktop export was enabled.

Reproduce on this VPS under the existing mutex, fresh private output directories, secure stdin-only local RDP (`e0061/profile.json`, 1500 s), accepted Mesa/year2005 and the separate client worktree:

```powershell
# In CODPORT-SP-window-capture-test; the manifest is relative to that worktree:
python -B tools/automation/window_capture_trial.py --go --server-repo C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime --manifest build/native-campaign-runtime/window-capture-candidate/manifest.json --out C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime/build/native-campaign-runtime/NEW-private-port --seconds 1000
# In the server repository, after restoring the archived collector to its private path:
python -B build/native-campaign-runtime/e0063/objective_extract.py --log build/native-campaign-runtime/NEW-private-port/profile/main/rtcwconsole.log --out build/native-campaign-runtime/e0063/NEW-objective-checkpoint.json
python -B docs/optimization/native-game-runtime/evidence/iteration-0061/check-objective-oracle.py --collector build/native-campaign-runtime/e0063/objective_extract.py --real-log build/native-campaign-runtime/e0063-port-look/profile/main/rtcwconsole.log
```

The real-log oracle check deliberately expects this archived run's command 766/767 and is not a generic future-run mission oracle. The collector itself is read-only and refuses stale/wrong bindings. Keep all authentication and raw resources out of argv, environment, project files and publication.

Next: test a general optional controls-only actuator profile through normal bind/+exec in original and port, using supported Sky mouse actions for normal +forward/UserCmd hold and release. It must apply to every map, remain separate from original default.cfg, and never bypass mission logic. Only after input is proven should the objectives screen and next movement objective proceed. The original source/startup/actor blockers and broader headless GAME work remain independent. Prior E0062 wording was narrowed: the first fresh post-load sample after dy+235 was (0,235); X reset was observed, prior Y=0 inferred, not directly sampled.
