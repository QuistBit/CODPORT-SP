# E0237 / iteration0235 — native ZIP reopen owner and snapshot layout

Parent `0af3251fcb65a173de4debc5f793a04cde22af13`. Active src `79991b77caad96c7e8fee48d73e122eca62f3bef` / tools/GAME unchanged. Retained review full `7f6b9649d5f3358b3e3787654409a78ac836ab47` / src `227d3dcb1c78725d13a0e510125ee47be3138cdd`,15files, unactivated. Production source and accepted patches are unchanged; exact prior patch blobs/proposal manifest are retained for reproduction. Qualified the complete native ZIP reopen leaf and its caller-owned snapshot layout. The existing production reopen algorithm and128byte unz_s already match the demonstrated contract, so the accepted review is retained unchanged.

## Direct native contract

Complete49db40 is69bytes: EAXpathname, stack source unz_s pointer, EAXnew owner/NULL. It opens rb, returns NULL before allocation when open fails, allocates/copies128bytes, replaces the FILE pointer and clears the new active-reader pointer at124. The source object remains unchanged. Current unzReOpen does the same logical operation. No artificial padding or structure-size reduction is introduced.

Actual x86 compilation confirms unz_s128bytes, unz_file_info80bytes and file_in_zip_read_info_s108bytes. Offsets: FILE0, current info40, uncompressed size68, internal current-file info120, active reader124. The original reader's128byte copy/FILE restoration is statically linked to this layout; this does not accept every engine-level snapshot/lifetime scenario.

11plain+ASan groups execute the complete original leaf against unchanged production unzReOpen with actual production unzip.c providers: two authored stored/deflated entries, source idle/active, current metadata preserved, independent FILE owners, new stream pointer cleared, real read/rewind, source continuation, missing path and two interleaved clones. All owned zone allocations retire, live0. Original69instruction bytes and its single conditional instruction remain unchanged;1absolute operand/3direct calls are rebound. Native allocation51bba7 is a declared boundary routed through the tracked host provider; **original CRT heap versus port Z_Malloc/zone policy is not proven equivalent**. No OOM guarantee is inferred. [Contract](ZIP_REOPEN_CONTRACT.json), [layout/caller/allocation provenance](ZIP_REOPEN_PROVENANCE.json), [flow audit](CONTROL_FLOW_AUDIT.json).

The host fixture/full production unzip.c are ASan-instrumented; original instructions and unchanged q_shared endianness object are not. Initial fixture linking omitted LittleShort/LittleLong; adding the existing qualified q_shared object plus actual Swap_Init resolved it in fresh output directories. No production code was changed to satisfy that fixture dependency. [Plain](reopen-plain-receipt.json), [ASan](reopen-asan-receipt.json).

## Connected engine component checks

105full production VFS groups pass plain+ASan. Five new groups cover three simultaneous unique file handles on an idle pack, independent read positions, rewind, reverse close and a later shared read. Existing100resource/catalog/config/path/metadata/suffix controls remain passing, including3original resources and51effective StringEd files/2666entries. **Mixed active shared→unique ENGINE snapshots remain unqualified**; direct reopen clearing a stream pointer does not prove that the engine's subsequent raw snapshot copy preserves that boundary. No dummy ZIP callbacks or weakened guards are added.

ENGINE/GAME/other DLL binaries and E0236 build receipts are reused because production inputs are unchanged. Only the new component fixtures and actual unzip.c/VFS consumers were compiled. [Commands/source/binary hashes and CPU/wall/memory](validation-summary.json). No performance, new game run, full ZIP reader/campaign acceptance, source activation, distribution or merge claim.

Native current-file opener49e6d0 statically allocates108byte state and16384byte compressed input buffer. Current source/build profile defaults to65536bytes. That difference and allocator/lifetime behavior require H4B qualification and measurement; neither is changed here. G2B/MSS, peer/module/transfer, key/nonzero-policy, UI/Asian and frozen server-owner/OFF sound integrations remain separate.

Reproduce in configured x86 MSVC developer environment with private original image and review/object prerequisites:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0235/run_reopen.py --root . --image <private-ENGINE-image> --build-dir <fresh-output>
python docs/optimization/native-game-runtime/evidence/iteration-0235/run_vfs.py --root . --steam <original-install> --resources <private-E0219-inputs> --build-dir <fresh-output>
```

Add --asan. Next: P9M2A5H4B qualify complete native current-file opener49e6d0 and allocation/decompression lifetime before changing ZIP providers. Use unchanged iteration0235/proposal. E0237 establishes128byte unz_s/108byte read-state and69B reopen ownership, but not full ENGINE shared-active→unique snapshot safety. Map native current-open108B state/16384B compressed-buffer allocations and compare the current65536B default with actual allocation witnesses. Qualify error cleanup/coherency and real stored/deflate reads; preserve ownership and pure/path guards. Any buffer/allocator change requires sufficient functional/ASan checks and comparable CPU/wall/memory A/B/B/A, not a blind constant cut. Reuse closed reopen11groups/105VFS/resource/path proofs unless dependencies change; no automatic client/OFF/server-owner activation.
