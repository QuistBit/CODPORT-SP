# E0042 / iteration0040

Parent `ac7b9d0a6a82ebc449d5b745267b75c85d546305`; production src-tree `73dc8ae6befdfcec9b1cdab81f223295b60dd173` is unchanged. This stage adds a bounded actual GAME RNG-owner component and completes source/lexical GetMoveDelta admission localization. No production, client, Pathfinder or original GSC edit.

[Decision](decision.json) · [Component results](component-summary.json) · [Protocol](protocol-summary.json) · [Public source/ABI/object boundary](rng-source-boundary.md) · [Finite case plan](rng-owner-plan.md) · [Pre-native review](rng-fixture-source-review.json) · [GetMoveDelta findings](delta-admission.md).

## Reproduce the actual owner component

From repository root, with the retained E0041 production build and published object inventory present:

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
python -B tools/tests/run_gsc_game_rng_owner_test.py --build-dir build/reproduce/rng-plain
python -B tools/tests/run_gsc_game_rng_owner_test.py --build-dir build/reproduce/rng-asan --asan
```

Reuse syntax is `--reuse-build DIR --output FRESH_DIR`. The runner refuses changed sources, generated inputs, public header generations, tools, binaries or any of the sixty accepted GAME objects. Its exact compile/link commands and actual main Source/Include readsets are retained in the manifests. The factory uses the actual public constructor signature and host types; it does not replace Session bodies.

The E0041 objects are matched to committed opaque-inventory SHA pins and actual sixty-TU build contexts54/5/1. This stage compiles only two new test mains and performs two links. `/MT` matches the reused GAME objects; `/LTCG` re-emits their `/GL` inputs in the standalone executable. Plain main uses `/GL`; ASan main does not. Sanitizer coverage is guaranteed for the new main, not all GAME bodies or the original DLL. This is actual production source/object evidence, not execution of an instruction-identical E0041 GAME DLL image.

The public initialization cut is actual dllEntry, EntityMapBegin, the authentic trap_Cvar_Register g_gametype row with a typed diagnostic ENGINE reply, and RngOwnerBegin. No private owner state is inspected or seeded. The owner itself obtains the complete DWORD from the declared clock service. Main compilation asserts the public Win32 cvar layout and shared legacy syscall prefix. Unexpected ENGINE imports fail.

Both configurations passed29 cases:15 primitive rows and seven Session cases in each legacy/stack executor. Per child,43 observed RNG transitions come from40 accepted public API calls:37 Draw15 and three DrawPair. There are16 diagnostic adapter commits,19 public API refusals,18 adapter callbacks and ten VM result values. Across both children:58 cases,86 transitions,80 accepted API calls,32 adapter commits,38 refusals and20 VM values. [Exact ENGINE import counts](engine-import-summary.json).

The known seeds/epochs/import sequences and every returned draw are independently checked in Python. Fraction/rational float32 projection and existing integer projection check VM values. A following public draw witnesses alias non-consumption, Session replacement without reseeding, refusal before delegation and committed late reply/cancellation failures. Cold/unready refusal rows check output sentinels, policy, latch and import facts; retained private state after irreversible retirement is not directly observable.

Actual GAME level time remains0/restarted0 and MapEntities remains unavailable. Diagnostic Session logical time0/50 is independent of that cold context. The entity/query/output services are diagnostic; this adapter is not the static full GscTestRandomFloatSame live host. GameInit, MapReady, actors, world startup, original ENGINE getter/coercion/ambient FP, campaign completion and a full active tick are not accepted.

Protocol checks passed40 malformed-output refusals, six exact generated-local header/factory/manifest restores and two CLI exit2 children. No GAME object, production source or original resource was mutated. Cross-config semantic records are equal after removing only source.build_id, source.configuration and source.harness_sanitized.

The reproducer is deliberately bound to the verified E0041 GAME object set. After a later production edit, relink this regression against a fresh verified GAME build and update its object provenance; passing an old executable cannot qualify changed GAME code. No new gameplay ZIP was needed. E0041 SOURCE_SHA ac7b9d0, archive3691032B/SHA2566646d0ad4de9658c4cd74ce2a93a48aa8a2b1e01d3545491e4061975bdece48a remains the source-identical four-module reference.

## GetMoveDelta continuation

[All-archive census](delta-census.json) and [independent lexical crosscheck](delta-census-crosscheck.json) cover16 original PK3,809 effective GSC keys and83 winning ATR keys. Eleven lexical call candidates occur in nine modules; three literal sites use two names found in the existing21-resource provider. Eight dynamic argument domains are unproved. Metadata presence is not decoder acceptance or runtime coverage. Original hashes are unchanged; resource/script payloads are not published.

The handler exists. Generic namespace selection requires root-map execution state; root-map plus ordinary Actor startup is rejected without composed map Actor capability, whose broad arithmetic conflicts with the new scalar lane. The old non-map selector is tied to three Training catalogs. Flag-only reuse and the Training shortcut are therefore rejected.

Next is an independent copied declaration namespace with a real current certificate and preserved Actor admission/start lifetime. Existing parser/storage and Program/Runtime namespace identities may be reused; old root-map/cohort/currentness guards remain. Then establish actual required catalogs and dynamic leaf value flow before provider/runtime admission. No fake clip IDs, zero deltas or fabricated Actor/MapReady grants.

Whole-child CPU/wall/memory are functional bookkeeping. No speed experiment, native-handler cost, original timing equivalence, FPS or full-tick claim. Simulation remains50ms/20Hz; automation remains ACTIVE every30minutes.

[Lossless evidence](retention-verdict.json) · [Independent final readback](independent-final-readback.json) · [Validation](validation-summary.json).
