# E0238 / iteration0236 — native current-open;16KiB default rejected

Parent `6196de8571d4d909930bbede399a74a91f458b66`. Active src `79991b77caad96c7e8fee48d73e122eca62f3bef` / tools/GAME unchanged. Retained review full `7f6b9649d5f3358b3e3787654409a78ac836ab47` / src `227d3dcb1c78725d13a0e510125ee47be3138cdd`,15files, unactivated. Qualified the complete native current-file opener and coherency checker with real ZIP providers. The native16KiB buffer candidate passed functional checks but exceeded the CPU regression gate, so production and the accepted64KiB review are retained unchanged.

## Native owner and functional qualification

Complete49e6d0 current-open and49e4d0 coherency total800bytes/25unchanged conditional instructions. Current-open takes its owner in EAX; coherency uses ESIowner plus stack output sizes/offsets. Native108byte read-state and16384byte buffer allocations are observed. Twenty plain+ASan groups cover NULL/current-file validity, real stored/deflated reads and CRC, replacement of an existing stream, bad method/metadata CRC and failures at both allocation stages. All tracked owners retire, live0.

All nonoperand native bytes remain identical;11absolute operands/17direct sites are rebound. Two indirect endian slots use the qualified LittleLong/LittleShort provider. Native allocator, current close and inflater initialization are explicit boundaries. A test-only adapter exposes the actual static production inflater initializer; it replaces no algorithm. Native version literal is1.1.4, current provider1.1.3. The test compiles the complete current unzip.c with16KiB override so its refill agrees with native allocation, and verifies actual output bytes/CRC. This is not original full-inflater/heap/engine OOM equivalence or general shared-active snapshot acceptance. [Contract](CURRENT_OPEN_CONTRACT.json), [provenance](CURRENT_OPEN_PROVENANCE.json), [flow audit](CONTROL_FLOW_AUDIT.json), [plain](current-plain-receipt.json), [ASan](current-asan-receipt.json).

The first fixture link tried to reference a static inflater symbol externally. A generated provider translation unit now includes the unchanged production source and exposes a narrow test adapter. No production visibility, source or native instruction change was made to resolve that fixture linkage.

## Comparable64KiB control and16KiB candidate

Before measurement, the private experiment plan fixed four ABBA blocks, eight release runs per variant, exact functional/ownership checks and a maximum median paired CPU ratio1.05. Actual unchanged production unzip.c was compiled with explicit65536/16384 overrides. Each run processes256rounds/805306368bytes through three simultaneous stored/deflate streams, checks every output chunk and closes each stream. Both variants pass; neither changes original resources. The benchmark uses a common tracked allocation provider, so its CPU scope is the component, not the full engine zone allocator or server tick.

Windows Server2025 VPS, four visible logical CPUs, processor identifier recorded in [benchmark.json](benchmark.json). CPU and wall time are separate; virtual CPU scheduling/steal is uncontrolled. Internal timed CPU excludes startup; outer process CPU/wall/working-set data are also retained.

| Metric | Control64KiB | Candidate16KiB |
|---|---:|---:|
| Runs |8|8|
| Median timed CPU, seconds |0.953125|1.125000|
| Median timed wall, seconds |0.966897|1.120280|
| Peak requested zone bytes |288432|140976|
| Zone allocations/run |4632|4632|

Median of eight paired B/A CPU ratios is **1.171429 (+17.14%)**, above the predeclared5% gate. Every paired ratio is above1.11. Saving147456requested bytes/144KiB across three simultaneous streams does not justify this CPU regression. **Global16KiB default REJECTED;64KiB retained.** No active-code acceleration, RSS-to-zone equivalence, hardware FPS or full server/game inference. A repeated unchanged16KiB trial is not justified; a materially different provider/architecture/workload would be new evidence.

105E0237 VFS groups and E0236 ENGINE/3DLL hashes are reused because their production inputs are unchanged. Only the new native/actual-unzip components and release benchmark variants were compiled. [Validation/hashes/commands](validation-summary.json). No new game/audio run, distribution, activation or merge.

Reproduce in configured x86 MSVC developer environment with private original image and review/object prerequisites:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0236/run_current_open.py --root . --image <private-ENGINE-image> --build-dir <fresh-output>
python docs/optimization/native-game-runtime/evidence/iteration-0236/run_zip_benchmark.py --root . --build-dir <fresh-output>
```

Add --asan to the functional runner. The public benchmark runner reproduces the measurement body, input generation and fixed ABBA order; actual run commands/hashes are in benchmark.json. Next: P9M2A5H4C qualify complete native compressed read49e7f0 and close49eaa0 owner/CRC/error cleanup using exact iteration0236/proposal. Establish exact function extents and register/stack ABI before execution. Reuse closed current-open/coherency800B/20groups and reopen/layout proofs; compare actual stored/deflate bytes, EOF/partial read, CRC and replacement/close lifetimes with declared real provider boundaries. Native reference16KiB allocation/refill must agree; accepted production64KiB remains unchanged. Global16KiB default is REJECTED E0238 (+17.14percent paired component CPU); do not rerun without a new provider/architecture/workload basis. Original1.1.4/current1.1.3 inflater and ENGINE mixed shared-active snapshot remain unaccepted; no dummy decoder/owner callback or automatic client/OFF/server-owner activation.
