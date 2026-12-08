# E0231 / iteration0229 — referenced server-pak metadata owner

Parent `bac768a9a1316b798a6bc4996d3d89496df304ed`. Active src `79991b77caad96c7e8fee48d73e122eca62f3bef` / tools `1c3ae2d052ae519de08b765f8184485b6f5f9d46` / GAME unchanged. Configuration review full `8d7447ec05192c1983d977ce176d79d3ff8e5a6d` / src `bf20c4766bd2d5461264dae6ebf83807027c6641`,14source files, unactivated. One-file referenced-setter/clear-helper increment: [exact increment and complete patches](proposal-inputs.json). Loaded setter, pack/reference exporters, allow-list, comparison, parser and public declarations are unchanged.

Referenced metadata now retires names using the old published count, validates checksum/name pairing with native ERR_DROP1, and publishes the new count after owned name copies. Shrink/clear no longer leave the previous tail owner behind. New rejection keeps count zero after retiring the previous owner, matching native order rather than preserving old metadata transactionally.

## Native order restored

Complete434a00 invokes complete425840 after checksum tokenization/count capture. The clear helper frees/nulls every previous name using the **old** count, then sets count0. New checksum cells are written before name validation; trailing checksum cells remain untouched. Nonempty name input is tokenized and must have the paired count; nonzero checksum count with absent/empty names also raises ERR_DROP1 with pak sum/name mismatch. Successful owned copies precede count publication. Candidate adds a defensive return after Com_Error, whose valid ERR_DROP route is nonreturning; no callback is allowed to return in the component.

This is not a transaction retaining old names on rejection. Previous ownership is already retired and count remains0. Identical referenced metadata is replaced too; do not copy any loaded-setter reuse assumption into this owner. The native4096clamp remains. The current component exercises small actual token streams, not a full native tokenizer/capacity proof.

No FS_Shutdown cleanup hook was added. Direct filesystem shutdown retains this metadata in native and candidate; explicit metadata clear retires it. Separate common cleanup calls at42ea13/42ea18 belong to G3 after the loaded owner is qualified. Public consumers remain cl_parse systeminfo and existing common/filesystem lifecycle code. [Contract/consumers/static next-stage slices](REFERENCED_METADATA_CONTRACT.json).

## Verification

20stateful groups execute two complete original functions/412bytes against exact production setter/helper bodies. Grow3→shrink1→repeat→clear, signed limits, quoted names, whitespace/null clears and missing/mismatched name admission pass plain+ASan. Every step compares published count, name contents/null tails, stale checksum cells, current Cmd tokens, error category/text and separate allocation/free/live counts. Both owners perform21allocations/21frees and finish with0live names. [Plain](metadata-plain-receipt.json), [ASan](metadata-asan-receipt.json).

All18conditional instructions and all nonoperand bytes remain unchanged;19absolute operands/10call sites are rebound. Native setter→clear is a direct original call. The tokenizer leaf binds the actual unchanged production Cmd_TokenizeString/Argc/Argv and mirrors up to64actual tokens; it is not an execution of the original tokenizer. Tested streams contain at most4tokens. Native malloc/free/memset and candidate zone/CopyString use separate tracked owners; heap implementation, allocation cost and OOM behavior are not declared identical. ERR_DROP1 is captured with a nonreturning longjmp; full native Com_Error/session cleanup is outside this comparison. Actual Cmd/q_shared objects/source hashes are pinned and reused uninstrumented; candidate bodies/host allocation accesses are ASan-instrumented. [Bindings](NATIVE_BINDINGS.json), [flow/host-object audit](CONTROL_FLOW_AUDIT.json).

The first minimal fixture link exposed unused command-dispatch dependencies. Fail-closed link-only callbacks were supplied; any accidental dispatch aborts. No production handler was replaced and no native guard disabled. Both final modes used fresh output directories.

32actual production FS/ZIP/OS/Cvar/command VFS groups pass plain+ASan. Besides3original-resource comparisons,51effective StringEd files/2666entries, reference reads/clears and real package collision controls, new checks observe exact live-allocation deltas for grow/shrink/repeat/clear. Names remain readable after actual FS_Shutdown until explicit clear, confirming the intended retention boundary. [VFS plain](vfs-plain-receipt.json), [ASan](vfs-asan-receipt.json). ENGINE1freshfiles+61hash-qualified objects/link/3DLLreuse/no warnings. [Commands/sourceDependencies/source/object/module hashes and CPU/wall/memory](validation-summary.json).

Previous90pack-owner and170allow-list/id/comparison cases are reused because their production bodies are unchanged; full VFS was rerun for the changed metadata owner/lifetime. No original-resource or instruction-byte publication, GUI/game/audio/device run, distribution, activation, performance/full-campaign/peer acceptance.

## Remaining stage

G2 loaded setter434760 and clear425800 are not reconstructed here. Preliminary static evidence shows a distinct staged path and critical-section8 calls; qualify argument ABI, comparisons/reuse/replacement and real consumers before implementation. Native common cleanup42ea13→425800 and42ea18→425840 is a separate G3 boundary. Module-reference producers/peer parser and server transfer remain separate integration work, not permission requests or reasons to stop independent development.

Reproduce in configured x86 MSVC developer environment:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0229/run_metadata.py --root . --image <private-ENGINE-image> --build-dir <fresh-output>
python docs/optimization/native-game-runtime/evidence/iteration-0229/run_vfs.py --root . --steam <original-install> --resources <private-E0219-inputs> --build-dir <fresh-output>
```

Add --asan. Proposal paths/hashes are in receipts. Next: P9M2A5G2 reconstruct loaded-pak metadata ownership in exact iteration0229/proposal. Qualify complete native434760 and clear425800, register/stack argument ABI and stack-probe boundary before execution. Map staged checksum/name arrays, count pairing, equal-input reuse/replacement, critical-section8 calls and actual reorder consumers; do not assume the simpler referenced-setter algorithm or sort semantics. Loaded names live at14cf820, counts14d7944/checksums14dbaa0. Implement only a demonstrated connected delta with production components/build. G1 referenced setter434a00/clear425840 and FS_Shutdown retention are closed proofs, reuse unless dependencies change. G3 then map native common cleanup42ea13→425800/42ea18→425840 to current common shutdown, not arbitrary FS_Shutdown. Module/peer/transfer integration remains separate; no automatic activation, invented producers or unchanged GUI/audio retry.
