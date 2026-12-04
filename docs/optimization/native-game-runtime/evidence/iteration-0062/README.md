# E0064 / iteration 0062 — common mouse controls accepted in both games

Real Sky mouse actions exercised the same optional controls-only CFG in original CoD SP and the isolated port. In both runs, wheel-up issued normal `+forward`, the next `viewpos` showed movement, wheel-down issued normal `-forward`, and two fresh readbacks after turning retained the same integer camera position. The objectives overlay was also observed on and off in both games. This accepts the bounded generic test actuator in these two runs.

Server parent `c592ab42ed480fa1ebee23c38a7b50d187c1ec61`; production source tree `0fe962e5eb7495f8727f177ddc42b0a228895658` unchanged. The separate client tool commit is `fc7206c69a0694e855167e518284b4e2a462c634`, parent `948386ad057908868f8ffc695abd0283ed21c415`, published tree `e04e3d4546d0d74d3878e91961c09582a2cd8851`; fetch/tree equality and a clean client worktree were confirmed. Its existing diagnostic ENGINE remains SHA-256 `e406fbfce5e443ce97fb9f527bcc84119712158f600d3ed95c9b95a860c8b7f7`, with the accepted DLLs. No CoD source change, compilation, branch integration or replacement of an accepted binary occurred this iteration.

The new server helper option `--test-mouse-controls` defaults to false. Server helper SHA-256 `32b70061a8bebc03d803a2d147d8826f3c782d900b08af4038c19b9810bb1aa9` is unchanged since the live runs. Explicit opt-in stages only the fixed authored [codport_test_controls.cfg](codport_test_controls.cfg): 655 ASCII bytes, SHA-256 `72026b3f32237ca46046c2f9170f8d404c58ffb4c4b9e6fcb17f75e9d2c0d6ab`. There is no arbitrary CFG argument. The helper adds normal `+exec` before a direct map command; these actual runs started at the menu and entered Training through the observed UI. The fresh private CFG copy is pinned, included in `runtime_copies`, and covered by the final immutable-input gate. Original `default.cfg`, GSC and installed resources remain unchanged.

| Control | Normal command behavior |
|---|---|
| Wheel up | `echo CODPORT_TEST_FORWARD_ON; +forward` |
| Wheel down | `echo CODPORT_TEST_FORWARD_OFF; -forward` |
| Middle button | `viewpos` |
| Right button | `vstr` toggle between `+scores` and `-scores` |

Left-button menu behavior and normal mouse look remain available. These are all-map control bindings, with no mission coordinates, objective writes, script replacement, input injector or production VK fallback. The actual original run now supplies live evidence for its normal bind/vstr/scores/viewpos route; port source alone was not used to establish original behavior.

The wheel control is a latched engine command state, not a physically held key. Port `src/client/cl_keys.c:1775` generates an automatic minus on KeyUp only when the binding starts with `+`; echo-first bindings execute only on Down (`:1847`). `src/qcommon/cmd.c:190` separates unquoted semicolon commands. In `src/client/cl_input.c:74`, argument-free `+forward` uses manual source `-1`; argument-free `-forward` clears forward state (`:111`). The wheel down/up events themselves are produced without keyboard `MapKey` in `src/win32/win_wndproc.c:334`. A focus change is not a guaranteed release for this latch: always send explicit OFF and verify stationarity before changing focus. If OFF cannot be delivered or confirmed, terminate only the owned child through its supervisor/deadline; do not leave a latched game running.

[controls-receipts.json](controls-receipts.json) preserves the ordered, numeric-only log observations and final process/pin receipts. Values below are integer camera/eye XYZ and yaw, not body/server origin. The operator made three relative Sky turns of dx +300 after OFF, then requested two fresh middle-button readbacks. The JSON records the resulting yaw change; it does not encode gesture timing or a physical hold interval.

| Case | Before ON | After ON movement | Two fresh readbacks after OFF and turn |
|---|---|---|---|
| Original | line 497: `(4281,-4616,-30)`, yaw -82 | ON line 498; line 499: `(4346,-4852,-27)`, yaw -82 | OFF line 500; lines 501 and 504: `(4346,-4852,-27)`, yaw 179 |
| Port | line 9167: `(4283,-4612,-30)`, yaw -82 | ON line 9307; line 9373: `(4346,-4852,-27)`, yaw -82 | OFF line 9468; lines 9814 and 10129: `(4346,-4852,-27)`, yaw 179 |

