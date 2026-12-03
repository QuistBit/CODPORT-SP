# E0039 — bounded native capability localization

Iteration0037, parent `7263dd1a79c7f2c479b833f9df597d49f2be6ecb`, unchanged production src tree `5bb7b8dfe6028421ce9cb716b87eb7c968baf131`. Two new test tools compile the whole current GSC compiler, Session and imports translation units and exercise their public compile/link/audit/syntax APIs. No runtime, draw callback, original GAME or stock script execution occurs. [Predeclared acceptance](acceptance.md) · [Component results](component-summary.json) · [Protocol](protocol-summary.json)

Both fresh MSVC x86 configurations passed on their first build/run: eight compiler invocations, two links, two functional children,32 authored cases and two unchanged full stock modules per child. Existing production warnings remain in the compiler logs; the new diagnostic main has no compiler warning. Cross-configuration semantic metadata is identical after excluding only build ID and configuration. Protocol186 typed refusals, four local generated-input tamper/exact restorations and two native argc/exit2 refusals passed. Both private stock-source contexts were removed.

The actual compiler confirms `animscripts/combat`, `RechamberThread`, randomfloat line350/one numeric argument; and `maps/burnville`, `temp_bullet`, magicbullet line563/three arguments. Burnville argument roots are string,binary,binary, with numeric descendants10,10,100,0,0,20. These are diagnostic program-local coordinates and copied syntax records, not runtime module IDs or GAME handles. String literals expose only length/hash. Source payloads remain private.

The stock profile is an explicit relevant parser-capability projection with an authored empty entry bridge. Full original dependencies are neither loaded nor replaced: its stock graph link attempts fail earlier at lines9 and13. Thus the stock audit confirms compiled target context; it does not replay the exact full Session failures. Authored cases separately prove current literal/dynamic admission, local-script shadowing, statement/expression and case policies, missing/extra arguments, unknown/qualified magicbullet refusal and a counterfactual Program-only map-float capability. A link pass never grants runtime permission or proves a successful GetFloat/draw.

Source proof distinguishes the causes: default randomfloat already has a real shared GAME draw host but a narrower exact-dyadic numeric domain. Syntax0.2 is parsed, while its ordinary literal descriptor refuses it. A variable may link conditionally, but the same0.2 binary32 payload also fails the runtime domain before RNG. Relaxing the descriptor alone is unsafe. The existing rounded arithmetic selector has independent resource/startup requirements; copying its whole bundle is not a minimal general numeric correction. Magicbullet has no restored descriptor/host; bulletTrace/radiusDamage do not supply that contract. [17files/39 source bodies](source-boundary.json) · [Selection/ownership boundary](source-boundary.md)

Original metadata covers16 PK3,901 GSC members/809 effective archive keys, including MP scripts:319 effective lexical randomfloat candidates and7 magicbullet candidates. These are not runtime frequencies or actual VM bindings. Canonical line hashes exclude CRLF/LF; the first metadata convention and generator are retained in the lossless evidence. Retail GAME name/function table rows exist for both natives. Two bounded dumpbin decodes identify entry instructions/constants, but not all indirect service contracts, FPU mode or complete bullet effects. Raw retail disassembly is kept private by hash; published records contain bounded instruction metadata. [Original witnesses and limits](original-native-boundary.md) · [Metadata](original-native-metadata.json) · [Final16 archive identities](original-archive-readback.json)

Single functional bookkeeping measurements:

| Configuration | CPU,s | Wall,s | Peak working set,B | Peak pagefile,B |
|---|---:|---:|---:|---:|
| Plain | 0.078125 | 0.10901750007178634 | 8171520 | 4767744 |
| ASan | 0.25 | 0.29899889999069273 | 33300480 | 311574528 |

These short, quantized runs use coupled GL/LTCG versus ASan configurations. They are not an A/B performance experiment, isolated sanitizer cost or speed claim. Full startup, warm actors, complete E0035 ASan graph/equivalence, complete hook lifetime runtime, campaign and full active server tick remain unaccepted.

## Reproduce the component proof

On Windows with the accepted MSVC x86 toolchain and installed original Main, use fresh output directories. The runner permits descendants of the accepted parent only while production src remains exactly5bb7; changed source requires a separately reviewed baseline. Do not rewind the automation branch.

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
$py = 'C:\Users\Administrator\AppData\Local\Programs\Python\Python315\python.exe'
$gameMain = 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main'
& $py -B tools/tests/run_gsc_native_capability_test.py --build-dir build/native-game-runtime/iteration-0037/components/plain --build-only
& $py -B tools/tests/run_gsc_native_capability_test.py --reuse-build build/native-game-runtime/iteration-0037/components/plain --main $gameMain --output build/native-game-runtime/iteration-0037/functional/plain
& $py -B tools/tests/run_gsc_native_capability_test.py --build-dir build/native-game-runtime/iteration-0037/components/asan --asan --build-only
& $py -B tools/tests/run_gsc_native_capability_test.py --reuse-build build/native-game-runtime/iteration-0037/components/asan --main $gameMain --output build/native-game-runtime/iteration-0037/functional/asan
```

Historical exact directories are intentionally non-overwritable. For another run choose new paths. Original inputs are privately extracted with before/after hashes and unconditional cleanup. Reproducer/helper bytes, exact manifests, commands, emitted dependencies and process logs are retained through [the raw index](packed/raw-index.json). Collection has71 lossless records/3370657B in one container and15 opaque build-artifact hashes. Collection alone is not functional acceptance; [independent readback](final-audit.md) supplies a separate review.

Production source is unchanged, so there is no new four-module build/archive. The accepted E0038 ZIP was verified by CRC, SOURCE_SHA, all four binary hashes and exact eight-member inventory:3574935B, SHA256 `e803345d1e172b9ea68c99fb3ed132f927139427e95cc2a724a6d701556a08e7`. [Prior package receipt](prior-build-receipt.json)

Next: establish original randomfloat getter/FPU/projection behavior against the existing rounded numeric kernel before designing an isolated general scalar capability with genuine shared RNG/owner semantics. Independently reconstruct magicbullet getter/weapon/vector/trace/damage contracts from its actual retail entry before implementing a real host. No original GSC, preflight guard, client/shared interface, Pathfinder or 50ms/20Hz cadence is changed here.
