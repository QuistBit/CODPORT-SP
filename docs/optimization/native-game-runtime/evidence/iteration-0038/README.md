# E0040 — conditional original randomfloat arithmetic

Decision `ACCEPTED_CONDITIONAL_RETAIL_RANDOMFLOAT_PROJECTION`. Iteration0038, parent `38d8fe1ddc901a968627181718227486d842cf8d`; production src remains `5bb7b8dfe6028421ce9cb716b87eb7c968baf131`. The existing integer projector matches the actual original GAME scalar entry for every tested supplied binary32 payload/draw/FP profile. No production capability was broadened. [Decision](decision.json) · [Validation](validation-summary.json) · [Predeclared acceptance](acceptance.md) · [Component results](component-summary.json) · [Protocol](protocol-summary.json)

Two fresh MSVC x86 builds directly include unchanged `gsc_float_arithmetic.inc`, `gsc_randomfloat_payload.inc` and their actual public header. Each configuration completes inspect, smoke and full modes. Full mode compares16 declared bounds ×32768 possible15-bit draws ×PC24/53/64 ×four rounding modes:6291456 original entry calls per child, with pointwise native/projector equality. The old exact lane is checked where it admits the payload. Smoke adds1536 calls per configuration. Total original scalar entry invocations:12585984, plus four actual vmMain command13 handoffs. World/ENGINE initialization calls remain0.

The16 bounds include signed zero, both signs of minimum admitted/1/0.2/maximum finite, minimum+ULP,0.4,0.8,0.25 and the two neighbors of1. Sixteen additional kernel checks cover domain/draw refusals, bounded exact-rational decimal conversion, grammar refusal and odd511/513 classification. Thus32 unique declared cases give768 FP-cell executions and64 pure-guard executions across smoke/full children. This is every15-bit draw for16 payloads; it is not everyfloat32 value or every32-bit seed state. Python independently derives exact rational projection checksums.

## Actual original code and authority boundary

The private original DLL is byte-identical to the installed `gamex86.dll`, SHA256 `27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577`. The child requests `DONT_RESOLVE_DLL_REFERENCES`, requires preferred base0x20000000 and verifies six closed code/constant regions, PE32 layout, exports, permissions and20 HIGHLOW relocation witnesses before any original call. TLS directory is absent. Inspect maps/verifies/unloads only, with0 original entry calls.

Smoke/full call the real exported vmMain command13, which copies the authored102-DWORD script-API table and writes five original export pointers. Only table indices4/18 provide a diagnostic float32 argument accessor and result-bit capture callback. The unmodified original native entry at RVA0x34a80 then performs its own LCG and x87 multiply/divide/final float32 store. Manual mapped-module writes are limited to its owned private4-byte RNG word, restored before unload. The original code stays unchanged; binder-owned import/export writes are explicit and the whole data section is not claimed unchanged. [Original handoff/closure](original-boundary.md) · [Exact witnesses](original-boundary.json)

Each sample verifies seeded next state, expected draw, exactly one index0 read/result callback, preserved selected control word, balanced stack/TOP/tag and output bits. The chosen diagnostic FP profiles mask exceptions. Actual sticky flags are0 or precision32; other exception flags are refused. Per-cell caller FP state is saved/restored and MXCSR/control equality checked. Integer arithmetic does not reproduce the original sticky precision effect, so complete FPU-state equivalence is not claimed.

The diagnostic accessors supply already typed binary32 values. Original ENGINE GetFloat/AddFloat coercion, missing/type/int/string errors, actual ENGINE ambient FP policy, real initialized Session/GAME ownership and live shared-RNG sequence are not proved. The cited decoded ENGINE image is absent and the installed ENGINE is packed; this is a scoped dependency for B4B2. Neither a broad turret/root-map selection nor descriptor-only relaxation is justified. [Source and minimal future boundary](source-boundary.md) · [9files/30bodies](source-boundary.json)

ASan instruments only the test harness and directly included port kernels. The original DLL remains uninstrumented. Both full children pass with empty stderr, no timeout and no mismatch. Six private DLL copies are removed after unconditional original/private post-SHA checks; the original DLL hash remains unchanged. Protocol202 typed refusals, four local generated-input tamper/exact restores, two CLI exit2 and two missing-DLL exit3 refusals pass. The four negative children create no original DLL context. Original DLL/code/resource payloads and private disassembly are not published.

