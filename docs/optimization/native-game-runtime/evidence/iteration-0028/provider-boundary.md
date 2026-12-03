# E0030 / NGR-0115 — actual GetEye → selected FACE provider

Read-only design audit, HEAD `0037fa2d2f96dfc3ca5a4308a6859b28c3a26fbc`, accepted src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a`. No production/tests edits, native jobs or new cost claim. References below are repository paths, not generated substitutes. This is a finite semantic integration proof, not a numeric/CPU baseline; no optimization is proposed before its semantic/source receipts.

## The smallest actual route

`g_cod1_actor_look_host.inc:43–47` selects Face directly only when ActorScriptedClockSelected is true. Non-scripted/unmounted GetEye first calls G_Cod1ActorUnmountedTagMatrix. Its actual body in `g_cod1_actor_unmounted_tags.inc:42` performs admission/lease checks and delegates to FaceTagMatrix when ActorFaceClockSelected(index) is true. Therefore the smallest useful route is:

```
ActorEyeInvoke → ActorLookPreparePose (same tick)
 → ActorLookTagMatrix (scripted0, mounted0)
 → actual UnmountedTagMatrix (selected FACE frame)
 → actual FaceTagMatrix (scripted0, sourcePose0)
 → actual FaceUnmountedSample → Read/Resource → QueryBones
 → actual Acquire/cache/Plan/SampleBones/Build/World → final fences → Eye output
