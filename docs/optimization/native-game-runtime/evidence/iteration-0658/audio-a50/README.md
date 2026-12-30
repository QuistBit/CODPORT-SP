# A50 • First 273 endpoint in Training

Run once per immutable completed map. Pass the directory containing INTERVAL, full38, read38, fulllink and readlink JSON files, the full console path and its independently supplied lowercase SHA-256.

```powershell
python -I -B docs/coordination/work/audio-a50/verify.py build/worker/a41/sequence41-v4.pyz $directory $console $sha
```

The verifier consumes the leader's accepted server chain receipts. It checks their hash links, replays the pinned A38 word check, A41 grouping, clocks and accounting against the console and tests the first 273 chain of each owner. This is independent client evidence conditional on the supplied server receipts. A nonzero exit rejects the analysis. A false strict_triplet means the narrow three-singleton model was not demonstrated.

## E0660 baseline

The complete log SHA-256 was a876270a1e13bf82927851fff328a30cfb8e512e11d173b0a90d673a317b656e. A38 found 560 server and 558 client keys. All seven first 273 chains had one publication and goal_only_for_phase. Slots 141, 221, 223, 224 and 225 used roles 3 then 2. Two used the additional current-only submission below.

|Slot|Endpoint time|Frames|Inferred outer cg.time|Middle cg.time inclusive|Outer fractions|Server and client endpoint hash|Submitted bone hashes in order|
|---|---:|---|---|---|---|---:|---|
|220|70650|1388–1390|70632, 70693|70650–70693|0.64, 0.86|3458276678|2036217375, 4208663525, 2668836315|
|222|71550|1410–1412|71532, 71596|71550–71596|0.64, 0.92|3172196612|4035210434, 3838003788, 3087274710|

In both cases 273 is absent at the preceding endpoint. Its phase and weight at the common endpoint are approximately 0.06 and 0.001, then 0.12 and 1 at the next endpoint 50 ms later. Each of the three references carries the same endpoint words. The phase is an input to sampling. The fraction blends already constructed poses. Multiplying the phase by that fraction would not recover the pose.

## What selects the middle path

In the A38 cg_cod1_face_unmounted_actor.inc lines 532–565 the caller copies the current pose and optionally prepares a second lease and blends. After one successful renderer insertion it records either role 1 alone or role 2 for current and role 3 for next. The neighboring reciprocal records agree on both endpoints, frame, fraction and final bone hash. The central target first contributes as next, stands alone as current, then contributes as current with a newer next. The three bone hashes differ. A28 hashes q and p, excluding absolute position and angles. Pixel visibility, cache identity and perceived motion remain unmeasured.

**The copy counter rules out a failed second lease or pose lookup for the middle call.** The shared and direct paths were off. In the 1373–1421 frame window each affected owner has 49 accepted admissions, 38 blends, 87 endpoint queries, 40 refills, 47 hits and 214 counted copies. Each acceptance needs the lease actor and current state, every refill needs a wire copy, and every entry into the outer next branch copies two objects before the inner checks. Hence 2 × 49 + 40 + 2 × 38 = 214. Every blend must enter the branch. There is no room for any additional entry even if a lease failed before lookup. This is a lower-bound argument on counted operations only. See lines 424, 448–455, 507, 534 and 544. It does not measure all memory traffic.

All five tracked owners at 1389 and all three at 1411 were unblended. This is consistent with a shared snapshot boundary. cg_snapshot.c lines 526–568 can advance to the current snapshot without another available, or retain a later next. cg_ents.c lines 2659–2670 compute the ratio only with a nonzero snapshot delta. A41 verifies the exact integer numerators by binary32 round-trip. The middle bounds use current serverTime as lower bound and A30 monotonicity through the next observed frame as upper bound. Zero in role 1 is initialized by the observer. It cannot certify cg.time equals serverTime.

For example, both a missing next at t+1 and a ready next at t with zero fraction satisfy the outer rejection and the observed time bounds. The successful blend one frame later does not establish prior availability. With a stable compatible snapshot pair and normal interpolation flags, a ready next would imply zero fraction at the middle frame. To prove the exact cause retain cg.time, next presence and serverTime, cent interpolation and the first failing outer predicate on the affected frame. No such measurements were added.

## Pair limits

Use the same build and settings for the client and confirm server chain, slot, generation, transition, publication, phase and weight before comparing endpoint semantics. A38 independently checks each word with its existing signed-zero rule. Hash equality alone is insufficient. Require matching frames relative to the transition, both adjacent endpoints, actual fractions and compatible resources before comparing mixed pose outputs. A change in role sequence alone can follow client timing. A new restart claim requires an independent server phase reset and cause. Missing endpoints, an unmatched chain, a nonclosing copy count or changed shared mode prevent the corresponding inference.
