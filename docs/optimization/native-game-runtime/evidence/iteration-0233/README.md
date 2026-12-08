# E0235 / iteration0233 — native read ABI and repeated leading prefixes

Parent `1f0a639d363ab8793a79a91ca49b8bbb21f9ff7c`. Active src `79991b77caad96c7e8fee48d73e122eca62f3bef` / tools/GAME unchanged. Review full `7ed0e4dfca5d99b0e8007e155e618f922ebb818a` / src `b5f5be883867dc5a61a99f6b6c66f296841c3d4b`,15files, unactivated. Increment changes only one keyword in files.c, `if` to `while` in normal read prefix normalization. Increment/complete patches replay to the exact source tree.

Qualified the four-argument native read ABI and its two adapters. The fourth argument independently controls handle-slot partition and soft/fatal path failure; it is not uniqueFILE. Restored stripping of every leading slash/backslash in normal reads, fixing ZIP-versus-loose-file precedence for repeated prefixes.

## Native entry and policy producer

Complete4226a0 is cdecl(filename, outputHandle, unique, policy), returning length/bool/-1 in EAX. Locals occupy0x210bytes; four saved registers make the fourth stack argument visible at esp+230. The same fourth argument reaches path builder421b10, allocator4219e0, copy-path construction, reopen-failure handling and diagnostic gates. Unique is independently read from the third argument for ZIP ownership. It must not be used as the path failure policy.

Complete422d90 receives EDXfilename/ECXoutput/EAXunique, pushes policy0 and writes global14db960=1. Complete422d80 uses the same registers and pushes policy1 without that global write. The ordinary current three-argument API therefore maps to policy0; its H1 qfalse path calls are qualified for that scope. Adapter4415d0 supplies policy1 and unique1 separately. Its actual caller/lifetime purpose is not inferred to be a particular thread subsystem. No new public worker API is introduced.

Native allocator4219e0 uses slots1..50 for policy0 and51..63 for any nonzero policy. Exhaustion reports error1. The native policy also selects strict path failure0 versus soft output-empty failure. Both partitions and independent unique values are tested. Actual nonzero-policy consumers, handle synchronization/lifetime and shared interfaces remain a separate pending integration. [ABI contract](READER_ABI_CONTRACT.json), [provenance](READER_CONSUMER_MAP.json).

## Connected correction

Normal read loops over all leading forward/backward separators before validation and search. NULL-output exists mode branches before that loop and retains its separate behavior. The port stripped only one separator. For multiple prefixes, ZIP name lookup then missed the package entry and could fall through to a loose file of the same name. The repaired loop restores package precedence. All other production bytes match E0234, including existing pure/path/key/ownership guards, current signature and handle allocator. No license/key namespace, module, renderer or client interface changes.

## Verification and limits

35native groups plain+ASan execute complete reader, two wrappers, allocator, path builder and filelength:6functions/2264bytes/86unchanged conditional instructions.22normal reads cover five prefix forms, policy0/1 and both unique values, plus actual wrappers.3mode checks cover exists/missing behavior,4bounds cases exercise strict/soft failure in normal/exists modes, and6allocator cases cover initial/occupied/exhausted partitions including a nonzero policy2.27real CRT opens,23closes and27actual cookie checks match the declared scope.

All nonoperand native bytes remain identical;67absolute operands/57direct sites are rebound. Reader→allocator/builder/filelength and wrapper→reader calls remain native. CRT and comparison/error/cookie boundaries are declared; uncovered API paths fail closed. Original instructions are uninstrumented; fixture memory and the actual production VFS are ASan-instrumented. This executes loose-file/allocator paths of complete functions, **not all native ZIP/pure/copy/reopen paths**. Existing H1 core/normalization evidence is reused; there is no new full-game claim. [Flow audit](CONTROL_FLOW_AUDIT.json), [plain](reader-plain-receipt.json), [ASan](reader-asan-receipt.json).

44actual production VFS groups pass plain+ASan. Four new ZIP/loose collision cases compare the exact E0234 read body with the candidate on the same real providers: control4differences→candidate0. Prior40resource/catalog/config/path/metadata checks remain passing, including3original resources,51effective StringEd files/2666entries. Complete files.c is compiled in the VFS; the retained control body uses the same production helpers and provider state. Its source hash is recorded in the ABI contract.

ENGINE files.c rebuilt and linked with61byte-identical qualified E0234 objects;3unchanged DLLs reused, no warnings. [Build/dependency/header/source/object/module hashes and CPU/wall/memory](validation-summary.json). This is an ABI/correctness reconstruction, with no speed/tick claim. No new game/audio run, user archive, activation, merge or campaign pass. Native nonzero-policy integration, key namespace, restricted suffix policy, G2B/MSS, peer/module/transfer, UI/Asian and frozen server-owner/OFF sound integrations remain separate.

Reproduce in configured x86 MSVC developer environment with private original image and review/object prerequisites:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0233/run_reader.py --root . --image <private-ENGINE-image> --build-dir <fresh-output>
python docs/optimization/native-game-runtime/evidence/iteration-0233/run_vfs.py --root . --steam <original-install> --resources <private-E0219-inputs> --build-dir <fresh-output>
```

Add --asan. Next: P9M2A5H3 qualify native loose-file admission under fs_restrict/nonzero server allow-list in exact iteration0233/proposal. Reuse complete native reader4226a0 and closed H1/H2A proofs; execute only the newly relevant suffix/admission branches with actual provider fixtures, compare current production consumers and preserve all pure/path/ownership guards. Determine native allowed suffixes and short-name safety before implementation; do not copy RTCW extensions by analogy. Codkey versus rtcwkey consumer namespace and nonzero-policy caller/lifetime are separate pending integration tasks, not license-check deletion. Implement a demonstrated connected delta with actual VFS/changed-TU compile; no new public threaded API or automatic client/OFF/server-owner activation.
