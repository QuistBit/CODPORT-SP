# E0057 /iteration0055 — real local RDP desktop/audio acceptance

Parent `ff61968d7a2cdc2373afe2d913ca559603ba9dd0`; src `0fe962e5eb7495f8727f177ddc42b0a228895658` unchanged. [Plan](acceptance-plan.json), [decision](runtime-result.json), [job proof](owned-job-validation.json).

## Accepted scope

The user authorized authenticated local RDP and agreed not to connect concurrently. Ordinary loopback reused actual session2; no child session, new account, global policy change or parent logoff. Actual owned socket127→127, native fixture PID10396/creation134408651318073335/image/session2/foreground/fullcoverage bind in [receipt](neutral-target-binding.json). Sky WindowsGraphicsCapture displayed counters19 and31, then AltF4 closed ownfixture/exit0. No commercial screenshots published. The client decoder is enabled but gated BMP export produced zero files: **UNVERIFIED**, not accepted by implication from Sky. Add metadata-only refusal counters only if that export is needed; do not disable its guard to obtain arbitrary desktop frames.

Real [active PCM](during-loopback-002-audio.json) used CABLE2outputs/1input with44100Hz16bitstereo open/prepare/write/completion/unprepare/close0. [After disconnect](after-loopback-audio.json) and [late repeat](after-loopback-audio-late.json) stayed WTS4 with CABLE/PCM PASS, while [before](before-loopback-audio.json) was0outputs/open2. No reboot/service restart. A physical listening or recording-loopback check was not done.

Original CoDSP showed actual main menu1.3 in that local session; llvmpipe4.6/Mesa26.3.1/year2005 and Miles init PASS. Single quickNewGame click only moved the cursor; no transition or input-replay acceptance. No Training started. Owned game deadline60s, loopback internal180s, all children reaped. RDP post-exit report briefly sampled WTS0 before asynchronous disconnect; subsequent actual probes confirm WTS4. Client was not deployed as a resident keeper. Game source/16PK3/Steam/Mesa/private copies unchanged. No production rebuild needed; exact prior E0050 modules retained.

## Client provenance and rejected preparation

[Official3.34.1 source receipt](source-receipt.json), [build1](client-build-manifest.json), [build2](client-build-bootstrap2-manifest.json), [loader](loader-check-bootstrap2.json), [patch](probe.patch)/[receipt](probe-patch-receipt.json). Actual executable candidate2 SHA`65f7f6ee00fd7bd2586d62ebef76c58a068512e705b10859a939269a68a8d904`, AMD64 Release/MD; adjacent exact OpenSSL crypto/SSL DLLs, no zlib runtime import. Apache-licensed upstream source/binaries stay private; published patch/tooling only. GPG signature was not locally validated; published archive SHA matched.

Vcpkg first long-path compiler probe failed; existing8.3 alias/private short build paths resolved it. Unneeded camera channel configuration refused on Windows and was disabled, no fake provider installed. Initial MT/MD mismatch rejected before runtime, corrected toMD. A byte-identical CMake write later caused needless regeneration: preparer now skips unchanged writes. Obsolete owned build trees stopped only after identity checks; receipts retained. Candidate2 direct Sample link validated complete same-source/MD COFF archives, unchanged hashes across link; no retroactively claimed candidate1 static-archive digest equality. No production Game/renderer feature or actor checks disabled.

[First runtime](loopback-001.json) exit0x20005 happened before TCP/TLS/server auth: Windows Sample lacked Winsock startup. Upstream Windows client has it; [native probe](winsock-probe-result.json)/[source](winsock-probe.cpp) returned10093 beforestartup,0 afterchecked2.2 startup,0cleanup and10093 aftercleanup. Candidate2 adds paired Windows bootstrap/cleanup; password/TLS/NLA unchanged. [Second runtime](loopback-002.json) exited0 after181.6396s, real loopback accepted. No password guessing/retry variants.

## Credential and lifecycle boundary

