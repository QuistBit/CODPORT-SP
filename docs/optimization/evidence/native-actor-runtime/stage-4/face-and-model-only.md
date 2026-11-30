# FACE publication and the earlier actor pose profiles

Each accepted local snapshot retains the ENGINE model and attachment sequence for the lifetime of that message. A CGAME model lookup validates the message number, time, session, slot, allocation generation, actor tick and map epoch. It returns the measured base-model bone count as well as the composed bone count. Clock reads require a separate published bank.

| Wire | Pose owner and outstanding boundary | Archived numerical control |
|---|---|---|
| 1, mounted MG | The mounted actor/gun association owns two groups of 21 MG clips. The CGAME sampler builds the base body with `CGTA14_Sample` and `C1AW14_Build`. The renderer places the attachments. Reconstructing all composed bones with the ordinary generic sampler changes this operation. | `actor-gun-wire-frozen` covers 200 paired frames and 400 actor/gun samples. `actor-renderer-frozen` covers four poses and 3/8-part compositions. |
| 2, mounted Look | `g_cod1_turret_actor_publisher.inc` takes 98 generic weights and two independent MG phase groups. `CGTA2_Current` checks the gun identity and sampling tick. A generic tree revision alone cannot identify this pose. | Twenty composed renderer frames on the archived 82-clip bank. Independent retail samples at ENGINE `0x47BD40` and `0x4766E0`. |
| 3, unmounted | The ordinary `C1AUT14_Nodes` profile uses 50 nodes and 42 clips. `CGUA3_Briefing` can contribute a body/face gesture using the client voice cue and its elapsed time. A detached MG enters the distinct 98-node `CGTA2_Detached` profile. | Twenty ordinary unmounted frames on the 42-clip bank, plus the native 200-case sparse-tree control. These fixtures do not independently certify the briefing gesture or the detachment transition. |
| 4, FACE | The unmounted publisher owns the actor reference. Its validated map bank borrows 42 Look/shuffle roots and owns five face roots. The new GAME sidecar exports actual committed sparse rows for this publisher, including both clock banks. It requires a matching lease, tick and resource epoch. | 150 Avery publications from an instrumented GAME fixture across five map epochs. For those exact inputs the archived original calculation covers 98 composed bones, 337,440 vertices and 459,344 triangles. |

The source lookup for wire 4 is `G_Cod1ActorFaceUnmountedPublish` in `g_cod1_actor_face_host.inc`. The current checkout has its definition and public declaration. A normal full Training run exercising that exact publisher has yet to be established. The controlled Avery sequence uses actual GAME publications and a one-actor snapshot harness.

## Reproduction

Use an x86 MSVC environment at the repository root. The first command validates the existing R237 wire, tag and original pose archive hashes, loads all 47 original clip roots, and exercises the current `ActorSharedPublishOne` and sparse exporter on all 150 inputs. Every one of the 7,050 clip rows is checked. The archive records server weights and seven moving phases. The deliberately distinct client phases in this component check detect accidental bank substitution. The original full poses are an independent reference for CGAME.

```powershell
python tools/tests/run_shared_dobj_face_owner.py C:/Users/Deck/Documents/Codex/2026-10-16/new-chat/work/r237-face-joined-chain
python tools/tests/run_shared_dobj_history.py
```

The component also exercises stale actor, tick and map, a mounted actor and a missing active resource. The history fixture retains a two-part composition across slot reuse for v1–v3, rejects clock reads for those model-only records, exercises missing clocks on v4 and requires fresh rows when a source changes profile. The immutable archive lookup and the original render comparisons are recorded in [actor-pose-reference-index.json](actor-pose-reference-index.json).
