# E0066 / iteration 0064 — stance actuator remains partial

This iteration ends with a bounded PARTIAL result. The initial original-game prototype produced stable standing/crouch/prone camera heights, but its bare `gostand` selector did not restore standing in that trial. That common selector is rejected. The corrected fixed stance preset is implemented and checked offline; its complete live stance/rise/jump route and paired R241 trace remain TESTING. No jump, R241 capture or full Training result is accepted here. E0065's separately accepted first three Training objectives remain historical evidence.

Server parent `9f366f16ea060be2acd378a430bdd05323bc84f9`; production source tree `0fe962e5eb7495f8727f177ddc42b0a228895658` unchanged. The diagnostic ENGINE remains SHA-256 `e406fbfce5e443ce97fb9f527bcc84119712158f600d3ed95c9b95a860c8b7f7`, with the same three accepted DLLs. No CoD rebuild, production VK fallback, GSC/state patch, teleport, cheat diagnostic CVar or `sv_cheats` change was used. Corrected tools are identified by their file pins below; final client publication metadata belongs to the accompanying provenance receipt rather than an inferred commit from a dirty working tree.

The initial original-game CFG was 1163 bytes, SHA-256 `85da6bc47debe67689d54fddb2f03210869117848e86aa64fc10e1be842e7201`. Its observed integer camera XY stayed `(4280,-4615)`, yaw -82; [retail-stance-result.json](retail-stance-result.json) records the bounded result:

| Actual action / phase | Camera Z |
|---|---:|
| Standing baseline | -30 |
| M2 selected crouch | -50 |
| M2 selected prone | -79 |
| M2 selected bare `gostand` | -79 |

A subsequent normal M1 `+gostand` visually raised the player. There is no following numeric standing sample, captured transient jump or clean release/landing witness for that action. Reject the common bare-stand selector on this bounded observation; do not generalize it into proof that the original command is unregistered or that every stand path is unsupported. Exact prototype server/client source, CFG and decision are retained privately under `build/native-campaign-runtime/e0066/rejected-plain-stand/`, with a separate archived [decision](rejected-plain-stand/decision.json), distinct from the corrected version.

The corrected server helper is 40675 bytes, SHA-256 `2d62ddbd3333d8acc51137bd5e6e1ca6616de95a9d00f60ab3cfb1bbb9062e3d`; corrected client tool is 4848 bytes, SHA-256 `8b6b72e9097eeb85050152b9b9d74276b4a6ea3ad69c17328f34e5cadde3d2e2`. Explicit `--test-mouse-controls --test-mouse-preset` selects one of three authored constants:

| Preset | Bytes / SHA-256 | Effective controls |
|---|---|---|
| `basic` (default) | 655 / `72026b3f32237ca46046c2f9170f8d404c58ffb4c4b9e6fcb17f75e9d2c0d6ab` | Existing scores toggle, viewpos and wheel forward ON/OFF |
| `stance` | 1035 / `b7c325c49f3d67fef619ff00d7732737d658daa2e5d300269b3085d13e6a0f48` | M2 crouch↔prone; M1 strictly the single command `+gostand`; M3 viewpos; existing wheel forward ON/OFF |
| `stance-trace` | 1262 / `3c5bda28ce4f78ebd8326080623c6e59827e1235ffe65ac5726a600ad6971a50` | Port only; stance controls with M3 viewpos plus alternating existing R241 start/stop |

The stance presets override the basic right-button scores toggle. They contain no bare-stand cycle member or arbitrary CFG input. `basic` retains its exact previous bytes and metadata, and the default/no-opt-in path remains unchanged. Nonbasic requires explicit controls opt-in; original `stance-trace`, invalid selectors and unsupported legacy helper capabilities are refused. Fresh copied CFG content/hash is checked against the selected factory constant and included in the final runtime immutable-input gate. Existing output directories cannot be reused. [tool-validation.json](tool-validation.json) distinguishes the initial design's 31 reported offline compatibility checks from final-revision syntax/guard review and seven independent factory-refusal checks. These are tool/source checks, not GAME/VM correctness tests.

Corrected live coverage did not finish; [capture-limitations.json](capture-limitations.json) records the observation boundaries:

- An original-v2 attempt and the first port attempt overlapped. WGC captures timed out for both while both were running. After the owned port was closed, original capture became available again. This is a bounded concurrent-capture observation, not an isolated cause or proof of a game input/rendering failure.
- A fresh sequential port-v2 attempt reached normal menus, GSC startup at 750 ms and the diary. Its owned 360-second deadline expired at the diary-input stage; no subsequent stance/rise/jump result is claimed.
- No M3 trace start/stop sequence was invoked, no paired CSV was produced, and no cheat event logger was enabled. Static trace availability is not a successful live capture.

All four game processes ended by their owned supervisor/deadline, exit 1 / `owned_termination`, and were reaped. Runtime/original archive/original runtime/Steam/Mesa immutable-input gates passed for every case; see [runtime-cases.json](runtime-cases.json).

| Private case | End reason | Whole-process wall seconds | CPU seconds |
|---|---|---:|---:|
| `e0066-original` | Supervisor request | 440.8887385 | 889.0 |
| `e0066-original-v2` | Owned deadline | 480.6088545 | 916.890625 |
| `e0066-port` | Supervisor request | 249.5476931 | 329.96875 |
| `e0066-port-v2` | Owned deadline | 360.3950158 | 654.171875 |

These are different functional workloads with capture retries, menus, loading, rendering and waits. They are not an A/B performance comparison, natural crashes or natural clean exits.