Port `viewpos` is registered at `src/cgame/cg_consolecmds.c:459`; its handler at `:89` prints integer-truncated rendered camera/eye coordinates and yaw without a cheat/developer gate. Posture, bob, lean and camera mode can affect these values. The observed displacement plus OFF readbacks supports this bounded actuator result. Equal final integers do not establish original/port numeric parity, equal speed, timing or identical player state. `setviewpos` was not used.

The objectives-sheet toggle uses `set`/`vstr` and normal `+scores`/`-scores`, separate from movement. Port source anchors are `src/qcommon/cmd.c:277`, `src/qcommon/cvar.c:547` and `src/cgame/cg_consolecmds.c:96`. Four private captures are pinned in [private-checkpoints.json](private-checkpoints.json); screenshots, full logs, binaries and commercial resources are not exported. The fresh E0064 runs did not complete the first five-sign objective. E0063's independently accepted objective-1 completion remains historical evidence and is not a claim about these fresh runs.

Both games ended by owned supervisor request, exit 1 / `owned_termination`, and were reaped. This is not a natural crash or natural clean exit. Original/runtime/Steam/Mesa immutable-input gates passed, including the copied test CFG.

| Case | Whole-process wall seconds | Whole-process CPU seconds |
|---|---:|---:|
| Original | 289.6576478 | 589.984375 |
| Port | 450.2458096 | 657.234375 |

These are different functional workloads including menus, loading, rendering, gameplay and operator waits. They are not an A/B benchmark or a GAME performance result. Physical key hold, focus-loss auto-release, keyboard scan repair, full Training, remaining objectives, original/port parity and audio equivalence are not accepted here.

[provenance.json](provenance.json) distinguishes the actual client launcher snapshot [window-capture-trial-run.py](window-capture-trial-run.py), SHA-256 `68b3c818715d04bd92d59ebe4277879cc59810acd6ca5007826c14ccd6aa64d7`, from the final published client tool, SHA-256 `17feb3f4ab7817d2faae253ef1c1e42d2461a9064d514fdfc0d692a2a71bc6d5`. After the live run, the final tool added a fail-closed capability guard against an older server helper silently omitting requested controls. Its final opt-in plan and legacy-runtime refusal were tested without another game launch. Default/legacy planning, exact boolean opt-in, nonboolean refusal, profile/engine pins and Python syntax checks are recorded; they do not imply another live run of the final guard revision.

Reproduce only under the existing session/mutex discipline, fresh private output directories and an owned bounded local RDP session. Authentication remains secure stdin-only; no credentials belong in these commands. On this VPS, the original uses the accepted app-local Mesa package/year 2005 and child-only Steam discovery. In the server repository:

```powershell
python -B tools/automation/native_campaign_runtime.py --go --case original --experiment E0064 --menu --test-mouse-controls --steam-dir "C:/Program Files (x86)/Steam" --mesa-manifest build/native-campaign-runtime/dependencies/mesa-26.3.1-msvc/mesa-wgl-x86-manifest.json --mesa-extension-max-year 2005 --out build/native-campaign-runtime/NEW-private-original --seconds 600
```

In `CODPORT-SP-window-capture-test` at tool commit `fc7206c69a0694e855167e518284b4e2a462c634`, using its existing candidate manifest:

```powershell
python -B tools/automation/window_capture_trial.py --go --server-repo C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime --manifest build/native-campaign-runtime/window-capture-candidate/manifest.json --test-mouse-controls --out C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime/build/native-campaign-runtime/NEW-private-port --seconds 800
```

The client tool deliberately retains legacy launcher experiment `E0060`; enclosing evidence is E0064. Reach normal Training through fresh observed menu/diary controls, record a middle-button baseline, issue wheel ON, obtain a fresh moved sample, issue wheel OFF, turn toward observed open space and obtain two fresh stable samples. Adapt gestures to the actual camera/window. Use the right-button toggle for observed objectives on/off. Send OFF before any focus change; terminate the owned child if control fails. Do not execute legacy `training_player.cfg` or force player/objective state.

The separate native local RDP client self-exited 0 after wall 1500.6588815 s, with no outer timeout. The owned job was closed and child reaped. Three precredential checks were disconnected; a later independent query returned session 2 / state 4. No user-session logoff or system policy change occurred. [rdp-cleanup.json](rdp-cleanup.json) preserves the final metadata and private-report pin; its legacy E0057 label and target_session_verified=false are retained, not upgraded into a new target-token or raw capture claim.
