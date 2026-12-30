# User test build — 2026-12-10 / fa1c2ac

Requested full test build for DroidDeck/Proton; the user explicitly chose extraction directly into a separate original-game copy and minimal Steam arguments. This is administrative delivery of accepted source, not a new development iteration. Technical iteration0288/E0290, cadence and the next parser/output-order task remain unchanged.

Source `fa1c2ac815dfe254e072a6ad8cc130b5ace64155`, src `8d4fbe69f7bdd68705ace41a48a6b234d6522be0`. [Manifest](manifest.json), [validation](validation-summary.json). Archive `CODPORT-SP-fa1c2ac-Proton-Windows-x86.zip`, 5269857B, SHA256 `a67da0a18461e384336f89dc4486b11cd9b9a9dc7de27d1249593ab3d5ab1ad2`.

Fresh standard MSVC x86 ENGINE/GAME/CGAME/UI and dependencies build PASS,153.482s wall.299 actual source-dependency records:62ENGINE/60GAME/33CGAME/10UI plus134library. Existing warnings recorded, no C4013. Actual DLL load/exports and GAME77/CGAME59 query checks PASS with player1544/usercmd40; four wrong sizes refuse and no syscall/GAME initialization/audio device is executed. Existing VM/Session regression results are reused because their source dependencies are unchanged. Whole GAME is not ASan; the game was not run for this delivery.

A preliminary validation wrongly required the new GAME hash to equal E0279 despite fresh linker timestamps. Exact file comparison located only four changed bytes within COFF and debug timestamps. Masking only those timestamp fields in memory makes the full files equal; distributed bytes are untouched. The initial mistaken export-directory attribution was corrected to the actual PE debug directory before acceptance. No source or production binary was modified to pass this check.

All five runtime files are at ZIP root: WolfSP.exe/qagamex86.dll/cgamex86.dll/uix86.dll/soft_oal.dll. Extract into the user's separate game copy, replace the whole test module set, select WolfSP.exe directly and use that game directory as working directory. CoDSP.exe remains retail and does not launch this port. No CFG, BAT, PowerShell, Mesa, original binaries or commercial resources included. OpenAL Soft1.25.2 and complete existing notices/source links retained. Download is exact-file-only, bounded72h; full GET hash and unknown-path404 checked from the VPS public IP. Private endpoint stays out of Git.

Steam launch options:

```text
+set logfile 2 +set g_cod1FrameProfile 1
```

No filesystem/profile or mission switches. Normal native admission is automatic with default legacy settings. An old wolfconfig.cfg containing diagnostic g_cod1Gsc* selections must be preserved aside for a clean test; no original CFG is edited or shipped.

User acceptance, stop at first reproducible failure:

1. New-game/menu/Training startup, DLL/protocol identity and a fresh main/console.log.
2. Instructor opening dialogue/face animation and progression beyond the old roughly3800ms scripted command boundary; E0185 real ScriptedInvoke/ScriptedMutate correction is retained.
3. Natural task progression through movement/stance/weapons/targets/carbine/grenades; confirm objective completion and subsequent waits/events, not only visible geometry.
4. Actor/dialogue/animation continuity across events. Do not retry an unchanged failure repeatedly.
5. If reachable, complete Training and observe natural transition and scene start in us_intro; manual map loading is not transition acceptance.

Request the entire new main/console.log before another launch overwrites it, last successful step, reproduction/video and device/DroidDeck/Proton/input versions. A later OPT_FRAME failed0 does not erase an earlier VM error. No full Training, save/restore, campaign or performance claim. Full native audio and frozen FS/server-owner/vehicle/late-session proposals are not integrated. E0290 damage/trigger separation is source evidence, with no corresponding production correction yet. Prior userE0185 archives and all frozen artifacts remain intact.
