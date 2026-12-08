# E0219 / iteration0217 — connected configuration startup and persistence

Parent `125a04fd3e3fb87d76990cb486a46b3a0ba37f33`. Active src `79991b77caad96c7e8fee48d73e122eca62f3bef` / tools `1c3ae2d052ae519de08b765f8184485b6f5f9d46` unchanged. Reuses exact E0218 ten-file review candidate full `60e7f4c3c639950c44f77117b431a9df2986f051` / src `4be9419afab3e4380fef15867c8651ed72147cfa` from iteration0216/proposal and its [separate patches](../iteration-0216/proposal-inputs.json). No candidate/module change or activation.

Connected recommendation/default/user/configure execution matches native profile/checksum/Cvar/writer behavior across five fresh-process modes. The first boot intentionally does not archive sys_configSum; the second registers and archives it without another recommendation or prompt. Third-boot persistence, final command-line authority and read-only legacy migration also match. No production correction was needed.

## Connected boundary

Complete production Cvar/command/q_shared objects execute private original localized default.cfg (1366bytes,29bindings/6sets), configure.cfg (7645bytes,289sets) and configure.csv (5541bytes). [Plain receipt](plain-receipt.json), [ASan receipt](asan-receipt.json) identify resource hashes, source hashes and commands. No original resource text or instruction bytes are distributed or changed. Missing language/autoexec return the missing-file result; unexpected files, unknown commands, parser depth and FS lifetime imbalance trap.

The host extracts ten unchanged production key functions and all five keyname tables, actual common CLI/override/config queue/user-file selection/writer bodies, and includes the unchanged C1R consumer. This does not execute the client event loop/UserCmd or original key ABI. Linking all cl_keys.obj initially exposed unrelated drawing/input dependencies; the finite extraction avoids placeholder drawing/input implementations.

Twenty complete original functions cover recommendation/CSV/session/checksum/profile/Cvar/archive/file serialization. One additional100-byte startup window42ff47..42ffa8 retains decisions and final override order, called with EBX0 and a host RET appended outside the captured window. It is not complete original Com_Init. All279conditional instructions and nonoperand bytes remain unchanged;183absolute operands/155direct calls bind declared allocation/CRT/diagnostic/FS/host-command leaves. [Bindings](NATIVE_BINDINGS.json), [audit](CONTROL_FLOW_AUDIT.json).

Native command adapters use exact production Set/SetA bodies against native Cvars; the final CLI leaf uses the exact production StartupVariable body against native owners. This is a shared command frontend, not original native command interpreter acceptance. Hardware is an authored1000MHz/256MB/64MB record; prompts return NO. Actual OS hardware is not re-probed.

| Fresh-process mode | Native and candidate result |
|---|---|
| First, absent user file | configure once,29bindings/23archived Cvars, recommendedSet1 and hardware triple persist; no prompt; checksum unarchived |
| Second, reload first output | no configure/prompt; checksum getter archives239067564;24archived Cvars match |
| Third, reload second output | no configure/prompt; canonical bindings and archived mappings equal second |
| Final CLI override | r_picmip3 survives config/recommendation and is archived |
| Authored legacy-only file | legacy byte-unchanged; r_picmip4 retained; one hardware-change NO prompt acknowledges profile/checksum0; only config.cfg output written |

First-run checksum absence is original behavior: recommendedSet0 short-circuits the checksum getter, while ProfileSave force-sets checksum without adding ARCHIVE. The second startup getter adds archive flags. Do not introduce a force-write/extra registration or move the clear to hide that difference. Original post-recommendation ARCHIVE clear remains; actual r_picmip registration marks dirty again. Private snapshots are saved after every child; canonical archived/binding digests match every mode. Native sorted versus port insertion-order lists prevent byte/order identity; equivalent port output can vary order across processes.

5modes ×2backends ×2configurations=20bounded children PASS, plain+ASan. Complete Cvar TU and generated host/key/common/C1R are ASan-instrumented; unchanged Cmd/q_shared objects and original instructions are not. All owned children bounded/reaped; no compiler warnings. [Contract](STARTUP_CONTRACT.json), [commands/hashes/process CPU/wall/memory/limits](validation-summary.json). Fixture-only missing include/table range and Python syntax errors were corrected before final runs; no production/native guard change.

All four exact E0218 modules are reused because production inputs are unchanged. No repeated ENGINE build, gameplay run or speed claim. Owned real component files do not establish full VFS/PK3 priority/base-home-game paths, Windows/early localization/graphics/startup or campaign acceptance.

Reproduce in configured x86 MSVC developer environment with exact E0218 candidate/Cvar object, E0217 Cmd/q_shared objects and private inputs identified by receipts:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0217/run_startup.py --root . --image <private-ENGINE-image> --resources <private-resource-directory> --descriptor docs/optimization/native-game-runtime/evidence/iteration-0217/NATIVE_BINDINGS.json --build-dir <fresh-output>
```

Add --asan to rebuild full Cvar TU and host with AddressSanitizer. Next: P9M2A5D qualify the remaining actual production filesystem boundary for configuration startup: real files.c readers/writers, original PK3/default/configure search priority, config.cfg presence including empty files, read-only legacy fallback and automatic config.cfg output under base/home/game paths. First inspect existing path owners and reuse qualified Cvar/command/key/C1R/native/build pins; exercise only the missing resource/path integration, implement a connected correction only if a concrete mismatch is proven. Keep assets private and shared patches separate. Do not extend closed hardware/CSV/latch grids or retry devices/GUI without an uncovered mechanism. Windows early localization/real hardware/full startup remain separate pending acceptance.
