# E0035 graph guard census: source-only diagnosis

Production source tree: `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a`. No production, tool, binary or runtime input was changed for this census. This is a source reading after the ASan graph-preparation watchdog failures, not a sampled profile or proof of runtime progress. The failed ASan attempts do not establish complete graph acceptance; absence of an ASan diagnostic before timeout does not establish sanitizer correctness.

The inspected outer call chain is `G_Cod1GscTestGraphCommand` (g_cod1_gsc_test.c:2094/2098) -> `G_Cod1GscTestGraphBeforePlayer` (:2066/2081) -> `G_Cod1NodeGraphStageMap` (g_cod1_node_graph_stage.inc:161) -> `Cod1GraphStageBuildImpl` (:125) -> `C1DP_GraphLoadV7` (g_cod1_dynamic_path_graph.h:93) -> `C1DP_GraphBuild` (:34/55). StageMap has no retry loop. The graph builder admits count<=2048 and attempts each node once. `C1DP_PlaceCandidate` (g_cod1_dynamic_path_place.h:12) requests one floor trace and, conditionally, one clearance trace: at most two trace callbacks per node. These finite outer bounds do not rule out a defect or exceptional cost in a transitive callee.

For the ordinary pre-player branch (no late-cohort pin), one successful placement callback has the following explicit entity-table passes:

| Source operation | Whole-table passes |
| --- | ---: |
| `Cod1GraphPlaceImpl` (:80) calls `Cod1GraphAcquireCurrent` before and after the trace. Each acquire (:52/59) calls WorldCurrent twice; each WorldCurrent (path_entity_registry.inc:382) calls WorldReady and then scans its saved rows. | 2 x 2 x 2 = 8 |
| `Cod1PathQueryTraceImpl` (path_entity_registry.inc:309) calls WorldReady before and after its actual ENGINE trace, and separately snapshots then checks the entity table. | 2 + 2 = 4 |
| Total explicit table-loop opportunities per successful placement trace | 12 |

Using the plain Training receipt's 199 nodes and the observed pre-prepare entity_count233 as conditional inputs, the placement-guard subtotal is at most `199 * 2 * 12 * 233 = 1,112,808` entity-slot loop iterations for an unchanged successful cohort. This is **not an observed call count or CPU measurement**, not a whole-GraphPrepare work bound, and not 1,112,808 fully processed live entities: inactive slots short-circuit. Additional setup/final/publication checks, prepared-node/script validation, nested allocation/actor/provider predicates, memory comparisons, ENGINE collision work and instrumentation costs are outside this subtotal. Any lifecycle change can refuse a check early; the arithmetic assumes the same admitted 233-slot world throughout the successful path.

`Cod1NodePreparedRefs` (g_cod1_node_prepare.inc:20) also scans all prepared nodes and validates each cached script inside every prepared-current check. The plain receipt reports20 BeginRefs; repeated validations are plausible cost multipliers, but no frequency or duration was observed in the timed-out ASan run. `g_cod1OptNavProfile` (graph_stage.inc:141) emits its existing inclusive summary only after StageBuild returns, so a missing summary supplies no intermediate progress evidence.

ASan plus removal of LTCG differs from the plain build, but this census does not isolate either as the cause. The next causal step requires obtaining a stack/progress observation while the process is still alive and binding it to the exact module/map/command phase. There is no basis here for another blind timeout retry, disabled checks, new flags, or a full ASan graph PASS claim.

Raw source-byte pins used by this reading:

| Path | Bytes | SHA-256 |
| --- | ---: | --- |
| `src/game/gsc_host/g_cod1_gsc_test.c` | 188923 | `e63f50ae92ceff0c905e3cf726bb065b0d7d3b431e51602d7a4c2e3a41ad9fcf` |
| `src/game/g_cod1_node_graph_stage.inc` | 34060 | `ecd4132a8f63f2978d523d9c6a35f98306766206a7095c79e58a590b7c08c616` |
| `src/game/g_cod1_dynamic_path_graph.h` | 9755 | `4015e98f499d320e766d27006038216c7855f4c508dc79dc149a11eb0ac2ede5` |
| `src/game/g_cod1_dynamic_path_place.h` | 1824 | `86ba9fd5c7e44b315896c1d26f3809a8cbeab962bf20f6a19398386e0dc408b6` |
| `src/game/g_cod1_path_entity_registry.inc` | 28431 | `6e64b5c0033aeb502089e6addf9fc7e8faae9b2d084f12009249ee590d87dd20` |
| `src/game/g_cod1_node_prepare.inc` | 6339 | `a8f956f0f032a33d097694da1c79a0438dcadb27f817255a35b0456b18350762` |
