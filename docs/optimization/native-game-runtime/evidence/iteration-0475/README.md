# E0477 · Who owns the entity after Think returns 2?

Parent 55dd148a6dde21180ed5170e5b337d2b9bd99f57. Component only. The E0471 candidate and active branch source remain unchanged.

## Answer from the original

The actor and sentient allocations retire. The **entity survives**. In twelve controlled runs slot 144 was still in use at stage 7, with kind 13, trajectory type 8, handler 1, field +1C4 equal to 2 and deadline 17100. Current time was 17050. The tree from the Actor bank became the tree found for that entity by 20044860. The free row's previous tree went back to the Actor bank.

[original.py](original.py) extends the pinned E0476 two-frame experiment. The synthetic script finishes after a real queue wake. Original GAME executes the conversion from 2004D4D0 through the caller and stage 7. We supply the player, pool and reference fixtures at finish and vary pose inputs at conversion entry. The motion and trace services retain the E0476 controls. A controlled model index and a dummy model identity permit one create request. There is no live model or DObj in this experiment.

| Boundary | Observation |
| --- | --- |
| 20059510 to result 2 | Team cleanup changes observers and releases the node before conversion. |
| 2004C550 | The six pose cells have already been captured. The script handle path posts killanimscript. |
| 2004C676 | Active Actor references have changed. Both entity back pointers are still present. A second team cleanup runs. |
| 20072F10 | Actor back pointer is clear. Sentient back pointer remains. Entity cleanup and a third team cleanup follow. |
| 2004C689 to 2004D57B | Sentient stamp becomes -33 before Actor stamp becomes -17. Both back pointers are clear. |
| 2004CCA0 to 2004D66D | First free row 0 or 1 selected. Tree exchange and entity number are visible before death notification. |
| 200448F0 to 2004D689 | Service 94 precedes optional 92. The latter received the transferred tree and entity 144. |
| 2004D699 to 2004D6CF | Saved cells reach the row. Seven runs request support and five omit it. Link follows. |

The three calls of 20072F60 are distinct lifecycle sites. The claimed node loses both references. Its two neighbor counts change from 1 and 2 to 0 and 1. Only the zero count loses the secondary reference. A negative first index skips both. Repeated cleanup did not decrement again. This result does not qualify every claim, threat or reentrant notification path.

## Peer comparison

Each run has two live observers and a negative-stamp record whose entity remains in use. The primary observer inherits the goal. The other team loses it. Both live observers clear the first observation word and retain the second. A matching enemy clears with its deadline and decrements the departing count. Only team 2 advances the Actor +34 deadline to at least now + 500. A later existing deadline survives. The favorite reference also clears. In four records at +1100 with stride 24, matches clear the words at -4, 0 and +16. One unrelated record survives.

The active Actor scan changes the matching high half at +6FC and the word at +35C to 2047, clears +11D0 and drops the +778 pair for a matching Actor. An entity-only +77C match survives until entity cleanup. All three live entities lose +144, +F8 and ground references even though the third Actor is inactive.

[probe.c](probe.c) uses the E0471 record types and unmodified ActorRetireSentient body. That helper handles goal inheritance and the observation prefix. In isolation it leaves a matching enemy, deadline and favorite intact. This is a coverage gap in the helper. It does not establish an active gameplay defect. The original does that work **before** final retirement.

[g_cod1_actor_conversion.h](g_cod1_actor_conversion.h) projects the confirmed subset onto private records. The test composes the existing goal and observation logic with the proposed cleanup for comparison only. An integrated implementation must separate that logic from freeing the Sentient. It must own the live counters and deadline, bind contact serials, handle non-Actor observers and maintain graph, threat, entity and avoidance references. No lifetime permission follows from a numeric slot. The plan refuses full tables and has conservative alias checks. No live tree swap or eviction is performed in the port.

## Pose and checks

The proposal uses C1APR14_Active before saving disabled, start, duration, height and both pitches. Equality at either signed deadline remains active. After expiry a positive duration becomes zero while a negative exit clears start. Inactive pose requests support only outside mode 8 with entity +294 clear. Already-disabled pose keeps its start. Otherwise initialization changes start and duration, clears pitches and retains height until sampling. C compares the two pre-sampling boundaries. Python separately checks final original cells and trace counts. The C test does not run terrain or DObj callbacks.

[REFERENCE.json](REFERENCE.json) records marks as PC, two presence flags, two unsigned stamps, bank tree, row tree and row entity. Peer arrays store path, hit, +11D0 presence, avoidance pair presence, two observation words, Actor deadline, enemy presence and deadline, goal slot (-1 for absent), entity reference presence, owner slot, ground slot, favorite presence and 24 nonzero flags. [check.py](check.py) asserts all stages. [BUILD_INPUTS.json](BUILD_INPUTS.json) records raw inputs. Both MSVC x86 builds passed 12 cases, 36 peer projections and 72 stale or inactive probes each with no warnings. The first fixture cut misplaced a closing brace. [parts.json](parts.json) pins the corrected ranges. No game timing claim.

Reproduce from the checkout root with the E0476 private runtime and the unchanged E0471 candidate-src and game-fields. Copy the evidence into ignored build/native-game-runtime/iteration-0475. Use its checkout-relative paths to run original.py with fixed ENGINE, prior ENGINE and GAME, then fixture.py, probe.cmd plain, probe.cmd asan and check.py. Use normal Python assertions and the pinned Unicorn environment. No private resources are included.

Next resolve the full table and old entity retirement, DObj and tree ownership across callbacks and the actual port host after alive becomes zero. The E0462 preparation stop at maps/pathfinder:1338 still precedes MAIN. No live run or acceptance is claimed.
