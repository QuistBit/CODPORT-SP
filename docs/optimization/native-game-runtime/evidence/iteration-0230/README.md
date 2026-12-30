# E0232 / iteration0230 — captured loaded metadata contract; transplant rejected

Parent `bc82f70565309f3a91091048cecec2f5bb2d1e17`. Active src `79991b77caad96c7e8fee48d73e122eca62f3bef` / tools `1c3ae2d052ae519de08b765f8184485b6f5f9d46` / GAME unchanged. Existing configuration review full `8d7447ec05192c1983d977ce176d79d3ff8e5a6d` / src `bf20c4766bd2d5461264dae6ebf83807027c6641`,14source files, unchanged and unactivated. [Accepted E0231 review/patch manifest](../iteration-0229/proposal-inputs.json) is reused; this iteration creates no production patch.

Qualified the captured loaded-metadata entry and its real stack probe. Blind transplantation is rejected: paired incoming metadata with cold count0 stays0 in captured434760, while the current port establishes count2 and enforces its allow-list. The entry’s actual producer/wrapper role and MSS resource boundary must be established before changing admission. Existing production/review code is retained.

## Observed contract

434760 takes ordinary cdecl stack sums/names arguments. It stages checksum/name arrays in a32KiBframe, parses paired inputs and allocates copied names. Its behavior differs from the simpler referenced owner:

- With a different incoming/current count, valid staged names are discarded and the existing owner is retained. Cold0→incoming2 remains0. Empty input with an existing nonzero count also retains the old owner.
- With equal nonzero counts, each incoming checksum/raw-name pair is searched independently in the current table. Names use ASCII case folding, without slash normalization. Reordering and repeated incoming pairs can reuse the old owner; this is not ordered/multiset equality.
- If a same-count incoming pair is absent, it invokes4458a0(8), frees current names and adopts staged arrays. Three such transitions are witnessed: changed checksum, changed name and slash/backslash difference.
- Explicit425800 clears the old loaded owner/count. It is not equivalent to empty input through434760.

The initial ordered-search hypothesis predicted a replacement on reordering. The observed trace rejected it; inspection confirmed that the old-table cursor resets for each incoming pair. The corrected membership model passes all final cases. No native instruction or branch was changed to satisfy an expectation.

## Real probe and declared boundaries

13valid paired metadata traces execute complete434760(665bytes), complete425800(62bytes) and the original524810 stack probe(61bytes),788bytes total, plain+ASan. The probe performs its real guard-page touches and stack adjustment; no RET/no-op stack-probe replacement is used. Pointer retention, published contents/count, live ownership and required helper calls are asserted, followed by explicit clear. The actual unchanged current-port setter is also executed for the cold-admission counterexample and remains enabled. All tracked owners finish empty. [Plain](loaded-plain-receipt.json), [ASan](loaded-asan-receipt.json).

All39conditional instructions and all nonoperand bytes remain unchanged;27absolute operands/15call sites are rebound. Native loaded→probe calls stay original. Actual unchanged production Cmd tokenization is a declared mirrored leaf, not a full native lexer proof. Allocators/copies are tracked host boundaries; error/OOM/capacity/session cleanup and allocation costs are not qualified here. The4458a0 argument8 boundary is recorded and required; its actual live audio/resource effects are not executed or replaced in production. [Bindings](NATIVE_BINDINGS.json), [flow audit](CONTROL_FLOW_AUDIT.json).

## Corrected helper interpretation

The earlier critical-section8 label was unsupported and is rejected.4458a0 loads/calls IAT slots5333ac/533380 inside the captured mss32.dll import range53332c..53345c(76entries), and tests argument bit8. This is an MSS-backed audio-resource boundary, not a bare critical-section-index operation. Its precise flags/provider contract remains unqualified. Current public S_StopAllSounds has no flags argument; blindly invoking it would not establish equivalent behavior. [Hashed helper/import provenance](HELPER_PROVENANCE.json). Frozen OFF sound is untouched; no device/RDP/audio experiment was run.

## Acceptance decision

The captured entry cannot yet be adopted as the port's authoritative admission owner. Its cold behavior would leave the current allow-list inactive for the same valid two-pair input. The original image's count is0, and valid synthetic old-owner states are used for warm traces; this does not prove how the original runtime produces those states or reaches this entry. Native caller/producer purpose and the real MSS boundary are required before integration. Do not weaken current checks or invent an audio callback to force adoption. [Contract/rejections/G2B dependency](LOADED_METADATA_CONTRACT.json).

No production/build-input change: E0231 ENGINE1freshTU+61objects/link and3DLLs are hash-reused. E0231 referenced20-stateful/32VFS and prior90owner/170query proofs remain sufficient and were not rerun. [Source/module/archive hashes, commands and CPU/wall/memory](validation-summary.json). Test components compiled plain+ASan; there is no new whole ENGINE build, resource publication, game/transfer/peer acceptance or speed claim.

G2A diagnostic/ABI/guarded-stack contract is complete; G2B implementation is BLOCKED on the actual producer and typed MSS boundary. This does not block G3, whose native common shutdown calls the explicit loaded/referenced clear primitives. No user approval or automatic frozen-sound merge is inferred.

Reproduce in configured x86 MSVC developer environment with the existing E0231 review/object prerequisites:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0230/run_loaded.py --root . --image <private-ENGINE-image> --build-dir <fresh-output>
```

Add --asan. Next: P9M2A5G3 qualify native common shutdown at42ea13→425800/42ea18→425840 and restore explicit metadata cleanup in the isolated review from iteration0229/proposal. Map exact native/current common owner/call boundary first. Use native clear primitives, not empty434760 input: E0232 shows count-changing/empty input can retain old loaded state. Preserve direct FS_Shutdown metadata retention and current pure admission. Prepare any new ENGINE-internal header/common interface as a separate review patch, with old-count frees, no double free, repeat/empty cleanup and actual consumer component/build checks. G2B stays blocked on actual434760 caller/producer role and typed MSS helper4458a0(flags8); it is not a critical-section8 call. Do not copy its cold-admission behavior into the current setter or merge frozen OFF sound. Reuse closed native13traces/real probe/G1/query proofs unless a dependency changes.