[native_rdp_probe.py](../../../../../tools/automation/native_rdp_probe.py) receives credential only by stdin pipe; it is never in argv/env/profile/project/log publication. Child stdout/stderr are held in memory and exact UTF8/UTF16 secret redacted before persistence; actual run needed0redactions. Do not echo, fingerprint, put in command examples or save real credentials. Fresh private config, certificate allowlist/defaultvalidation plus NLA retained; no cert-ignore. The ordinary trial samples WTSDisconnected before reading stdin, before spawn and immediately before credential write. This is not an atomic interlock with an external connection arriving afterward.

[native_owned_job.py](../../../../../tools/automation/native_owned_job.py) creates anonymous noninheritable KILL_ON_JOB_CLOSE, assigns actual Popen handle and verifies membership before releasing the exact pinned client's stdin-before-connect barrier. Windows SDK layout64/48/144 and offsets16/64/112 validated; [8 actual OS/author-fixture cases](owned-job-validation.json)/[runner](job-validation.py)/[SDK source](job-layout.cpp) cover abrupt supervisor exit+descendants, normal close, unrelated control, timeout/drain, synthetic redaction, setup/assign/active-user refusals. No actual RDP or real credential in those fixtures. The helper is not a general CREATE_SUSPENDED GAME admission; default campaign-launcher process-tree integration remains NCR-014. Job closure affects owned clients, not independent server-session logoff.

[native_desktop_fixture.cpp](../../../../../tools/automation/native_desktop_fixture.cpp) is an authored neutral OS witness, not a simplified GAME. Borderless/topmost fullvirtualscreen, physical DPI, atomic metadata/PID/creation/session, real20s lifecycle and refusal of existing output validated. Four marker corners guard optional decoded export; actual Sky capture independently established visible changing content.

## Reproduction

Use the automation mutex, a disconnected supervisor session and fresh private output. Build prerequisites are pinned in manifests; [vcpkg manifest](vcpkg.json), [source preparer](prepare-probe.py) and [actual configure options](configure-build-probe.ps1). Private toolchain uses VS18.12/SDK26100, CMake/Ninja and Vcpkg/OpenSSL sources. Preserve source/patch hashes; never publish game resources or dependency binaries with real credentials.

Create a private JSON profile with only `client` absolute path, `client_sha256`, local `domain`, `certificate_sha256` from actual RDP listener, optional `dll_dirs`. Supply the password from an authorized in-memory caller through a pipe directly to the wrapper stdin, never through an argument, literal shell command, environment or file.

```text
python tools/automation/native_rdp_probe.py --profile PRIVATE-profile.json --out build/native-campaign-runtime/NEW-private-rdp
```

The wrapper sets private config/frame directories; capture-approved must initially not exist. Only create that gate after matching the fresh ownfixture process/creation/image/session/fullcoverage/foreground. Gate+actual corner pixels are both required. Close gate before closing fixture. Current sample internalpostconnect180s and supervisor225s bound this test; do not treat it as a long-mission keeper.

With a real usable endpoint and capture-ready local session, actual original command:

```powershell
python tools/automation/native_campaign_runtime.py --go --experiment E0057 --case original --steam-dir 'C:\Program Files (x86)\Steam' --mesa-manifest build/native-campaign-runtime/dependencies/mesa-26.3.1-msvc/mesa-wgl-x86-manifest.json --mesa-extension-max-year 2005 --menu --seconds 60 --out build/native-campaign-runtime/NEW-private-original
```

Next NCR-011: establish mouse/key delivery and hold duration with a fresh ownfixture, then one bounded original/port menu comparison. Preserve all guards; do not repeat quick clicks blindly or claim Training readiness. Extend session deadline explicitly and finitely for longer game runs. The raw decoder exporter is optional while actual Sky works and should not block input investigation. Automation stays ACTIVE/30min.

Primary sources: [FreeRDP release](https://github.com/FreeRDP/FreeRDP/releases/tag/3.34.1), [Windows client startup](https://github.com/FreeRDP/FreeRDP/blob/3.34.1/client/Windows/wf_client.c), [Sample](https://github.com/FreeRDP/FreeRDP/blob/3.34.1/client/Sample/tf_freerdp.c), [Microsoft loopback test](https://learn.microsoft.com/en-us/troubleshoot/windows-server/remote/remote-desktop-cannot-connect-remote-computer), [Job limits](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_extended_limit_information).
