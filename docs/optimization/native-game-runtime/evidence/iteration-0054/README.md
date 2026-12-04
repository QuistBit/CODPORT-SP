# E0056 / iteration0054 — virtual audio and desktop/session boundary

Parent `5a16b28119dd60401f6777ef13332199182f8a7c`; production src `0fe962e5eb7495f8727f177ddc42b0a228895658` unchanged. [Predeclared audio plan](acceptance-plan.json), [decision and runtime receipt](runtime-result.json).

## Accepted and refused scope

The user explicitly authorized a virtual audio output. Official VB-CABLE Pack46 was downloaded/extracted privately with ZIP path checks; archive1324680B/SHA256`bc44e8974191a5a2427d6c979e2dab08dbb09925f3f435dfa2f0ba3e45b6eb90`. Signed vendor installer invoked `-i -h` as in Parsec's own preparation source; exit0. [Manifest](install-manifest.json) pins setup/SYS/catalog/INF, valid Signatures and start/exit. [PnP/local endpoint audit](driver-after.json) confirms driver3.5.2.0/oem4.inf/Microsoft Hardware signer, Started and CABLE Input/In16ch endpoints active. No reboot, service restart, security change, global OpenGL replacement or sound bypass. Vendor recommends reboot; whether it would affect this specific session failure is UNVERIFIED. VB-CABLE donationware is installed for evaluation, not bundled or republished; no purchase performed.

[Before install](audio-before.json) already had Remote Audio due user RDP reconnection. [After install](audio-after.json) still shows Remote Audio. The final [active probe](audio-current.json) records WTS0 and actual PCM completion. Do not attribute this to CABLE. The [authored probe](audio-probe.py) opens real WinMM and writes100ms of low-level authored440Hz PCM/stereo44100/16, bounded5s; unprepare/close results checked. After user explicitly disconnected, [WTS4 probe](audio-disconnected.json) had0 outputs and waveOutOpen2. Local device installation PASS, persistent playback in this disconnected session FAIL. Existing driver is retained, no repeated reinstall or assumed reboot fix.

One NONDEBUG original run with exact previous Steam/Mesa/year2005 profile actually reached main menu/version1.3 (visible NewGame/LoadGame/Multiplayer/Options/Credits/Quit), Miles initialization succeeded using44kHz16bitstereo/MilesFast2D. This accepted startup used Remote Audio. Capture after user disconnect failed `IGraphicsCaptureItemInterop.CreateForMonitor 0x80070057`. No input injected or mission started. Owned240s deadline terminated/reaped; exit1 is watchdog termination, NOT a natural game crash. Original16PK3/files/runtimecopies/Steam/Mesa unchanged, report hash in receipt. Commercial screenshot/logs/configs/binaries remain private. All production code and accepted server optimizations unchanged; four-module E0050 build retained, no duplicate build needed.

## Desktop alternatives and exact next step

User asked about virtual desktop and local self-RDP. [Signed VDD26.12.3 preflight](virtual-display-preflight.json): official private driver-only ZIP189381B, valid SignPath Foundation CAT/DLL, INF26.12.3.103. NOT installed; Server2025/CPU-DWM/disconnected-RDP capture not accepted. Win+Tab desktops do not supply a monitor. A monitor does not automatically make session2 active.

[Loopback preflight](loopback-rdp-preflight.json): TermService Running,127.0.0.1:3389 TCP PASS, no authentication or new session. [Single-session setting](rdp-policy-observation.json) is1, unchanged. Ordinary same-user mstsc can reconnect the existing session; do not claim independent framebuffer or persistent audio from a listening port.

[Child-session preflight](child-session-preflight.json): API query succeeded; feature disabled; no child/error1168. Windows documents special current-user automatic-logon loopback Child Sessions. FreeRDP3.33.0 implements Windows `/connect-child-session`, enabling the feature if absent; this is a real state mutation and requires prestate/owned cleanup. Its headless sample sets DeactivateClientDecoding=TRUE: unmodified sample cannot supply accepted screenshot pixels.

Next NCR-016B: bounded real child-session feasibility, with neutral app first, actual decoded framebuffer/real input transport, and real WinMM inside child (`audio-mode:server` candidate, not no-sound). Record parent/child IDs, original feature state, existing child ownership, finite deadline and owned-only cleanup; preserve unknown sessions. Verify while parent disconnected. No new account, password collection, disabled NLA/signature enforcement, single-session policy mutation or logoff of the user's session is needed for preparation. Actual child creation and independence remain UNVERIFIED. If client acquisition/decoded-frame API blocks, retain result and continue independent NCR-014 default process-tree lifecycle, then P1/D3. Do not repeat audio-fatal retail startup without a new usable endpoint/session.

## Reproduction

Under the automation mutex, probe in the actual target session (default mapper or an explicitly enumerated index):

```powershell
python docs/optimization/native-game-runtime/evidence/iteration-0054/audio-probe.py
python docs/optimization/native-game-runtime/evidence/iteration-0054/audio-probe.py --device-index 0
```

Only with a real usable endpoint, fresh private output and a capture-ready desktop:

```powershell
python tools/automation/native_campaign_runtime.py --go --experiment E0056 --case original --steam-dir 'C:\Program Files (x86)\Steam' --mesa-manifest build/native-campaign-runtime/dependencies/mesa-26.3.1-msvc/mesa-wgl-x86-manifest.json --mesa-extension-max-year 2005 --menu --seconds 240 --out build/native-campaign-runtime/NEW-private-audio-menu
```

## Primary sources

- [VB-CABLE official package/install](https://vb-audio.com/Cable/index.htm), [manual](https://vb-audio.com/Cable/VBCABLE_ReferenceManual.pdf), [evaluation/licensing](https://vb-audio.com/Services/licensing.htm).
- [Parsec's own installer invocation](https://github.com/parsec-cloud/Parsec-Cloud-Preparation-Tool/blob/master/PostInstall/PostInstall.ps1). No Parsec installation/account/subscription.
- [VDD release26.12.3](https://github.com/VirtualDrivers/Virtual-Display-Driver/releases/tag/26.12.3), [installation](https://github.com/VirtualDrivers/Virtual-Display-Driver/wiki/Installation), [Microsoft IDD](https://learn.microsoft.com/en-us/windows-hardware/drivers/display/indirect-display-driver-model-overview).
- [Microsoft Server localhost test](https://learn.microsoft.com/en-us/troubleshoot/windows-server/remote/remote-desktop-cannot-connect-remote-computer), [nested RDP limitations](https://learn.microsoft.com/en-us/troubleshoot/windows-server/remote/run-remote-desktop-connection-session), [audio placement](https://learn.microsoft.com/en-gb/windows-app/device-audio-folder-redirection-teams?tabs=windows).
- [Windows Child Sessions](https://learn.microsoft.com/en-us/windows/win32/termserv/child-sessions), [enable API](https://learn.microsoft.com/en-us/windows/win32/api/wtsapi32/nf-wtsapi32-wtsenablechildsessions), [FreeRDP child transport](https://github.com/FreeRDP/FreeRDP/blob/3.33.0/libfreerdp/core/childsession.c), [headless sample](https://github.com/FreeRDP/FreeRDP/blob/3.33.0/client/Sample/tf_freerdp.c).
