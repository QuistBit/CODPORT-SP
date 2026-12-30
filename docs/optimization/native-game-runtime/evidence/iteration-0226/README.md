# E0228 / iteration0226 — native loaded pack exports

Parent `7bc0232caf744283a244ec0fc7a1018bb983ca8e`. Active src `79991b77caad96c7e8fee48d73e122eca62f3bef` / tools `1c3ae2d052ae519de08b765f8184485b6f5f9d46` and GAME unchanged. Configuration review full `7a17203735cf43cfbcd33272d37719696a4ca317` / src `6e62dafd8fc8c0124865642e2b39b3b47389ee02`,14source files, unactivated. Increment changes only three predicates in files.c. [Increment and complete review patches/hash manifest](proposal-inputs.json) replay exactly. No DLL/syscall/public interface or client source increment.

The original loaded checksum, basename and pure-checksum exports exclude every localized searchpath. The port included them. The isolated review now applies that exclusion at all three real exporters, preserving ordering and string formatting. All reference marking/clear/download/pure-transport consumers remain live and require the native four-category owner before broader changes.

## Accepted correction

FS_LoadedPakChecksums, FS_LoadedPakNames and FS_LoadedPakPureChecksums now skip a node when pack is null **or localized is nonzero**. This follows original434040/4340e0/4341e0 and does not depend on selected language, fs_ignoreLozalized or reference flags. Nonlocalized nodes retain their search order. Names contain basenames with separators only between included names; signed checksums retain a trailing space. Empty/all-localized inventories return empty strings. The change restores manifest/validation membership; it is not a speed optimization.

Actual consumers are sv_init.c→sv_paks/sv_pakNames, sv_client.c pure checksum validation and cl_main.c loaded-name diagnostics. Referenced exports/pure transport/download and restart clearing are still called. They were not removed as unused RTCW code. [Complete source callsite map, per-file hashes and partial native findings](PACK_CONSUMER_MAP.json).

## Verification

15groups execute three complete original x86 functions (540bytes) against the exact production query bodies and actual pack/searchpath declarations. The fixture asserts20Bsearchpath and pack offsets304/308/100. Empty inventory,8ordinary packs, progressive localized marking, all localized, mixed localization with other language metadata, directory/null-pack nodes, INT_MIN/INT_MAX/negative/zero checksums, remaining single node and return to empty pass plain+ASan. Unchanged previous review query bodies are compiled as the control and produce36individual string mismatches across the same groups; the candidate produces zero.

All21conditional instructions and all nonoperand bytes remain unchanged;25absolute operands and10external call sites are rebound. Native instructions are private and uninstrumented. Actual existing q_shared va and CRT strncpy provide declared formatting/copy boundaries; fail-closed Com_Error is not reached. Candidate query/owner accesses and fixture are ASan-instrumented; reused q_shared object is not. This checks these exports, not the complete native pack reference architecture. [Bindings](NATIVE_BINDINGS.json), [flow audit](CONTROL_FLOW_AUDIT.json), [plain](loaded-plain-receipt.json), [ASan](loaded-asan-receipt.json).

ENGINE rebuilt files.c and linked61hash-qualified reused objects;3unchanged DLLs are reused. No compiler warnings. Actual sourceDependencies and copied object/module hashes, CPU/wall/memory/commands are in [validation summary](validation-summary.json). The first test compile lacked the required q_shared header before qcommon; only the fixture include order was corrected. Subsequent control instrumentation used fresh output directories. No production/native guard was disabled.

E0227 selection/translation/catalog/localized-owner/read/list implementations are unchanged, so their sufficient VFS/policy/catalog results are reused. No new parser/resource corpus, full game, hardware, GUI or audio grid was run. No original resources or retail instruction bytes are published; no new user archive/distribution or performance/game-completion claim.

## Remaining connected owner

Native425cf0 clears four separate reference bytes310..313:311/312 always and310/313 additionally when ESI is zero. The port stores a bitmask int. Native434510 indexes category bytes and excludes localized packs; the existing GENERAL_REF-only loop cannot be mechanically relabeled as equivalent. Native434280 also tests the **address** produced by LEA pack+310, not its contents. That surprising pointer predicate is recorded; do not silently replace it with an assumed intended any-reference test. These are static findings pending actual marking/clear/transport comparison, not executed reconstruction claims.

The allow-list exists in native4218d0; its multi-entry register/data flow remains unqualified. The download comparison body is identified at433d70, while exact entry/id-pack admission remains unqualified. Preserve current safeguards until demonstrated replacements exist. Warning/error7/Asian/folder-list UI dependencies from E0227 remain separate and do not block this work.

Reproduce in configured x86 MSVC developer environment:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0226/run_loaded.py --root . --image <private-ENGINE-image> --build-dir <fresh-output>
```

Add --asan. Current proposal path and previous control are hash-bound in receipts; both must be restored from their review manifests when replaying. Next: P9M2A5F2 reconstruct the native four-category pack reference owner and actual file-open marking/clear producers in exact iteration0226/proposal. Use native425cf0 and read4227/4228/422e paths plus434510 category indexing; map bytes310..313 to actual consumers before replacing int referenced. Compare original marking/clear traces including localized packs, normal/module/config reads and restart. Then qualify referenced checksum/name/pure exports as one connected owner change, preserving native LEA pack+310 pointer-test evidence instead of assuming an intended contents predicate. Keep allow-list/download guards until their exact original contract is independently qualified. Reuse unchanged loaded-export/catalog/policy/VFS/build controls unless a dependency changes; no unchanged GUI/audio retry or automatic client/server-owner/OFF-sound integration.
