# E0213 / iteration0211 — connected Windows/common startup owner

Parent `ad64b3410a4c2d200c7651142ac6fe64e1e0e924`. Active src `79991b77caad96c7e8fee48d73e122eca62f3bef` / tools `1c3ae2d052ae519de08b765f8184485b6f5f9d46` unchanged. New review candidate full `0814942f3eb3123d2328e43bc4ff0b9992f3eece` / src `fdade690f656eafcb17998466dfa11084e643f92`. Implemented a connected Windows/common startup owner in the isolated configuration proposal: WinMain calls the hidden PID-marker controller before Com_Init, YES sets a private common persistent latch, Com_SafeMode uses it only after scanning/consuming command-line requests, and Sys_Quit performs paired owned cleanup. Actual module-basename matching and handle cleanup are implemented; no guessed Cvar or unused setter.

## Production implementation, isolated from active code

The private header cod1_startup_safe_mode.h declares Com_SetStartupSafeMode. Common owns the BSS latch; Windows recovery YES sets it before common initialization. Actual Com_SafeMode still consumes only the first safe/cvar_restart line and never sets the latch from those requests. With no matching command it now returns the persistent latch. E0211 selected-config/autoexec/safemode ordering and the distinct FS-restart gate remain intact.

The Windows private include owns executable-derived `__basename`, hidden relative-CWD four-byte PID marker, native read/create flags, read/short-read behavior, live-other-process refusal, YES/NO/CANCEL/other results, fatal write/short-write failure, and closing handles. The actual module matcher opens with original0x1f0fff access, closes that handle, snapshots modules with flag8, compares their names case-insensitively with the executable basename and closes the snapshot. The current native module matcher remains an authored boundary in original instruction execution; the candidate's actual complete C matcher executes with recorded WinAPI leaves.

Real WinMain calls the owner after the pre-existing hPrevInstance guard and before Com_Init. Leading case-sensitive allowdupe+following<=space bypasses marker acquisition. Real Sys_Quit calls cleanup after console destruction and before exit. Existing Sys_Error's user-quit→Com_Quit_f→Sys_Quit path is unchanged, so there is no eager error-entry deletion. The frame loop, client clocks/input/prediction/camera/renderer and DLL interfaces are unchanged. [Caller/source binding](CALLER_BINDING.json).

Three boundaries are explicit, not claims of complete original Windows equivalence:

- Cleanup requires successful acquisition and clears its ownership bit before DeleteFileA. allowdupe/unacquired paths do not delete an unknown marker. Original initial marker contents on the bypass path remain unqualified; captured post-init contents are not substituted for them.
- GetModuleFileName failure refuses safely instead of relying on undefined original stack contents. Provider buffers are initialized and handles close on failure.
- Early dialogs use authored English text. Original pre-VFS localization and low-memory-refusal cleanup remain unpaired, as does recommendation/configure.cfg startup. No original resources were changed or copied.

These are declared guard extensions/integration limits. They do not make safe command-line tokens permanent and do not bypass native marker/controller checks. The proposal is not activated or combined with server owner/OFF sound.

## Verification

29groups/config plain+hostASan PASS. E0212 actual native controller runs against recording OS/dialog/localization/other-process leaves; the **actual candidate C** controller then runs on the same inputs and must match result, ordered events, counters and latch. Actual native/candidate basename outputs match five paths. Additional actual C cases cover allowdupe, owned cleanup exactly once, filename failure, first/later/no matching modules, snapshot/enumeration failure and real common first-match-vs-persistent latch behavior. Native16conditional instructions remain unchanged. The original process matcher is not executed, and the original instructions are not ASan-instrumented; candidate C and authored observers are.

Real affected ENGINE common.c and win_main.c compiled/linked with selected profiles and actual new-header/include dependencies:2freshTUs,60qualified reused objects,3DLLs reused. Zero C4013. The pre-existing GetVersionExA C4996 deprecation in unchanged Sys_Init remains explicit and unsuppressed; component fixtures are /W4 /WX clean. A build-driver group-count typo and authored fixture shadow warning were corrected. A redundant return after exit triggered component unreachable-code warning and was removed; final Windows TU/include was rebuilt and relinked afterwards. Accepted receipts are bridge-v3.

Unchanged config writer/FS leaf, parser/tokenizer/override bodies, E0185 GAME, native server owner and OFF sound are reused. The old Com_SafeMode fallback is superseded and tested here; this does not reuse an old false-latch result as proof of the new true-latch path. No actual marker/dialog/process enumeration, game run, full startup/profile/ABI, speed or campaign acceptance.

Reproduce in configured x86 MSVC developer environment with private original image:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0211/run_windows_bridge.py --root . --candidate build/native-game-runtime/iteration-0211/proposal --image <private-ENGINE-memory-image.bin> --build-dir <fresh-output>
```

Add `--asan` for host ASan. [Exact commands/process metrics/source, dependency, object and module pins](validation-summary.json). [Private common interface patch](proposed-common-startup-owner.patch), [Windows owner/caller patch](proposed-windows-startup-owner.patch), [paired increment](proposed-bridge-startup-owner.patch), [complete configuration-only patch](proposed-complete-startup-owner.patch). The common/Windows patches depend on each other; replay matches exact candidate blobs/src. Commercial instructions, private snapshots and binary modules are not distributed.

Next: P9M2A4 reconstruct the original recommendation/configure.cfg startup owner as the next independent configuration mechanism. Use saved42f5d0 body and42ff47..42ffab caller order, identify actual saved archived-setting preservation and hardware/recommended decisions, then pair only proven common consumers. Original post-recommendation command-line override42ffa3 must retain authority. Do not repeat the closed config census, Windows controller/export probe or unchanged owner/queue/save/device/GUI tests. Keep the six-file iteration0211 configuration candidate separate/review-only; original early Windows localization, low-memory exit cleanup and full marker/UI/profile acceptance remain pending integration, with declared owned-cleanup/path-failure guards. Reuse29bridge groups/native16branches/2freshENGINE TUs+60objects/3DLL hashes until dependencies change. Server owner, OFF sound, E0185 GAME/archive and 20Hz actor semantics unchanged.
