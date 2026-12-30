# E0035 — general-profile bootstrap blockers

Read-only localization of the first development ENGINE run. Parent `6cf792c2a629955c5f2fb43f70b947c186f3d9b2`, unchanged production src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a`. No GAME fixes, flag bypasses, native runs or resource extraction were performed by this review. The [initial launcher design](launcher-design.md) remains frozen as a proposal; this document records the newly observed limits.

## Observed refusal boundaries

The retained development console is `build/native-game-runtime/iteration-0033/dev-engine/profile/main/rtcwconsole.log`. Both maps used the explicit general profile, with their own `maps/<map>.gsc` selected before `spmap`.

| Map | Exact preceding diagnostic | Boundary |
|---|---|---|
| Training | `[GSC R77] load/preflight failed: line 350: unresolved/unsupported native expression call randomfloat` | `GscTestPrepareBeforeBsp` returned false; g_spawn converted it into `CoD1 early program preparation refused` |
| Burnville | `CoD1 early actor program prepass refused: early actor module declaration is outside supported canonical domain` | Actor module declaration prepass, before program preparation and BSP entity construction |

Training reached real mode43/AI/Actor/delete host selection, but not a prepared program. The [preflight error formatter](../../../../../src/game/cod1_gsc/gsc_fixture.c#L3711) reports an unresolved expression and source line. This receipt does not identify its source module or failing operand; it does not prove that `randomfloat` is universally absent. Mode40 supplies a real dynamic-randomfloat host. The narrower general profile omits other previously selected Training capabilities, so assigning the failure to exactly one omitted selector would require additional evidence. [Actual mode40 creation](../../../../../src/game/gsc_host/g_cod1_gsc_test.c#L808) · [Spawn failure propagation](../../../../../src/game/g_spawn.c#L1210)

Both servers shut down before `SS_GAME`. Consequently [SV_GameCommand](../../../../../src/server/sv_game.c#L1176) does not route later private observer or graph commands into GAME. The console records unknown commands, no observer receipts, and then the explicit completion marker. Strict parser rejection is correct. Neither natural exit nor completion marker proves a successful observer observation; absence of these receipts alone does not localize an ABI defect.

## Burnville static localization

A metadata-only read of original `pak4.pk3/maps/burnville.bsp` used the actual BSP59 header layout, entity lump 29 and classname declarations in entity order. No BSP, GSC or extracted payload was saved. Source [Cod1ActorPrefixPrepassClassname](../../../../../src/game/gsc_host/g_cod1_actor_bootstrap_host.inc#L388) recognizes the actor prefix case-insensitively, then [Cod1ActorPrefixAddModuleName](../../../../../src/game/gsc_host/g_cod1_actor_bootstrap_host.inc#L371) accepts only a lowercase `actor_` prefix and suffix characters `[a-z0-9_]`, with length and module-capacity bounds.

The first declaration rejected by that static predicate is `actor_ally_airborne_BAR_82nd`, at zero-based classname/entity-census index 2000, after nine distinct accepted actor module suffixes. The runtime error does not print that classname. This is a source/asset localization, not a new native trace of its exact failing input.

| Metadata | Training | Burnville |
|---|---:|---:|
| actor_* classname occurrences | 11 | 122 |
| Distinct raw suffixes | 3 | 12 |
| Distinct ASCII-lower suffixes | 3 | 12 |
| Collisions introduced by ASCII lowercasing | 0 | 0 |
| Distinct lower suffixes exceed module capacity 32 | no | no |

Burnville's only suffix outside the lowercase domain is `ally_airborne_BAR_82nd`. The original module exists with exactly this spelling in `pak5.pk3/aitype/ally_airborne_BAR_82nd.gsc`, 2101 bytes, SHA256 `014f371bd117b38feef229604aa14ec6a6826e19683c4c85de111b976a2bb9d7`. No separate lowercase ZIP member was found. This is an original input/domain mismatch, not a missing file that should be replaced or synthesized.

Burnville BSP SHA256 is `a137d5e9c0ba09b592aa45dc4ed87e278aba3388e28b56b2ef1f1e0a82c51c84`; its entity-lump SHA256 is `9e98000c855cd0a8fde54b07aedd3f66fdb34c6462751a457bf9099915a4cf22`. Training BSP SHA256 is `578de844172916ab49949bb3ccadd67eeaf2589e7ce800d320116d22d0aca665`; entity-lump SHA256 is `a677830c51a97a29528adc9af30391bad895f57b900c1608df9c7b48ad6a8623`.

The existing [filesystem hash](../../../../../src/qcommon/files.c#L371) lowercases paths; [packed lookup](../../../../../src/qcommon/files.c#L1247) uses the case/separator-insensitive `FS_FilenameCompare`. This supports investigating a general source-aligned module-identity correction. It does not by itself prove that lowercasing every internal module string preserves VM imports, function identities, duplicate detection and ownership. No correction was implemented here. Distinct module count is also separate from placed actors, spawners, simultaneous Actor capacity and later constructor admission; the 122 declarations are not proof that all could become live actors at once.

## Justified next attempt and limits

A separate run may use the **unchanged existing E0029 Training reference profile**: original Training features enabled, with the established dedicated overrides `g_cod1CampaignProfile=0`, `g_cod1GscClientStartup=0`, `g_cod1GscGraphStartup=2`, original root `maps/training.gsc` and simulation 50 ms/20 Hz. This selects existing source-owned capabilities and original resources. It is not a new production special case, reduced actor model or GSC edit. The historical [E0029 graph receipt](../iteration-0027/graph-smoke.json) provides an independently known input baseline; a new observer run still has to verify its own module identity, receipts, read-only extent and forwarding.

Burnville should retain its explicit general profile and exact refusal. The launcher must label these as different input profiles, set all profile values before each `spmap`, and avoid silent Training carryover. A successful reference observer plus a preserved general-map blocker is a bounded bootstrap/observation proof under the [pre-native acceptance](acceptance.md), not campaign-wide warmed authority or a completed solution restricted to Training. If the second attempt fails, its failure remains evidence; no positive result is assumed here.

A potential subsequent production task is general actor-module canonicalization, preceded by all-campaign original classname/module census, duplicate/capacity analysis, source identity/FS contract proof and finite actual VM/ENGINE tests. It must preserve interfaces, resource/owner fences, original script bytes and non-admitted input refusals. The present iteration must not bypass the prepass, rename assets, raise capacities, fake Ready or skip preflight to obtain a positive observation. Full campaign/player/startup and actual warm-provider cost remain open independently.
