# E0478 · Full pool and the lifetime of the old tree

Parent b95e10f53014b7d5e4251807c6139455f72d7bda. [Question](QUESTION.txt) and [input hashes](BUILD_INPUTS.json). This is an isolated comparison of the supplied GAME and the E0471 candidate. The active runtime is unchanged.

## The two entities have different lifetimes

In ten controlled conversions, slot 144 survived with next Think at 17100. Nine full tables required releasing **another** entity. The original does not dispose the incoming Actor's tree on that path.

[original.py](original.py) extends the pinned E0477 two-frame experiment. At conversion entry it supplies existing bodies and player coordinates. The original 2004CCA0 stops at the first free row. Otherwise the first strictly greatest squared distance from the player's current position wins. It uses three stored float differences and one float score. A candidate at (4096,1,0) tied (4096,0,0) after rounding. Adding a third coordinate of 1 advanced the score by one float step and changed the selection. Capacities include 1 and 64. The hole case intentionally places the first free row after an occupied row. Static 2001E060 also clamps capacity to 1..64 and releases the excess rows on shrink. No dynamic resize was run.

| Point | Observed state |
| --- | --- |
| 20046200 on the selected body | Unlink service 67, then 94 for the old slot. The old row still resolves the old tree. |
| 20046314 | Deferred entry exists. The old row and entity are still present. |
| 20046472 to 200464C0 | The row contains -1 before entity storage is cleared. |
| Return to 2004CDA3 | Old entity inactive, +98 incremented, slot appended to the free list. A pre-existing tail was preserved in one case. |
| 2004D66D | Before death notification the selected row owns the incoming tree and slot 144. The Actor bank holds the old row's tree. |
| 200448F0 | Service 94 for slot 144 now resolves the incoming tree. Model creation received that same tree. |
| After stage 7 service 146 | 2001FA37 calls 20046A00. Deferred services see the exchanged identities. The counts return to zero. |

The engine boundary deliberately performs a synchronous 20044860 lookup during service 94. All 19 lookups returned the expected identity. This shows what a reader can see. It does not show that the shipping ENGINE makes this nested call. In eight ordinary evictions service 105 receives the former row tree, already in the Actor bank. In a separate synthetic +2C0 case services 105 then 90 receive the separate identity. These service numbers establish ordering and arguments only. Tree sentinels, root motion, model indices and traces are controlled. No actual assets are disposed.

[REFERENCE.json](REFERENCE.json) stores marks as PC, row tree, row entity, bank tree, old +98, in-use byte, count at 202DE5D0 and count at 202DD5CC. Drain records hold operation, argument, bank tree, row tree and the two counts. Distances and positions are float bit patterns. [check.py](check.py) verifies the events, marks and terminal state.

## Why ordinary release cannot implement conversion

The port has two relevant storage paths. We exercised their production bodies separately. [fixture.py](fixture.py) extracts the byte ranges in [parts.json](parts.json). [probe.c](probe.c) and [server.c](server.c) connect the GAME and server calls directly in a component.

* In GAME, a dead but allocated Actor still passes the lease check and fails the linked-and-alive check. ActorGenericRetire ignored a stale generation. For the matching owner it cancelled a busy generic operation, returned the nodes block to the idle pool and destroyed the allocated XAnim slots. The test used a one-node instance and controlled face and reserve callbacks. A normal release would lose these records before body publication.
* The ordinary server CDT_Select path explicitly rejected both active spatial Actor and SVF_CASTAI inputs in all three sessions. Only an ordinary entity control was eligible. The direct GAME to server bridge uses the same synthetic key in two separate tables. It tests lease, reentry and disposal behavior. It cannot grant an Actor access to that selector.
* For that control, freeing the DObj removed the server owner immediately. The client retained the old region until SV_Cod1TransferEntityTrees, which disposed the queued tree. A retained history reference kept the immutable model alive. By contrast, a same-key non-null model replacement preserved the owner, gave the server a cleared bank and retained the previous client bank until transfer. This is a candidate building block. It does not solve changing the owner key or moving an Actor tree.
* The tests also rejected a stale server generation, nested GAME free and a model operation in progress. A controlled GAME allocation change on return prevented publication over the replacement. Resource validation was controlled, playback and assets were null, script disposal and final model destruction were outside this test. The component calls the transfer function directly. The real caller in sv_cod1_frame_work.inc requires completed physical frame ownership. No partial-frame transfer was introduced.

[g_cod1_body_pool.h](g_cod1_body_pool.h) proposes only the selection and vacancy checks over a stable, prevalidated pool. It carries full entity references, rejects a changed incoming generation or changed row tree, and makes no live writes. It assumes valid unique bindings, finite bounded world coordinates and an external table owner. The vacancy check alone cannot certify eviction or callback lifetime. The header supersedes the free-only selection limit of E0477 for comparison. No runtime patch is active.

## Reproduction and limits

Keep the E0477 environment, its private engine and GAME inputs, iteration-0469/candidate-src and game-fields. Copy the evidence into ignored build/native-game-runtime/iteration-0476. From checkout root run original.py with fixed ENGINE, prior ENGINE and GAME paths, then fixture.py, probe.cmd plain, probe.cmd asan and check.py using checkout-relative paths. Keep Python assertions enabled. Both final x86 builds used two translation units, 84 local inputs and 577 existing C4102 label warnings each. The initial extraction missed a closing brace. Adding actual Actor retirement and selector checks required correcting playback declaration order and including the original marker header. The final receipts supersede the shorter control. Both builds matched 85 scores and all ten choices. No performance or live map claim.

Next bind the actual GAME generic and XAnim owners before retirement. Determine which state must survive by observing the following kind-13 tick and the deferred service consumer. Require a real allocation and resource owner, preserve the client view until completed transfer, and handle changed references without borrowing script-model authority. E0462 still blocks preparation at maps/pathfinder:1338.