Source boundaries matter for the next test. Actual original default-CFG metadata binds SPACE to `+gostand`, CTRL to `goprone` and c to `gocrouch`; crouch/prone have no plus prefix there. Port consumers are in `src/client/cl_cod1_stance.h`, included and registered through `cl_input.c:310,948`. At `cl_cod1_stance.h:31–37`, `+gostand` first checks requested/actual low stance: while low it requests standing without jump; only an already-standing press invokes normal up input. `-gostand` releases it. Plain `gostand` at `:13` only changes the requested stance. Thus rise and jump must be separate observed actions, with a released button and settled standing baseline between them; a first press from prone is not expected to jump.

The stance bridge writes the existing UserCmd fields after ordinary input (`cl_input.c:636–646`, `cl_cod1_stance.h:38–52`). PMove applies stance permissions and ceiling-fit checks, sets duck/prone flags, body bounds and eye height (`src/game/bg_cod1_stance_move.h:3–32`). Its current heights are 70/50/24 from feet with eyes 60/40/11; the stance header explicitly scopes remaining prone body/yaw/terrain compatibility work. Do not equate RTCW moveup/movedown, lean or a visual camera-height change with complete original stance parity. The ordinary jump core requires suitable stance/state, an up request and its existing timing gates (`src/game/cod_jump_land.c:39–48`); an accepted takeoff emits EV_JUMP (`src/game/bg_cod1_jump.h:64–68`).

Original Training startup data contains no identified player jump/crouch/prone/stand permission ban before the five signs. Intro freezes controls at `maps/_introscreen.gsc:202`, unfreezes at `:258` and notifies completion at `:259`; Training waits for that notification at `maps/training.gsc:96`. Test only after actual intro completion. Later `allowedStances` calls in Training's runner routine are not player permission setters. Ordinary collision/permission restrictions can still legitimately reject a requested rise or jump and must not automatically be labelled input failure.

The existing R241 producer is available in the unchanged accepted ENGINE/CG files, but was not activated here. `src/client/cl_r241_frame_trace.inc:227–245` handles normal `r241_trace start`: it requires active CG and actual non-SMP, creates its own capture id/internal map generation/PID/QPF/QPC start/deadline, and asks CG to acknowledge. No external six-number writer is needed. Capture is bounded to 20 seconds, 2048 ENGINE rows and 4096 CG rows; row limits may freeze earlier. Automatic stop freezes only. Normal `r241_trace stop` is required to export both private CSVs before a map change (`:246–251`). Existing files are not overwritten. If actual SMP or another gate refuses capture, report the refusal rather than changing the rendering mode.

CG records predicted body origin/velocity and separate `pred_pm_flags` and `snap_pm_flags` (`src/cgame/cg_r241_frame_trace.inc:79–95,120`). PMF_JUMP_HELD has mask `0x2`; it is not an eFlags bit. R241 has no EV_JUMP or UserCmd upmove/buttons column. A valid trace can provide a bounded prediction/snapshot-flags and vertical-motion witness, not independent authoritative SV jump instrumentation or proof of which input reached PMove. An unsampled transient is INCONCLUSIVE. The M3 factory toggle advances even when start is refused, so a click or marker alone is not acknowledgement.

Offline acceptance must check both headers/footers/counts, shared id/map/PID/frequency/start/deadline, owned PID/module pins, no invalid/overflow/cg-lost, CG acknowledgement, ordered QPC containment, active non-menu/nonpartial/nonstereo frames and appropriate prediction masks. Existing `tools/opt_r28_frame_profile.py` and `tools/tests/actor_owner_observer/client_frame_trace.py` supply complementary validation; neither CLI alone is a jump classifier. The archived metadata-only [r241-protocol-plan.json](r241-protocol-plan.json) (SHA-256 `808dd0bac4779db442193fffaa46741026c0e7f9d2899d52a5ae4bf61f92a503`) records the protocol and source/module pins. Its internal trace map generation is not a GSC epoch.

Next, run sequentially with PORT FIRST, sufficient bounded lifetime and a fresh output directory. In `CODPORT-SP-window-capture-test`, using the corrected published tool and existing candidate manifest:

```powershell
python -B tools/automation/window_capture_trial.py --go --server-repo C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime --manifest build/native-campaign-runtime/window-capture-candidate/manifest.json --test-mouse-controls --test-mouse-preset stance-trace --out C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime/build/native-campaign-runtime/NEW-private-port --seconds 1200
```

Reach normal Training/intro completion, confirm settled standing and forward OFF, use M3 to request trace start and verify acknowledgement, perform an ordinary M1 stand/jump press/release, then M3 stop/export. Validate the pair before accepting a prediction/snapshot witness. Check stable crouch/prone/rise separately. Preserve the existing finite supervisor deadline; if OFF or input confirmation fails, stop only the owned child. Then test the corrected original `stance` preset sequentially if the remaining session budget permits; a missed transient original jump remains inconclusive. Keep authentication stdin-only and raw images/logs/resources private. No fixed mission route or state forcing is authorized by these reproduction instructions.

The separate finite local RDP client self-exited 0 after wall 1501.3920099 seconds for its requested 1500 seconds; its job was closed and child reaped. A later independent WTS query is to be recorded separately from the report-time state. No logoff or system policy change is claimed.

Open: corrected two-engine stance/rise verification, the bounded port jump trace, original transient jump evidence, course/jump/posture progression, weapons, saves/loads, Training → us_intro, audio/dialogue equivalence, full actor/collision behavior, keyboard repair, parity and performance. This iteration does not revoke E0065's first-three-objective result or E0064's separate basic-actuator result.

Final client tool-only publication: `b891876f84c162ce3f07e29adc042613383473db`; no source merge. [RDP cleanup](rdp-cleanup.json) records the later independent session2/state4 query. Authored rejected prototype sources/CFG are archived here beside their decision; commercial resources and raw logs/images remain private.
