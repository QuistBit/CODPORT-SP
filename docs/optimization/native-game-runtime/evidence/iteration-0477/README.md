# E0479 · Body animation outlives the Actor

Parent d868c7bb0d9c023b3c1f8d2d829a06ae250498f9. [Question](QUESTION.txt) and [input hashes](BUILD_INPUTS.json). This component extends E0478 on the same private inputs. Active source and the E0471 candidate remain unchanged.

## What survives conversion

The next type-13 handler with no parent sets a new deadline. Animation work already happened earlier in the frame. Clearing the outgoing tree at the wrong point would erase the animation belonging to the surviving entity.

[original.py](original.py) runs four conversions with one occupied body row. Slot 40 is evicted and slot 144 survives. GAME reaches the original ENGINE dispatcher at 0044A2F0 through a controlled argument bridge. The model-creation response supplies DObj index 3 and the second region. We now execute services 94, 146 and 105 on actual ENGINE code. This supersedes the controlled nested-lookup experiment for these services.

| Point | Result |
| --- | --- |
| 94 at 004310F0 | The server index clears. With a client reference, the old object remains bound. Without one it detaches immediately. The argument after the slot was zero in both releases. |
| 146 at 00431150 | The previous client association is released and the current server index becomes the client index. Before 105 both views of slot 144 contain 3 and both views of slot 40 are empty. |
| 105 at 0047DC00 | The evicted body's tree, now in the Actor bank, loses its child and then root via 0047DB20. The live count falls from three to one. The two region references and a registration reference each decrement once. Both regions lose their reference words. The allocated tree header and definition survive. |
| 123 then 122 at 17100 | Preparation copies the surviving row's phase 0.25 and cycle 4 into its previous fields. Step runs with the same DObj. The sample is a controlled root with no advancing clip. |
| 2001EF10 to 2001CBC0 to 2004E780 | The +119 flag chooses the trajectory path. With type 8 and +294 clear the due callback sets 17150. No Actor or Sentient is attached. The six pose cells stay unchanged. |

The frame reaches stage 7 again. An extra same-slot visit produced no second handler call. In another case the first step returned a controlled partial result. The scheduler ran before the real step and the handler ran once. That case tests the response to a partial result. It does not show production of a partial result inside ENGINE.

[REFERENCE.json](REFERENCE.json) records server and client indices in that order. Objects are presence bits for the old body, the old Actor association and the new body association. The index and region arrays describe the evicted tree. Clock words describe the surviving root starting at +28. The old tree has two live nodes and a third absent node. Script strings and region references are controlled and never reach zero. The test restores the prior string table immediately after 105. The player and observer fixtures are removed from the following tick. Their own simulation is outside the experiment. No original assets or image bytes are included.

## Port ownership test

[fixture.py](fixture.py) extracts the E0471 GAME ranges recorded in [parts.json](parts.json). [probe.c](probe.c) uses real ActorGenericFresh, ActorXAnimAcquire, C1XAnimPublish, ActorGenericRetire, ActorReserveRetire and the registry lease checks. It builds a synthetic 2078-entry topology with two materialized rows, distinct previous and current phases, and one named registration. Face cleanup is counted by the fixture. The catalog inputs, entity allocation, operation scope and callback responses are controlled.

[g_cod1_body_animation.h](g_cod1_body_animation.h) moves the dense block and sparse storage into a private, generation-checked holder before generic retirement. It checks the source again after the external current-owner callback. Reentry cancels the outer operation. Active reserve, busy, stale and incomplete records cannot authorize transfer. The commit detaches the pointers and leaves the source serial and revision history intact. This matters because a sparse handle stores the tree address, row slot and generation. Resetting the serial on source reuse can make a retired handle resolve again. The test keeps a transaction open across the move to check rejection on commit, then creates another Actor at the old storage address and checks handle rejection again.

Two transfers preserved pointers to nodes, names, flags, slots and rows. Both retained the different server and client phases and registration generation. Seventeen callback cases refused, including synchronous deletion and freeing the idle pool. Cases also exercise a changed clock, catalog, topology, source generation, input, pending reserve, reentry and destination generation. The holder rejects a stale drop. Its internal addresses and raw handles must stay private. The two headers occupy 320 bytes in these x86 builds. That number excludes snapshots, checks and other work. No CPU or FPS comparison was performed.

This proposal owns GAME storage only. It does not authorize conversion, animation playback or DObj replacement. It presently requires the published generic epoch and receipt, and an external conversion owner must authenticate the exact frame, model, bindings, destination vacancy, map lifetime and outstanding readers. The compiled-map producer and the release of retained client state still need integration. No change was made to the ordinary server selector. Active notifications, save, linked movement, airborne motion, model loading and arbitrary animation advancement were not qualified.

## Reproduction

Use the E0478 private environment with iteration-0469/candidate-src and game-fields. Copy the evidence into ignored build/native-game-runtime/iteration-0477. From checkout root run original.py with fixed ENGINE, prior ENGINE and GAME paths, then fixture.py, probe.cmd plain, probe.cmd asan and check.py using checkout-relative paths. Keep Python assertions enabled. [check.py](check.py) verifies both components, all 28 observed dispatcher entries and the bank transitions. A first fixture cut omitted the closing brace of ActorXAnimAcquire. The final builds each used one translation unit, 75 local inputs and 577 existing C4102 label warnings.

Next match the selected map's actual generic resource owner and the conversion call site. Separate model replacement and spatial detach from ordinary Actor release. Reuse E0478 and these bank transitions as controls. The map provider remains disabled and E0462 still blocks preparation at maps/pathfinder:1338.
