# E0233 / iteration0231 — explicit metadata cleanup at normal quit

Parent `c40ef09c415a61bd8472ec792c9ea352757459b6`. Active src `79991b77caad96c7e8fee48d73e122eca62f3bef` / tools `1c3ae2d052ae519de08b765f8184485b6f5f9d46` / GAME unchanged. New configuration review full `5d646fa0a1e00569c40b5f6262dc87884d2da62a` / src `173a24cbc9ab0d6437f54ddb690fbbd62714ff50`,15source files, unactivated. Three-path increment in files.c/common.c/qcommon.h. [Standalone ENGINE-interface increment and complete review patches](proposal-inputs.json) replay exactly.

Connected explicit loaded/referenced metadata cleanup to normal Com_Quit_f after FS_Shutdown and before Sys_Quit. Added a reviewed ENGINE-internal interface and reused the loaded clear primitive to repair old-count retirement in the existing port admission path. Current pure admission and recursive-error fast exit remain intact; captured434760 is not transplanted.

## Correct common boundary

Native command registration430188 binds quit to42e970. That routine calls FS_Shutdown(true) at42ea0b, loaded clear425800 at42ea13, referenced clear425840 at42ea18, then Sys_Quit451f20. The matching port owner is **Com_Quit_f**, not log-only Com_Shutdown. The new call is inserted only after FS_Shutdown(true) in its existing normal branch. Recursive-error fast exit still bypasses normal shutdown/cleanup. Existing client/server shutdown ordering is unchanged and is not declared native-identical. [Registration and phase provenance](QUIT_BOUNDARY.json).

FS_ClearServerPakMetadata is an ENGINE-internal declaration in the primary qcommon.h and calls the two typed private clear primitives in native order. They free/null names using each old published count and then zero that count, preserving checksum cells. No DLL/syscall/export table or structure layout changes are introduced. Direct FS_Shutdown still retains metadata; it is not given an implicit cleanup hook.

The current port loaded setter previously published the new count and freed only that new prefix. It now retires the old owner through the same clear primitive before publishing the new count. Valid grow/shrink/repeat/empty operations retain the current port admission behavior while releasing the old tail correctly. This is a compatibility lifetime repair, not adoption of captured434760's cold/count-change behavior, reuse policy or MSS barrier. G2B remains blocked.

## Verification

15groups execute complete native quit42e970 and both clear functions (302bytes total) versus actual candidate cleanup helpers/API and Com_Quit_f body. Normal combinations of empty/nonempty loaded/referenced owners, sparse null slots, empty/repeat cleanup and recursive fast exit match the projected FS→loaded frees→referenced frees→exit behavior. All39allocations/39frees per backend retire without live owners. Full guarded arrays/checksum retention are compared; the FS boundary asserts metadata is still owned before cleanup. [Plain](cleanup-plain-receipt.json), [ASan](cleanup-asan-receipt.json).

All10conditional instructions and all nonoperand bytes remain unchanged;27absolute operands/10call sites are rebound. Native quit→both clear calls remain original. Tests use quiescent timer state and recorded external client/server/common/filesystem/OS-exit boundaries; Sys_Quit is captured nonreturningly, no real process/device shutdown is performed. Candidate client/server stage order is kept, so comparison is explicitly projected onto the metadata phase, not whole shutdown equivalence. Original instructions are uninstrumented; candidate bodies/owner allocation accesses are ASan-instrumented. [Bindings](NATIVE_BINDINGS.json), [flow audit](CONTROL_FLOW_AUDIT.json).

35actual production FS/ZIP/OS/Cvar/command VFS groups pass plain+ASan. Existing3original-resource,51effective StringEd-file/2666entry, config/reference/query/collision checks remain passing. New loaded-owner grow/shrink/repeat/clear checks observe exact live-allocation deltas while preserving nonzero admission. Both metadata owners remain readable after actual FS_Shutdown until explicit combined cleanup, and repeated cleanup is safe. [VFS plain](vfs-plain-receipt.json), [ASan](vfs-asan-receipt.json).

ENGINE rebuilt files.c and common.c, then linked60hash-qualified reused objects;3unchanged DLLs reused. The new declaration is the only primary-header increment, so existing declarations/layouts remain unchanged. Actual SourceDependencies and per-TU header source/hash snapshots qualify the common consumer. The initial incremental build let files.c's compatibility header profile bleed into common.c, exposing missing existing frame declarations and the new prototype. The builder was corrected to restore each TU profile using the already-qualified E0217 approach; a fresh build directory compiled/linked without warnings. No client clock declaration or production frame behavior was changed to silence that tooling failure. [Commands/dependencies/header matrix/source/object/module hashes and CPU/wall/memory](validation-summary.json).

E0232 captured loaded-entry/probe evidence is reused as a rejected transplant contract; actual loaded admission is preserved by the new VFS cases. Referenced admission and query/catalog algorithms are unchanged. No source activation, original-resource/instruction-byte publication, new user archive, gameplay/peer/transfer/whole-shutdown acceptance or performance claim.

## Integration and next step

The header/common/files increment is a separate reviewable ENGINE-interface patch. Integration still requires accumulated config/FS review plus actual game normal-quit and restart acceptance; component proof is not a campaign pass. Native producer/MSS G2B, peer/module, error7/Asian/folder-list and frozen server-owner/OFF sound integrations remain separate.

Reproduce in configured x86 MSVC developer environment with review/object prerequisites:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0231/run_cleanup.py --root . --image <private-ENGINE-image> --build-dir <fresh-output>
python docs/optimization/native-game-runtime/evidence/iteration-0231/run_vfs.py --root . --steam <original-install> --resources <private-E0219-inputs> --build-dir <fresh-output>
```

Add --asan. Next: P9M2A5H qualify the native OS-path builder421b10 and actual read/write/exists consumers in exact iteration0231/proposal. Establish entry ABI, caller-owned output/bounds, normal base/game/file composition, separators and root fallback before implementation. Reuse E0222 constructor/provider and actual VFS witnesses, including static432d20 fs_homepath evidence; close only the unqualified builder/provider boundary, not prior catalog/query/metadata proofs. Preserve existing path/pure/ownership guards and original resources; implement a demonstrated connected delta with changed-source/components and CPU/wall only if optimizing. Build helper must restore each TU header profile and record per-TU hashes; files profile must not bleed into common. G2B producer/MSS contract remains blocked, no blind434760 transplant or frozen OFF/client integration.