Cross-configuration comparison retains every requested PC/RC/CW, payload checksum, status observation and call count. It excludes only source build ID/configuration/harness-SAN identity and four caller ambient CW/MXCSR fields, whose before/after preservation is validated within each run. Those seven exclusions are explicit in the protocol, not evidence of original ambient-FP equivalence.

| Full child | CPU,s | Wall,s | Peak working set,B | Peak pagefile,B |
|---|---:|---:|---:|---:|
| Plain | 1.625 | 1.672372700064443 | 6201344 | 4132864 |
| ASan harness | 2.640625 | 2.7345846999669448 | 17272832 | 287354880 |

These are single diagnostic-process measurements including loading, reference comparison, FP checks and logging. Coupled GL/LTCG versus ASan configurations do not form a performance A/B or establish isolated sanitizer cost. Do not divide them into a claimed GAME handler/tick cost. No speed, full tick, startup, campaign or full E0035 ASan graph/equivalence claim follows.

## Reproduce

Use the accepted MSVC x86 toolchain and exact privately owned original DLL. Supply its actual location with `--original-dll`; a different file/version is refused. Choose fresh output directories for a new run. The runner permits descendants of the accepted parent only while production source remains5bb7; changed source requires a separately reviewed baseline. Do not rewind the automation branch.

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
$py = 'C:\Users\Administrator\AppData\Local\Programs\Python\Python315\python.exe'
$gameDll = 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\gamex86.dll'
& $py -B tools/tests/run_randomfloat_native_oracle_test.py --build-dir build/native-game-runtime/iteration-0038/components/plain --original-dll $gameDll --build-only
& $py -B tools/tests/run_randomfloat_native_oracle_test.py --reuse-build build/native-game-runtime/iteration-0038/components/plain --original-dll $gameDll --mode inspect --output build/native-game-runtime/iteration-0038/inspect/plain
& $py -B tools/tests/run_randomfloat_native_oracle_test.py --reuse-build build/native-game-runtime/iteration-0038/components/plain --original-dll $gameDll --mode smoke --output build/native-game-runtime/iteration-0038/smoke/plain
& $py -B tools/tests/run_randomfloat_native_oracle_test.py --reuse-build build/native-game-runtime/iteration-0038/components/plain --original-dll $gameDll --mode full --output build/native-game-runtime/iteration-0038/full/plain
& $py -B tools/tests/run_randomfloat_native_oracle_test.py --build-dir build/native-game-runtime/iteration-0038/components/asan --original-dll $gameDll --asan --build-only
& $py -B tools/tests/run_randomfloat_native_oracle_test.py --reuse-build build/native-game-runtime/iteration-0038/components/asan --original-dll $gameDll --mode inspect --output build/native-game-runtime/iteration-0038/inspect/asan
& $py -B tools/tests/run_randomfloat_native_oracle_test.py --reuse-build build/native-game-runtime/iteration-0038/components/asan --original-dll $gameDll --mode smoke --output build/native-game-runtime/iteration-0038/smoke/asan
& $py -B tools/tests/run_randomfloat_native_oracle_test.py --reuse-build build/native-game-runtime/iteration-0038/components/asan --original-dll $gameDll --mode full --output build/native-game-runtime/iteration-0038/full/asan
```

Inspect and smoke must pass before full calls. Private copies are read-only during each bounded60-second owned child; the same Popen handle is used for timeout termination/reaping. The parent checks exact owned Temp targets before cleanup. Existing output directories are non-overwritable. Exact process/dependency/source records are retained through [the raw index](packed/raw-index.json):76 lossless files/2108280B/one container and9 opaque artifact hashes. [Independent readback](final-audit.md) is separate from collection acceptance.

The first metadata reader stopped after raw-byte checks on an obsolete E0039 field name. Its frozen source and failure log remain available. A separate v2 reader maps the exact E0040 payload-retention field, checks the same immutable data and passes; original calls, tests and resource extraction were not repeated. The final checker has fixed historical Windows paths and needs its exact v1 source/failure-log siblings as well as retained artifacts; it is an audit reproducer, not a portable clean-checkout build. [Readback receipt](independent-final-readback.json)

No new gameplay build/archive is created for unchanged production. The verified E0038 four-module package remains the accepted source5bb7 build reference. Next B4B3: design and prove a minimal explicitly typed float32 native capability/real shared-RNG boundary while retaining the old exact lane, lexer, other arithmetic, Value ABI and all lifetime/refusal guards. B4B2 original ENGINE conversion/ambient policy and B4C magicbullet remain separate. Client/master/Pathfinder/original GSC and50ms/20Hz cadence stay unchanged.
