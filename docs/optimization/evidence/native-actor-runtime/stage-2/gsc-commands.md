# GSC animation command evidence, Stage 2

The sparse command interface is `C1XAnimCommandStage` in [cod1_xanim_commands.h](../../../../../src/qcommon/cod1_xanim_commands.h). The GAME dispatch remains in [ActorLocomotionMutate](../../../../../src/game/gsc_host/g_cod1_actor_locomotion_resources.inc). The generic actor and ordinary scripted dispatchers both enter it. The ordinary same-tick path runs before `ActorGenericClone`, validates the proposed rows and the external actor/resource receipt, then publishes the changed ordinals and their registration sidecars. The dense control and the initialization, mounted and specialized paths remain executable. [Transaction owner](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc) · [Sparse publication](../../../../../src/game/gsc_host/g_cod1_actor_xanim.inc)

## Reproduce

From the repository root in an x86 MSVC developer shell, run the following command with the fixed-up original image used in the architecture audit. The optional original comparison uses Python Unicorn 2.1.4. Omitting `--retail` runs both C fixtures without the game binary.

```powershell
python tools/tests/run_xanim_commands_test.py --retail C:/Users/Deck/Documents/CoD1-Consolidated/research/binaries/ENGINE-final-fixups.bin
```

| Comparison | Inputs | Result |
|---|---:|---|
| Preallocated numeric and registration control | 6 commands × 9 targets × 12 variants × 2 native child orders | 1,296 accepted, 12,960 rows. All server and client clock fields and four registration fields matched byte-for-byte. |
| Original instruction execution, initially empty pool | 23 transitions × 2 native child orders | 46 transitions, 302 present rows. Presence per ordinal, both clock banks and registration matched at each transition. Four of the 23 transitions supply intervening fixture clock values, including the endpoint. |
| GAME dispatcher and ownership | Staged and direct execution of the same requests | Re-registration advances generation, direct sibling cancellation removes the old name, stale revision, missing resource and retirement reject the request. Direct staging leaves the old numeric and name/receipt arrays byte-identical until publication. |

The C cases also check a poisoned transaction after sibling changes, sub-threshold targets, the reach of ancestor promotion, selection ties, a duplicate notetrack phase, exact phase 1, and a client fade with a zero server goal. The x86 comparison provides the independent sparse allocator, phase, goal and notification oracle. The GAME fixture exercises the production dispatcher with miniature owned assets and controlled provider answers. It does not measure server time. [Numerical fixture](../../../../../tools/tests/xanim_commands_test.c) · [GAME fixture](../../../../../tools/tests/xanim_game_command_test.c) · [Original observer and exact commands](../../../../../tools/tests/verify_retail_xanim_commands.py)

The callback fixture calls the GAME entity predicate host during the final external-state check. A stale entity reference writes zero to an ordinary output. The same callback tries the proposal header, a journal row and the journal index as output and diagnostic buffers. The host rejects all six ranges for both inline and heap-backed journals and leaves the destination bytes intact. The fixture compiles the direct dispatch arm, common cleanup, range checker, stale-reference path and public predicate wrappers from GAME source. It checks guard cleanup after acceptance, rejected resources, an intervening revision and actor retirement. [Predicate implementation](../../../../../src/game/gsc_host/g_cod1_entity_host.c) · [Executable fixture](../../../../../tools/tests/xanim_game_command_test.c)

## GAME transaction time on the route to the second M1

The control and candidate ran Training from the diary with physical input. The two diagnostic GAME builds used the same visual CGAME and WolfSP. Their QPC interval starts immediately before the call to `ActorGenericTransactionCore` and ends when it returns, before the sample is printed. It includes numeric mutation, resource validation, callbacks, revision checks and publication. Separate quiet runs measure frame time.

The control recorded **30,358** accepted calls and the candidate **30,871**. The comparison paired **13,549** in script order within the same entity slot and allocation generation. The matching key includes dispatcher, method, source and stop ordinals, three floating-point bit patterns, notification name's 32-bit FNV-1a hash, previous training course assignment and the result. Physical input, tick alignment and prior actor state can differ. Only the matched subset enters the following comparison.

