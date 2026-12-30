# E0210 / iteration0208 — paired native user-configuration file owner

Parent `28cd2d3c84259af5d94c794d27704697264ed3ef`. Active src `79991b77caad96c7e8fee48d73e122eca62f3bef` / tools `1c3ae2d052ae519de08b765f8184485b6f5f9d46` unchanged. New configuration-only review candidate full `6cc4d4f4f292ea8c201aafb407d2b908d5365e17` / src `3ac7b2e3219e3fde794970adda5807b08f267427`. It starts from active source, **not** the staged native-server or OFF-sound composition. Actual original startup and archive callers establish config.cfg as the paired user-file owner. A three-file isolated proposal now selects the native file at startup and FS restart, falls back read-only to legacy wolfconfig.cfg when unavailable, and automatically archives only config.cfg. Existing safe-mode policy is preserved and explicitly remains different from the original.

## Original caller evidence

Actual original ENGINE startup window42ff07..42ff47 queues default.cfg → language.cfg → config.cfg → autoexec.cfg, asks42ea80 for safe mode, optionally appends safemode.cfg, then calls the command executor. The four initial commands are unconditional in this window. The safe-result provider is an authored boolean boundary in execution; complete tokenization/persistent-window semantics remain research, not inferred from that boundary.

Complete native writer4303b0 executes open → generated header → key writer40cd70 → Cvar writer432750 → close, or reports open failure. Complete automatic wrapper430440 requires initialized14e43e4 and archive bit1 in14e55e8, clears only that bit **before** opening and selects config.cfg. Open failure does not restore the dirty bit; the current port already has that policy. Original FS restart425e30 statically queues config.cfg at425f33..425f45 after game-directory/safe checks. Native writer/startup4conditional instructions remain byte-for-byte unchanged after exact operand/call relocation. [Flow audit](CONTROL_FLOW_AUDIT.json), [contract](CONFIG_OWNER_CONTRACT.json). No retail instruction bytes are distributed.

## Connected proposal and limits

The private shared leaf cod1_user_config_owner.h serves **both** current common startup and FS restart; no public ABI/layout declaration changes. A present native config.cfg, including an empty file, wins. If unavailable, an available wolfconfig.cfg is read without moving, modifying or merging it. With neither file present, the native exec is attempted normally. Automatic writes always use config.cfg. Explicit writeconfig retains its supplied filename/extension behavior. Existing packaged legacy profiles therefore remain readable, while new automatic archives have the native basename.

The configuration header identifies CODPORT-SP. The unrelated CD-key writer, its legacy output and automatic side effects are unchanged. No original CFG/resource, Cvar registration/flags/serialization body, key-binding serialization, client/frame/renderer or GAME code was edited.

**This is a normal-file-owner restoration, not complete startup compatibility.** The current port safe gate still skips the user file, unlike the original window, and does not append safemode.cfg. Keeping that gate avoids guessing the missing persistent flag/recommended Windows owners while this bounded paired file change is reviewed. Original42ea80 reads persistent13f9e20 after scanning command-line tokens; setter42eb20 and configure/recommended consumers still need binding before a complete safe policy change. Early/late startup-variable application remains untouched. Full original default.cfg execution/input/menu behavior, real VFS profile roundtrip and archive-content equivalence remain unaccepted.

## Verification

35groups/config plain+hostASan PASS: actual native startup window, complete native writer/automatic wrapper, canonical/legacy/missing/empty file selection, actual port startup/FS-restart selection statements, writer success/failure/initialized/dirty-bit guards, and explicit writeconfig arity/extension. Outer Cbuf/FS/key/Cvar leaves record calls; complete parser/executor and serialization are not claimed. The dedicated component excludes unchanged CD-key side effects; the real non-dedicated ENGINE compilation still contains them. Original machine code is not ASan-instrumented; authored observers and actual C proposal are. The E0050 CFG36statement/29binding/6Cvar census was reused, not repeated.

Actual changed ENGINE common.c and files.c freshly compiled, full ENGINE linked;60qualified active E0202 objects and3unchanged DLLs reused by hashes. Actual dependency records contain the new shared leaf; zeroC4013. The old active build was selected intentionally: reusing E0207's sv_init object would accidentally include the staged server owner. [Commands/source/object/module hashes and scope](validation-summary.json). No redundant unchanged GAME/CG/UI build.

Final fixture compilation is warning-free. A private string-xref scan initially lacked a lower bound when no nearby terminator existed; only its proven owned process was stopped, its search bounded, and source research resumed. A forward declaration initially confused private function extraction and was corrected to the actual definition. No original/production correctness check was removed or altered to accommodate either fixture issue.

Review separately: [shared owner leaf](proposed-shared-config-owner.patch), [paired common/FS consumers](proposed-paired-config-owner.patch), [complete proposal](proposed-complete-config-owner.patch). Each replays to recorded Git blobs; complete replay yields the candidate tree. Native server owner full3522f579/src83944488 and OFF sound full853bedaf/src7e9f97f remain unchanged and separate. No activation/merge, game/device/Training run or speed claim. E0185 user GAME/ZIP preserved.

```text
python docs/optimization/native-game-runtime/evidence/iteration-0208/run_config_owner.py --root REPOSITORY --candidate ISOLATED_CONFIG_TREE --image PRIVATE_ENGINE_MEMORY_IMAGE --build-dir BUILD/plain
python docs/optimization/native-game-runtime/evidence/iteration-0208/run_config_owner.py --root REPOSITORY --candidate ISOLATED_CONFIG_TREE --image PRIVATE_ENGINE_MEMORY_IMAGE --build-dir BUILD/asan --asan
```

Use the x86 MSVC developer environment and new owned output directories. Native snapshots remain private, outside publication.

## Next concrete step

P9M2A2 finish the real original safe-mode/startup policy before activating the configuration proposal. Native42ff07..42ff47 always queues default/language/config/autoexec, then safemode.cfg if42ea80returns nonzero. Port still skips user config and does not append safemode.cfg; this difference is deliberately unaccepted. Trace/qualify complete42ea80 command-line token consumption plus persistent13f9e20, its setter42eb20 and actual Windows/recommended/configure.cfg callers, then pair only the necessary current common/FS startup consumers. Preserve early/post command-line overrides and legacy settings; do not guess a new Cvar or branch based on a filename alone. Continue exact isolated config candidate full6cc4d4f4f292ea8c201aafb407d2b908d5365e17/src3ac7b2e3219e3fde794970adda5807b08f267427 in iteration0208/proposal, independent of E0208 native server owner and OFF sound. Reuse35groups, native four-branch audit and ENGINE2freshTU/60objects/3DLL hashes until dependencies change; no closed CFG census, native owner/queue/save/device/GUI retry. Keep all proposals review-only and E0185/archive artifacts intact.
