# E0200 / iteration0198 — actual requested-bit contract

Diagnostic accepted; forced8 restoration premise rejected. Parent `1bd5812c47bcf10430300e3d646f60ab71b2ec63`. Active src `cd156ae241e7cce6eb1bc0c781e7142f09023179` and accepted OFF sound src `7e9f97f1bfc9e7ba647b4f48b64d537ea4aec06f` / full `853bedafaf459d5a570fc38370f85382c1d9df31` / tools `8c487d4079d41b128ffb7a1831df546422864a8a` remain unchanged. No production code, Cvar registration, source/DSP grid, module ABI or user build changed.

The original ENGINE bootstrap passes raw1/2 to the installed MSS bit-depth argument. Coupling the actual original bootstrap to the actual MSS open prefix shows a requested16-bit WAVEFORMAT for mss_bits8/16/24; only a direct literal8 MSS request builds WAVEFORMAT8. Forcing port8-bit quantization from the Cvar label would assume behavior this reference pair does not request. No production change or inert setting was accepted.

## New evidence

The previous evidence established ENGINE raw8→1, otherwise→2, but did not prove those raw values request8/16 bits in the installed library. The new fixture wires the **actual pinned original ENGINE bootstrap** open/preference imports to the **actual pinned MSS exports**. Only the public wave-open boundary is replaced by an authored failure after capturing its real WAVEFORMAT. No physical wave/DirectSound device call occurs, no driver is created, and no existing hardware0/6probe is retried.

Nine coupled ENGINE cases (mss_bits8/16/24 × stereo0/1/-1) all construct requested WAVEFORMAT16 with correct mono/stereo channels. Eight direct MSS controls (raw1/2/literal8/16 × channels1/2) distinguish the units: only literal8 constructs WAVEFORMAT8.34wave-boundary interceptions total,2percase, no actual device calls. This qualifies the requested format **before device negotiation**, not a successfully selected/live device format or behavior of every retail/library version. The two raw references to the original bits-Cvar global in this image are at0x4416ee and0x445d58; these are pointer references, not a claim that arbitrary indirect consumers were exhaustively proven absent.

Actual installed MSS final copy formats0/2(8bit) and1/3(16bit), scalar/MMX, aligned/offset input, zero/odd/vector-tail lengths, clipping/sign/boundary/random Q11 values and fourx87 rounding modes pass1,280cases/98,880scalars/config plain+hostASan. Original8 output equals the biased high signed byte of original saturated16 output. Output suffix/prefix and source buffers remain guarded; x87 control word remains unchanged. Digest `c5fc308ed08c5123` both configurations.

The actual unchanged native `SNV_AddSoftware` leaf is extracted from the accepted production file. Its Q8 output remains `Q11>>3`;98,528wire checks agree with original16 after **authored terminal clipping**, and51,616samples differ from decoded8. This isolates why guessed8quantization changes the signal. The fixture does not execute the full physical transfer/backend and does not implement a replacement GAME/driver. The true8copy capability of MSS does not prove that the original ENGINE's mss_bits8 bootstrap requests it.

**Accepted:** actual requested-bit-unit/format provenance and final-copy relationship. **Rejected:** deriving native8 solely from rawwidth1, blindly implementing requested Cvar8 as quantization8 for this pair, or registering an unused setting. This is an observed reference contract, not a claim about whether it is an intentional design, a retail bug, or the behavior of another ENGINE/MSS pair. A different original witness or explicitly requested extension can justify revisiting true8support. Native mss_bits registration/configuration metadata and whole profile/device/UI/game acceptance remain pending; this iteration does not falsely mark them complete.

## Checks, reproducibility and boundaries

[Summary/pins](validation-summary.json), [derived contract](BITS_REQUEST_CONTRACT.json), [plain](plain-receipt.json), [ASan](asan-receipt.json) and raw result text. Inputs are privately installed checksum-pinned ENGINE-image/MSS witnesses and authored records/Q11; no original code/table/assets are embedded or published. Original44B Cvar record layout was qualified against real Cvar code in E0197/E0199; this fixture supplies authored input records to the original bootstrap. Host ASan covers the fixture/included native leaf, not the original DLL/image. An initial fixture function-pointer declaration error was corrected before the accepted runs; no production workaround or warning suppression.

In an x86 MSVC developer environment, with accepted composition materialized at PROPOSAL and fresh directories:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0198/run_bits_contract.py --proposal-root PROPOSAL --image PRIVATE_PINNED_ENGINE_IMAGE --mss PRIVATE_PINNED_MSS32_DLL --build-dir BUILD/bits
python docs/optimization/native-game-runtime/evidence/iteration-0198/run_bits_contract.py --proposal-root PROPOSAL --image PRIVATE_PINNED_ENGINE_IMAGE --mss PRIVATE_PINNED_MSS32_DLL --build-dir BUILD/bits-asan --asan
```

No production change means the exact E0199 final four-module/165dependency/export/paired-ABI build is reused after composition/module/archive hash verification. No redundant module rebuild or unchanged source/DSP/regression suite. Игра не запускалась — компонентная проверка конкретной оригинальной границы достаточна. No real device/RDP/GUI attempt or performance claim. Active E0185 user archives and all accepted optimizations retained.

## Next concrete step

P9C1: restore canonical console.log at the actual ENGINE logging/file owner and migrate live tooling consumers. User explicitly requested console.log; current active ENGINE logging still opens rtcwconsole.log in src/qcommon/common.c Com_Printf and prints that name on failure. Trace pinned original console-name/open/flush policy and actual native log ownership/FS writer; implement a bounded rename at the real consumer with sufficient component I/O/error/reentry/flush tests and compilation. Audit currently supported live launchers/log collectors/parsers and use console.log first, historical rtcwconsole.log fallback only when reading older builds; do not rename/delete old user logs or rewrite historical evidence. Keep fs_basepath/homepath/search/order/flags and original resources unchanged unless independently proven needed. Make this independent of the OFF sound composition: preserve accepted audio src7e9f97f/full853bedaf and active E0185; no automatic sound/profile merge or enable. Do not retry failed hardware/RDP/full Training without new evidence. mss_bits8->true8 restoration is rejected for the current pinned prefix pair, not a reason to block other P1-P9 work.