| Complete GAME transaction, milliseconds | Stage 1 | Stage 2 |
|---|---:|---:|
| Mean, 3,520 matched commands using direct publication in Stage 2 | 0.11154 | 0.03855 |
| Median | 0.10405 | 0.02590 |
| p95 | 0.15690 | 0.08530 |
| Maximum | 0.70560 | 0.76180 |

The median paired change was −0.07070 ms. The candidate used the direct path for 6,995 calls. Another 21,609 used specialized ownership, 2,264 entered the separate face dispatcher, and three mounted commands entered the compatibility path for actor 208/1 (clear 5, set 5, set 13). The trace contained no accepted compatibility dispatch for initialization, catch-up, detached MG or unindexed receipts. On the specialized path the 9,065 matched calls had median 0.0749 ms in Stage 1 and 0.0780 ms in Stage 2. One allocation, 199/228, issued 17,907 specialized Set commands targeting ordinals 1610 through 1614. This measurement identifies a remaining workload; the game and actor state required to migrate it still need their own compatibility checks.

The timing script was applied only to separate frozen GAME sources. The analyzer produces the group and per-method statistics directly from the two archives. The JSON records per-actor coverage, full console hashes, the frozen host source hashes and both measured GAME hashes. [Timing instrumentation](instrument-gsc-command-seam.py) · [Matching and QPC conversion](compare-gsc-command-seam.py) · [Measurements](gsc-command-seam.json) · [Control command trace](gsc-command-seam-control.log.gz) · [Candidate command trace](gsc-command-seam-candidate.log.gz)

```powershell
python docs/optimization/evidence/native-actor-runtime/stage-2/compare-gsc-command-seam.py docs/optimization/evidence/native-actor-runtime/stage-2/gsc-command-seam-control.log.gz docs/optimization/evidence/native-actor-runtime/stage-2/gsc-command-seam-candidate.log.gz
```

## Original entry points

The memory image begins at `0x400000`; its SHA-256 is `4ab9724df2d2f85d9eeaece6982b5856ab4bab4c227d1673704eecd0c2ff2ef9`. The harness executes original instructions with authored definition records, original allocator, two clock banks, clip notes and owned string handles inside Unicorn. Hashes below cover the original bytes with the start address included and the end address excluded. Internal calls execute from the same verified image.

| Operation | Address interval | SHA-256 |
|---|---|---|
| Clear subtree, 97 | `47D560..47D589` | `571cfd58510da9af2beeb43f1ade1c66482c531c8743dc0f17147b8ede57cb99` |
| Clear children, 99 | `47D590..47D5E2` | `2514551cdfc9d73c82643676c4355fea256e5631ac2e1fdcfbbfc61aee03210f` |
| Set knob, 100 | `47D8B0..47D904` | `987ef8f0674573e179150a7e3b611e71f6022796512ab401b1f590a35f9a49b5` |
| Set knob to exclusive ancestor, 101 | `47D910..47DA54` | `30f9d0ece959914ca12c07fca59411ea245bb01d540893cbc1d8977d76018b5a` |
| Set animation, 109 | `47E5D0..47E691` | `0925d66df2432705c91d82f3da729e8c3b77e4336e0c9a2ea275845d5f127cd2` |
| Set weight, 110 | `47E4E0..47E54B` | `da4968471fc04d53054d07a619d884d0eb133b5c41c94427d101286efe895892` |

`47DD90` sets the requested context's clock. An absent zero-weight target can remain unallocated. Entry 109 still promotes zero-goal ancestors, while 110 materializes missing structural ancestors with zero goal. `47DCF0` chooses the first viable child in native definition order for equal positive goals. `47E290` applies the nearest synchronization ancestor's phase and cycle to the affected path and materialized descendants. `47E190` refreshes the registered node's cursor against the chosen leaf and gives phase 1 a cursor of −1. The fixture compares the resulting server clock while retaining an independently populated client clock and checks both at every transition.
