# GAME actor tag queries outside the FACE provider

The three providers below use the composed DObj resource and the same model-space calculation as their dense reference. The native sampler evaluates the requested ancestry against the provider's original weights and phases. Queries for different tags of the same pose share ready matrices. Actor placement is applied to the requested matrix on every call.

| Provider | Source of clip weights and phases | Composition binding |
|---|---|---|
| Unmounted actor | The 50-node shuffle and look tree, including the two actual shuffle phases | `C1AUT14_Bank` |
| Actor after dismount | The 98-node generic tree with both inherited MG clip groups | `C1ALT14_Bank` |
| Mounted actor with a generic tree | The 98 generic weights, with separate aim and fire phases taken from the two current turret actor trees | `C1ALT14_Bank` |

The per-actor cache key includes actor identity, model topology, source provider and the revision of its exact sampling inputs. Both clock groups, mounted gun identity and tree instance can invalidate that revision in the same logical tick. Immutable clip-to-bone maps are shared within each composition and resource revision. Existing calls recheck the actor and gun after the external callback before releasing a tag to the caller. [Provider cache](../../../../../src/game/gsc_host/g_cod1_actor_group_bones.inc) · [Unmounted and dismount entry](../../../../../src/game/gsc_host/g_cod1_actor_unmounted_tags.inc) · [Mounted entry](../../../../../src/game/gsc_host/g_cod1_turret_actor_tags.inc)

The controlled x86 test imports the four models of the observed Training Foley composition along with 84 original shuffle, look and MG gunner XAnims. It supplies eight poses, evaluates all 104 bones for each, and compares the 832 model quaternions, model matrices and world tag matrices with their dense provider. Every comparison is bit-exact. Changing just the fire clock while keeping the generic weights identical changes 103 matrices in this fixture. The test also covers changed origin, actor lease, gun generation and resource receipts, and two actors sharing the same binding with independent pose caches. [Fixture](../../../../../tools/tests/dobj_group_provider_test.c) · [Original captured composition and asset receipt](../stage-2b/paired/cost/replay.json)

The mounted actor without a generic tree uses a different assembly. It samples BODY through `CGTA14`, normalizes the resulting body quaternions in `C1AT14_Build`, and composes the additional model binds. Feeding those same body accumulators into the generic composed DObj calculation produced **95 different world matrices out of 104** in the control. That provider continues to use its original port calculation. The mounted cases in this fixture use controlled inputs on stock assets. The archived Training request itself is Foley's unmounted TAG_EYE.

In an x86 MSVC developer shell with the original game installed:

```powershell
python tools/tests/run_dobj_group_provider_test.py "C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/main"
```
