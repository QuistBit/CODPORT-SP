# E0058 /iteration0056 — actual input message boundary

Parent2052fcdc24d9f3d55105cf6489ef866c43c01446; production src0fe962e5eb7495f8727f177ddc42b0a228895658 unchanged. [Plan](acceptance-plan.json), [decision](runtime-result.json), [source-only port audit](port-input-path.md).

## Accepted diagnostic

[Native fixture](../../../../../tools/automation/native_desktop_fixture.cpp) now records only own LButton/F8 and focus/active numeric events, max128; QPC relativeus, rawwParam/lParam, scan/extended/repeat bits, client/cursor coords and foreground-only high-bit held state. No global hook, arbitrary keyboard text, auth data or unknown-window capture. Redraw/deadline1s and polling16ms are separate. [Schema](input-schema.json), [native /W4/O2 compile/lifecycle/refusal proof](fixture-validation.json). First private sharing-error reader attempt retained; only reader retry changed, not accepted source. No game emulation.

[PID/creation/image/session binding](target-binding.json); actual Sky snapshots show ownfixture PID17296/session2/counters16,29,43,105. [Before](input-before.json), [click](input-after-click.json), [F8](input-after-F8.json), [closed](input-final.json). Actual WM down/up timestamps differ48831us for click,14808us for F8. Correctmouse mask1→0/client100,150 andqueued/async1→0; F8VK119 butscan0 on both, rawlParam1/0xC0000001 andstate2→0. All four events foreground/focus/active true. No polltransition observed, which is not absence-of-hold proof. AltF4 closed normally at119875ms before120000 deadline.

Current port MapKey reads bits16–23 of lParam; tableindex0 is0. Thus these measured F8 messages cannot represent K_F8 through this translator. This is not a retail trace, and it does not justify changing production key semantics to accommodate malformed harness input. Sky click held Windows state across real messages; a blanket missing-mouse-event/minimum-hold explanation is not established.

## Menu experiment and limits

First port trial (90s) expired before planned center action; getstate/foreground failure from a destroyed window is NOT input refusal. Repeated with a fresh180s process based on that new deadline evidence. OpenGL init recreated HWND; old-handle geometry probe correctly refused owner mismatch, then fresh Sky selection bound actual HWND233769768/PID16980/creation134408671242769989. [Read-only native query](read-owned-pointer-geometry.py) validates launcher owner before reading any geometry; it sends no input.

[Before](port-geometry-before.json)/[after](port-geometry-after.json): foreground, outer0,0,656,519, client640x480/origin8,31; physicalcursor328,259 equals port's clamped center. Actual WGC snapshot642x512 differs from outer dimensions. One Sky screenshot-coordinate321,259 click moved visible pointer/no menu transition. The actuator's exact screen/client point at button-down and actual engine UI focus/cursor/action were not observed: **simple center adapter not accepted**, precise zero-delta hypothesis remains unproven, not to be repeated without new mapping/state evidence.

Source re-audit found no separate CoD frontend bypass: original CoD resources feed parsed main/classic UI. The actual loadedportuix86.dll absolute path/hash5f3086e16ea0f8ce9372a0245938ade1e57ad79f55bda010e12ea448c8365b22 matches the pinned E0050 module. A different UI DLL is not supported by this run. Cursor imagery or a tool return cannot establish SE_KEY/KEYCATCH_UI/focused item/action execution.

[Runtime receipt](runtime-result.json) has exact2menu metrics/identities/GL/module hashes and private raw report hashes. All production/original16PK3/runtime/Mesa inputs unchanged; game code not recompiled. All3 localRDP clients and2port processes completed finite owned deadlines/reap. Component RDP report legacyexperiment labelE0057 is retained as emitted by the unchanged reusable tool; these runs' private paths/parent/outerE0058 receipt disambiguate them. Secret onlystdin, NLA/cert/job/active-user guards unchanged; no secret/commercial screenshots published. No new retail run, Training/fullcampaign/inputreplay/GAME speed acceptance.

## Reproduction and next step

Build native x64 fixture as E0057 with `/std:c++17 /EHsc /W4 /O2 /DUNICODE /D_UNICODE`, user32/gdi32/shell32, GUI subsystem. Supply fresh absolute metadata output; existing output is refused:

```text
native_desktop_fixture.exe --seconds 120 --out ABSOLUTE-private-input.json
```

Use the already pinned65f7f6ee… localRDP client with unchanged stdin-only wrapper and fresh private output under mutex. Never put credentials in command examples/argv/env/project/logs. Refuse an active external user. Select actual fresh returned fixture in Sky, capture, one click100,150 + immediate capture, F8 + immediate capture, inspect actual JSON, then AltF4. Never interpret fixture receipts as game equivalence.

Port menu command (freshprivateout, exactE0050modules/Mesa/year2005):

```powershell
python tools/automation/native_campaign_runtime.py --go --experiment E0058 --case port --mesa-manifest build/native-campaign-runtime/dependencies/mesa-26.3.1-msvc/mesa-wgl-x86-manifest.json --mesa-extension-max-year 2005 --menu --seconds 180 --out build/native-campaign-runtime/NEW-private-port
```

Next: inspect available E0050 PDB/map symbols/existing developer diagnostics and observe own live `cls.keyCatchers`, `SE_KEY/K_MOUSE1`, `uiInfo.uiDC.cursorx/y`, focused menu/item/action. If source diagnostics are required, use a separately based own client worktree/patch, no automatic integration. Establish scan-code-preserving test input separately; do not introduce a production VK workaround or repeat centerclick without fresh state/mapping evidence. RawRDPBMP exporter remains optional/unverified and was not enabled here. Automation ACTIVE30min.

Primary Windows references: [WM_KEYDOWN](https://learn.microsoft.com/en-us/windows/win32/inputdev/wm-keydown), [WM_LBUTTONDOWN](https://learn.microsoft.com/en-us/windows/win32/inputdev/wm-lbuttondown), [GetAsyncKeyState](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-getasynckeystate). lParam's scan bits and mouse client coords are distinct from VK and screen geometry. Only high held-state bits are used; a missed16ms poll is not a reliable history of every edge.