```

Keep the whole UnmountedTagMatrix function. Do not edit its branch into a direct Face call. Unselected group/mounted leaves may be explicit refusing fixture dependencies, but cannot supply fabricated successful numeric state. Real ActorFaceClockSelected/ActorScriptedClockSelected accessors can read an actual private frame array with selected1/scripted0. Installing that initial frame is an authority fixture unless the actual frame-selection operation is also run; it is not a minted Session/frame lifecycle. The direct scripted1 route instead requires ScriptedSampleFull/bank/source selection and is larger. Source-pose/jumper branches are separate future work.

## Bodies and state that should be real

Retain the nine accepted Eye bodies, actual Goal/Look/lease guards and E0029 exact Snapshot backend. Required provider bodies from `g_cod1_actor_face_tags.inc` are real layout/globals; ResourcePrivate/Private/Reset; Uninterrupted; Current/Fence; Read/Resource/Bank/QueryBones; complete public FaceTagMatrix and cleanup. The returned matrix must come from these bodies, not the old Eye two-bone Matrix leaf. Include actual generic Present and ReadOwnerCurrent, FaceReady, FaceSamplerBank and G_Cod1ActorFaceUnmountedSample from `g_cod1_actor_face_host.inc:32–96`.

Native path requires actual XAnim Acquire/Retire/ClosureView/NextWeightedLeaf and their real row/transaction kernels, actual ATR2078 definitions/names/topology and owned generic triple. `g_cod1_actor_dobj_bones.h` supplies actual C1ActorBoneKey, cache owners, ActorServerBonesFor and retirement; `cod1_dobj_bone_query.h` supplies Plan/Build/World. NativeAnim and NativeDObj must both be true in the accepted native case. A zero-initialized tree has counter0 before initialization, but successful C1XAnimInit increments it to1 even without contributing rows. Destroy/Retire preserves that counter; reinitialization increments the preserved value, not necessarily to1. The earlier fresh-zero-Acquire assumption was wrong. Weighted composition cases still need valid root/leaf state through real SET/import and genuine pose-key changes; a nonzero counter alone does not establish that numeric pose. Never assign the counter to make a case pass. A fresh Acquire domain receipt must state its actual initial owner/history and observed revision; it is not a runtime test of the defensive zero guard.

Actual FaceUnmountedSample checks every weighted leaf against the56-node projection, validates ordinal/name/parent relations and C1AFU_Nodes, uses real generic owner snapshots and two current sites, and returns real weights/phases. It sets generic busy only for its own operation and clears it before QueryBones. This is more useful than reusing a fixed weight provider and pretending the whole sample path ran. Original frame stepping/GSC admissions/clock installation remain distinct.

## Original resources and independent oracle

Reuse accepted E0013 Foley composition: four model descriptors/eight original model+parts files,104 physical bones and TAG_EYE ordinal77. Its witness is an original-resource composition/geometry reference, not automatically a golden matrix for every new weighted pose. Selected FACE non-scripted bank requires42 base Look/shuffle clips plus5 facial clips,47 total, and real ATR2078. Existing metadata asset preparation has ATR+47 clips (48 original resources); existing resource helper has the eight model/parts. Join them in one temporary cwd, retain per-resource names/size/SHA and pinned selected PK3 archive hashes, and prove cleanup on every outcome. No commercial bytes enter retained build/evidence.

Load the actual47-bank with C1AFU_Add/readiness or exact corresponding production decoders; publish actual epoch/revision metadata explicitly as fixture state. ActorFaceSamplerBank builds only a borrowed stack aggregate and must not Free it. Full resource cache owns its decoded topology/bind skeleton, so outer cleanup of raw model/parts buffers is safe after Create.

For new poses, compare native matrix/translation bitwise with the actual dense Face Matrix branch (NativeDObj0 while preserving the same original state/inputs), or independently run real Nodes→Sample(all104)→C1AD_Build→C1AW584_TagMatrix. Reset each side/world appropriately; native cache/import bookkeeping need not equal a path that does not acquire it. Do not normalize the numeric matrix or silently substitute the existing fixed Eye vector. Record all16 matrix cells plus final Eye reply, valid FP behavior and unchanged external output on refusal. The old group witness proves reusable kernels; it does not prove this newly joined authority path by itself.

## Lifetime and callback boundaries

Face Current checks operation/serial/exhausted, FACE/SCRIPTED/source/jumper revisions and readiness, two external buffer spans/content, lease, time/level, full Actor/Entity bytes and **whole generic header before notify identity**. Fence is Current→provided current→Current; for GetEye the provided current is real ActorLookFence, which adds Scope→outer current→Scope. Preserve that nested topology and caller counts rather than assuming old six Eye fixture callbacks describe the deep provider.

Cold Resource has eight O/R/C reads,24 Read Fence plus post-Create Fence; full Matrix has outer fences and sample work beyond E0013's private Resource wrapper. Warm Resource has no internal Fence: the outer post-Resource Fence must reject Reset before following a returned cached slot. Reset retires all bone caches before freeing resources, advances serial/exhausted and retains an active call/staging until unwind. Failed Read may retain a freed-address private range until return; overlap metadata is not a payload read. Keep these E0013 semantics rather than requiring unchanged private size fields.

In **sourcePose0**, QueryBones has no external Current/FS between Acquire→key/cache→Plan→Bank→sample/build→World; the next external boundary is the final Matrix Fence. Resource pointers and cache plan are usable inside that closed interval. Key includes tree identity, entity generation, topology, serverPoseRevision, resource revisions/provider/controller, while placement is reapplied at World even on cache hit. Do not cache World placement. C1DObjBonesReset clears resource/generation/ready even when revision isMAX; existing warm-ready MAX behavior and failed reset semantics must not be changed.

In sourcePose1, ActorSourceTagChannels **does** Fence before collection, after mapping, before/after sampling; it is not covered by the closed-interval argument. Compile-time explicit rejecting leaves for unselected source/jumper paths are acceptable only if receipts affirm they were not called. Public RuntimeActorDelete is ordinarily blocked by active FaceTag busy; direct delete/reuse mutation remains defensive fault injection, not proof of admitted public interleaving.

## Finite acceptance and what stays blocked

First close one positive complete cold Eye call, warm repeat and dense oracle with original resources, then add: phase/weight change and native pose-key invalidation; placement-only change; one/32 owners with shared composition (not32 distinct resources); stale lease/generic triple replacement/identity; warm post-Resource Reset; FS O/R/C failure/mutation and unwind/retry; false outer Current at nested boundaries; public nested Matrix refusal; private range classification and allocation failure. Import/cached-pose counters should be observed separately from pure output oracles, and quiet counters disabled. No elapsed-time subtraction or backend byte counts may be promoted to CPU attribution.

Bodies, complete generated primary, final include/source dependencies and all fixture rewrites must be exactly reversible. Original E0013 Resource/Current, E0006 group/cache, E0010 original DObj/group suites and E0029 Eye834 remain regression references; do not rerun them as if they were new composition evidence. E0007 warm-plan optimization remains REJECTED; E0014 composition footprint remains accepted without speed claim. No new performance candidate is justified by this design alone.

Broad EntityStorageProtected traversal, map/resource readiness/publication owner, clock/frame selection and external Current/VM/Session remain explicitly bounded if fixtures. Full campaign/player lifecycle and r236 pose probes remain blocked separately. This fixture can prove actual original-resource numeric/provider composition while leaving those authorities outside; it cannot yet claim full live GAME tick, ordinary campaign GetEye frequency or full server integration.

## New original-resource helper review

Read-only reviewed `tools/tests/native_game_eye_face_assets.py`, SHA256 `d27ce0b203b286a68f1ea45c96776c41d67d90b38f53c86d12633022131a28fe`. Pure import and clip_inventory succeed:47 distinct production-derived names, five face clips first matching retained SET CLIPS, then42 base clips. No circular-import issue observed. No executable-generated name can select a Steam path.

Accepted witness model/parts use their explicit archived receipts, with whole selected model archives pinned before extraction; this is the accepted composition, not a new live-VFS resolution proof. ATR/clips use descending stock PK3 precedence, first selected key wins across archives, while duplicate case-insensitive keys within one selected archive refuse. Selected archives are pinned by size/SHA and checked for preparation-time size/mtime changes. Existing files are not replaced; exact56 unique local paths/source keys and every extracted byte hash/size are checked before yield. File destinations are fixed local names, not archive traversal paths.

The delegated resource context owns cleanup; the composite finally writes metadata after its unwind. A body exception propagates into the base context's failed status and cleanup. Root normal and `python -O` probe receipts independently read: completed+body-exception contexts per mode, all56 resources each, all four temporary directories gone. Reviewer did not rerun extraction/native jobs. Explicit checks remain active under `-O`; no blocker found. Missing-input/pre-yield failure receipts remain the base context/caller's responsibility rather than a fabricated completed composite receipt.
