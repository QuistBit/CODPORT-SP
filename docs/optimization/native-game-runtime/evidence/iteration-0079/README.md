# E0081 — original numeric GetFloat and typed randomfloat

Iteration79; parent `804e5d63dbc7bd09ec3a0a0f1f7362374f8f7ebe`; agreed base `be32540c857f6b099eade25f843065263eb19c6b`. Frozen production src-tree `f0e27f7e04a1c5e4d28dd34f01169ed2a4130ab7`. [Original contract and span hashes](original-getfloat-contract.json) · [commands, builds, dependencies and process accounting](validation-summary.json).

## Evidence and production change

E0080's actual102-pointer original GAME API binds index4/slot0x200e9948 to ENGINE GetFloat0x00469e10. Closed GetFloat, CastFloat0x00463120 and error dispatch0x00462ec0 were reviewed from the pinned private mapped ENGINE image. GetFloat addresses an8-byte temporary argument cell, requires index<inparamcount, calls CastFloat and returns the resulting float in ST0. Tag4 is already float; tag5 loads signed int32 exactly with FILD, stores binary32 with FSTP and retags the temporary cell4. Declared rounding control determines the integer conversion; x87 PC24/53/64 does not change it. Type/missing errors call an error service, not an authorized zero/no-op success. The separate string/CRT path exists in the original and is outside this numeric implementation. Ambient original FP controls and full nonlocal error/CRT semantics are not inferred.

Five GAME-private production files implement this numeric boundary for the already explicitly selected typed float32 randomfloat profile: integer-only bit conversion, matching Program literal admission and actual Runtime consumer. Both use the copied declared RC. Dynamic signed32 values include INT_MIN safely; lexical cases not already represented as exact int32 stay outside admission. No compact Value size, shared/client/host ABI, allocation or borrowed argument mutation changes. Legacy exact-dyadic/source constructors retain their previous domains. RNG request/commit identity, error-before-draw, reentry/ownership and finite bound safeguards remain in place. No GSC edits, client/renderer/Pathfinder/Master edits or simulation-frequency changes.

## Verification

- Actual original numeric CastFloat helper:12864 calls PASS, authored int32 edges/random values and float payloads, PC24/53/64 × four RCs × two cells. Integer conversion bits match; tag/payload changes and untouched neighboring cell checked. Host x87 state restored and CW/MXCSR invariant checked. Only statically call-free position-independent tag4/5 paths execute from a private217-byte slice; wrapper static only, no string/error/external call path or full image startup. Source contains no original payload.
- Real whole production VM + Session:116 cases per plain/ASan configuration, both control/stack executors,232 total PASS; plus existing exhaustion, invalid-domain and selector checks. New integer513 literal/dynamic/wait-resume and16777217 PC/RC cases exercise the real consumer. Old default refusal513, host/reentry/current-operation/no-draw guards remain checked. Whole GAME DLL is not ASan instrumented.
- Standard MSVC14.52 x86 ENGINE/GAME/CGAME/UI build PASS. All five changed production files byte-equal isolated compiler snapshots; actual Source/Includes confirmed for affected VM/Session TUs. GAME exports remain dllEntry/vmMain. Existing warning totals unchanged:GAME2090(including2070C4102),CGAME5,ENGINE10,UI0,botlib16,renderer13.
- One changed-dependency genuine early GAME probe, dedicated1 with proven E0029 ENGINE and fresh GAME: exit0, no timeout, reaped;7.6009052s wall,6.890625s process CPU. Provider selected; all three completion markers present;16original PK3/runtime pins unchanged. Previous E0048 RF1/randomfloat:516 refusal absent; next failure is unresolved/unsupported native expression **getanimlength, line24**. Console does not qualify its module, so none is guessed. No automatic ATR resources/postlink publication, actual randomfloat draw, Actor/world startup or gameplay is accepted. Same probe is not repeated until this changed frontier is addressed.

Private harness attempts retained: preferred-address helper allocation collided and failed before original code execution; accepted helper uses only proven relocatable numeric paths. Python/Windows child environment lost an injected empty Git config value; private supervisor transport was corrected and original immutable parent ancestry/control receipt checks preserved. These are harness failures, not observed production regressions. Successful suites were not broadened/repeated without a source or harness dependency reason.

## Builds and reproduction

GAME4026880B SHA256 `10e63f080aaf7931932fb847732a6aba384066e9e957ac0218435144951c3df8`. The summary records all four binaries, compiler/linker hashes, source dependencies, isolated runtime, complete +set settings and exact commands. Standard build: `python tools/build_windows.py --output build/native-game-runtime/repro-e81-windows` from the agreed x86 Native Tools prompt. Component commands:

```powershell
python tools/tests/run_gsc_float32_randomfloat_test.py --build-dir build/native-game-runtime/repro-e81-plain
python tools/tests/run_gsc_float32_randomfloat_test.py --build-dir build/native-game-runtime/repro-e81-asan --asan
```

Original numeric oracle: use the locally retained E0080 `ENGINE-memory-image.bin`, SHA256 `16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375` (not a retail disk PE or the decoder derivative). In a fresh private build directory, authenticate that SHA first; generate `getfloat_engine_oracle_build.h` with `ENGINE_IMAGE_BYTES=21393408` and FNV-1a64 of the authenticated complete image as `ENGINE_IMAGE_FNV UINT64_C(...)`. Compile `tools/tests/getfloat_engine_oracle_test.c` with `/std:c11 /O2 /Gy`, include `src/game/cod1_gsc` and that header directory, link `/OPT:REF /STACK:8388608`, then pass the private image as the sole argument. Exact executed compiler command/header method and pinned tools are retained in the summary/private iteration0079 oracle.py. Expected marker: `GETFLOAT_ORACLE passed calls=12864 digest=16553363880815924444`. No raw original image/header payload is published.

CPU/wall/peak memory are functional process diagnostics, not GAME tick cost or acceleration. No performance A/B was needed: this is correctness/architecture restoration. Whole build accounting is explicitly supervisor-only and excludes compiler descendants. No new release/archive/download service for this bounded change.

## Acceptance and next step

Numeric typed GetFloat/randomfloat component accepted; original early graph's former integer gate no longer observed. B4B2 is partial: strings, ambient policy, other numeric consumers/full original VM remain separate. Genuine provider postlink and campaign remain pending.

Next **NGR-0117B3B2L**: qualify the actual getanimlength:24 module/call and existing Program/Session selection order using this saved graph/console and accepted R233/map-length contracts. Inspect early declaration/catalog versus existing duration provider lifetime; connect the real generic host when proved. Do not invent a constant duration, relax busy/resource guards or repeat original capture/census/unchanged preflight. Existing getanimlength selectors and GAME host are the starting point, not a new test infrastructure project.

Technical79/count15 since anchor64. Full Training70–72 overdue/BLOCKED unchanged E0071 input before map; last attempt69/passnull preserved. No new full Training attempt. Numeric change joins accumulated integration acceptance; independent P1–P9 continue. World object map retirement/notify order and full magicbullet remain open.
