# E0201 / iteration0199 — canonical console.log owner and consumers

Active own-branch change, independent of OFF sound. Parent `b91409d36f2f756d9a81b9c65ebe78ff835c514a`; active src `cd156ae241e7cce6eb1bc0c781e7142f09023179` → `beb8a914cb22ab2341a21bbf5a1c4132e79005bc`, tools `280f4e92cb56e807a916da9bd956340dfaf78284`. GAME source tree `ab9ae8afa23e0828d6963406ff074b359022ed15` is unchanged, last GAME code34f3d38/user E0185 archive retained. OFF sound src7e9f97f/full853bedaf stays unchanged and unmerged.

The real ENGINE log owner now opens console.log and reports that filename on failure. Supported live probes/readers prefer console.log and retain read-only legacy rtcwconsole.log fallback, including cursor reset when a polling reader changes files. Existing buffering/async/flush/redirect/error/FS policies are retained.

## Implementation and original evidence

Only production file `src/qcommon/common.c` changes: two filename literals and related obsolete comments. Its real `Com_Printf` FS_FOpenFileWrite consumer and failure output use console.log. Source comparison proves the rest of the full file/policy remains identical. No file-handle/binary/module ABI, flags, FS base/home/search policy, log buffering/async mode, renderer/client clocks or GSC behavior changes.

Pinned original ENGINE uses string console.log at0x556c38 in the actual log owner: print wrapper42e300→42e180, name reference42e278/open consumer42e27f→422270, stored handle89fc80, logfile>1boundary42e2a9 and write42e2ec→4230e0. [Derived provenance](ORIGINAL_CONSOLE_OWNER.json). This is actual static consumer evidence, not string existence alone; full original append/verbosity/output/FS policy is not newly accepted.

Ten tool files (including one shared resolver) migrate current supported probes, actor capture/report/silent-frame readers and CLI help. Fresh owned profiles use console.log; legacy-only historical outputs remain readable. Canonical wins when both exist, with no deletion/rename/writes by the resolver. Polling probes resolve again; the tail reader resets byte offset and partial line on a file change. Existing historical evidence and user logs are not rewritten.

## Verification

Actual common print/write/flush/publish/redirect and real q_shared bodies compile/run plain+hostASan with real owned files and authored platform/FS handle/async boundaries. Nine groups cover disabled logging, FS readiness, open recursion, async dispatch parameter, mode2 visibility, mode1 frame publication, error flush, failed-open retry/new failure name, dedicated console, redirect and bounded long text. Nine legacy sentinel files remain unchanged. Actual helper/path tests cover absent/legacy/canonical/both; actual report/silent-frame first-reader AST and actual capture polling block verify partial-line carry, late legacy appearance and canonical switch/cursor reset. All10changed Python files py_compile successfully. Initial fixture profile-directory mismatch was corrected before accepted runs; no production workaround.

Fresh ordinary active-source four-module build/165dependency records/link/exports PASS; exact modified common.c input snapshot matches current source. Modified ENGINE has zeroC4013. **Two pre-existing CG warnings remain**: CGTA2_Detached and C1AGT49_SiblingPaths implicit declarations. Their source inputs are unchanged, source diff is only common.c and no CG compile includes it. They are explicitly recorded, not suppressed or claimed fixed; full CG ABI/game acceptance is pending. No source/header/module ABI change was made by the filename patch.

[Summary/commands/source and module hashes](validation-summary.json), [plain](plain-receipt.json), [ASan](asan-receipt.json). Actual game not launched — component I/O checks suffice for this mechanism. Full Training input blocker unchanged, no device/RDP retry or speed claim. Module build supervisor CPU is not aggregate compiler-child CPU.

## Separate integration patches and reproduction

[Active owner-only patch](proposed-canonical-console-owner.patch) replays exactly to the new source; [owner and tools](canonical-console-owner-and-tools.patch) replays to the full code/tool tree. Direct application of the active LF-context patch to frozen OFF sound fails due CRLF context; normalized logger bodies match. [CRLF-preserving frozen-sound review variant](proposed-console-owner-for-frozen-sound.patch) passes a cached application check only. No sound branch/worktree/composition was changed, combined runtime was not built/accepted, and neither branch was merged/rebased. This variant is preparation for a deliberate integration stage.

```text
python docs/optimization/native-game-runtime/evidence/iteration-0199/run_console_owner.py --root REPOSITORY --build-dir BUILD/console
python docs/optimization/native-game-runtime/evidence/iteration-0199/run_console_owner.py --root REPOSITORY --build-dir BUILD/console-asan --asan
python tools/build_windows.py --output BUILD/active/windows-x86
```

Use x86 MSVC developer environment and fresh build directories. Runtime setting remains `+set logfile 2` (or existing mode1/frame-publish behavior), with existing fs_homepath/profile. No PowerShell/BAT requirement was added for Proton. New ENGINE writes `<writable game directory>/console.log`; previously delivered old ENGINE may still write rtcwconsole.log and remains supported by readers. No user archive/release was replaced for this small filename change; original commercial files and credentials were not published.

## Next concrete step

P9M0: close the two pre-existing active CG implicit-declaration boundaries before native module naming/loader work. Actual ordinary active build emits C4013 for CGTA2_Detached at src/cgame/cg_cod1_turret_actor.inc:55 and C1AGT49_SiblingPaths at src/qcommon/cod1_actor_knob_all14.h:17; these inputs were unchanged by P9C1 and CG never includes changed common.c. Locate actual producer definitions, linked symbols, argument/return types and consumers; distinguish missing visibility from ABI or missing implementation. Prepare a separately reviewable typed producer/declaration/consumer patch from active source, preserving behavior, pinned snapshots and all actor/owner/reentry guards. No guessed int return, no stubs/suppression, no automatic OFF sound or Steam Deck branch merge. Implement a bounded proven declaration/consumer closure if sufficient evidence, compile affected real modules/consumers and meaningful component/ABI checks; record remaining blockers rather than claiming whole CG/game acceptance. Active console.log/tool compatibility and all GAME optimizations stay. P9M1 original CoDSP/gamex86 DLL loader/export/name contracts follow after this boundary is qualified; never just rename binaries.
