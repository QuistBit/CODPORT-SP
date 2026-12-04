# E0070 / iteration0068 — coordinated declaration core

Parent `a470bcc8f6d363a28b1ed7c6b01de5f57449eb53`; production tree changes from `0fe962e5eb7495f8727f177ddc42b0a228895658` to **`9de55ebd944ecd6087e931dac8e3ba4a5518515b`**. NGR-0117B4D2B3A is component-accepted; GAME producer activation and broader Actor integration remain open.

## Production result

The E0069 phase contract now has a real same-Program producer and Session consumer. Capture selects namespace-sensitive parsing before compilation. After successful whole-graph link, Session obtains the canonical declaration set from retained compiler metadata, acquires catalogs through a copied provider, copies before releasing borrowed inputs, parses actual production catalogs and publishes the owned set before Runtime preparation. Sources are not compiled twice. Pending metadata cannot create Runtime; missing leaves and stale owners remain refusals.

The new opt-in path supports the existing independent whole-retained profile and1..8 canonical declarations. Unused directives remain required under that policy; duplicates collapse in declaration order. Zero/ninth/noncanonical declarations fail closed. Function-admission/turret/training-rig compositions are intentionally not granted. Existing explicit/legacy paths remain available. No original GSC, client/renderer/Pathfinder, simulation frequency or Actor behavior is changed. [Interface/lifetime contract](INTERFACE_PATCH.md), [separate source patch](server-interface.patch), [source review](source-review.json).

## Verification

**192 accepted namespace groups:** unchanged legacy suite52 plain +52 ASan, new suite44 plain +44 ASan. Both configurations agree on copied case metadata. New cases cover two catalog contexts and `#animtree`, declaration dedup/order/unused directives, capacity and canonical-name refusal, copy-before-release, partial multi-catalog failure, read0/read2 leases, request mutation, release reentry, retirement, changed required catalogs on reload, wait cancellation, root/explicit exclusions and exact pending/mismatched-publication guards. The new authored main reuses the existing namespace harness and compiles all three whole production GSC TUs. It uses authored resources and claims no genuine GAME authority. [Plan](required-declarations-plan.json), [results](component-summary.json).

Existing `gsc-compare`, `gsc-value`, `gsc-storage`, `gsc-frame` also pass once. ENGINE/GAME/CGAME/UI and static dependencies compile/link successfully; all four PE x86 binary hashes, commands, header contexts and changed-source compiler copies are recorded. GAME has60 compiler Source records. Component ASan covers the main and whole GSC TUs, not GAME/retail code. Six inherited production warnings and one inherited namespace-test conversion warning per component configuration are retained explicitly. [Build/config/artifact proof](build-summary.json), [final readback](final-readback.json).

The first new-suite attempt used a lower-profile Runtime constructor in its direct pending-guard test and was corrected to the matching public constructor. Later two existing cases were strengthened for partial failure and changed-graph reload. An authored CRCRLF transport mistake produced C4335 and was normalized. The final driver also accepts descendants of the recorded parent, so reproduction works after publication. Production source did not change between these test versions. Final acceptance uses only legacy-plain/asan and automatic-plain/asan-v5; failed/preliminary receipts and authored source versions remain private. [History](authored-test-history.json).

Reproduce on Windows/MSVC x86 using fresh directories:

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
python -B tools/tests/run_gsc_required_declarations_test.py --build-dir build/native-game-runtime/iteration-0068/repro-auto-plain
python -B tools/tests/run_gsc_required_declarations_test.py --build-dir build/native-game-runtime/iteration-0068/repro-auto-asan --asan
python -B tools/tests/run_gsc_declaration_namespace_test.py --build-dir build/native-game-runtime/iteration-0068/repro-legacy
python -B tools/tests/run_native_game_runtime.py --build-dir build/native-game-runtime/iteration-0068/repro-gsc --suite gsc-compare --suite gsc-value --suite gsc-storage --suite gsc-frame --rounds 1
python -B tools/build_windows.py --output build/native-game-runtime/iteration-0068/repro-windows-x86
```

The new runner supports a descendant matching checkout and seals its actual source tree. No new `+set` activation exists yet. For later GAME acceptance preserve `+set sv_fps 20`; the existing bounded software-GL/input launcher needs an explicitly pinned candidate GAME module. Current test-engine/client-worktree binaries are not overwritten or merged. No commercial resources are included in published evidence or a new release archive.

No game was launched: the new branch has no GAME VFS caller yet, and its transaction is exercised by actual production components. This does not establish original compiler/resource architecture equivalence, original numeric behavior, real owner/Actor readiness, traversal or full Training. CPU/wall/memory records are single-run component diagnostics, not A/B or speed claims.

## Next acceptance and implementation

This changes the core architecture, so request early full Training regression at iteration69 (earlier than normal70–72), using the newly pinned GAME build and existing approved test engine/input tooling. State remains full-attempt/pass null until a real attempt occurs. This checks the ordinary game path/private-layout compatibility; it cannot accept the new unconnected provider branch. Preserve any genuine blocker/partial result and continue independent work rather than rerun unchanged failures.

The next production patch is the genuine GAME VFS/provider adapter and legal early-owner selection in the supported profile, reusing the existing explicit-intake seal and cleanup. Do not activate through fake readiness, widen function-admission/turret permissions, or insert a fixed Training catalog bundle. If the real caller requires another profile, record that exact composition dependency before extending the protocol. Retain four remaining D3 sites as independent work. Cadence is development68/count4 since64; normal window70–72 stays recorded, with early69 due. E0066 stance/jump and E0070 GAME integration remain pending.
