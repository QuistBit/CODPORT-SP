# E0067 / iteration0065 — exposedcombat cache reaching definitions

Parent `7e0712b11e14fa5d986287a627d8708891582074`; production src-tree `0fe962e5eb7495f8727f177ddc42b0a228895658` unchanged. NCR-100 / NGR-0117B4D3 remains IN_PROGRESS. This source-only architecture result follows [TESTING_POLICY](../../TESTING_POLICY.md): no mandatory game launch or rebuild of unchanged code. [Plan](acceptance-plan.json).

## Accepted source result

The saved [E0050 six-leaf/local-table proof](../iteration-0048/next-site-summary.json) is reused. The newly traced external field is `anim.lastSideStepAnim`. In winning `pak5.pk3`, `animscripts/init.gsc::main` writes numeric0 at51 within a first-time guard31. The guard flag is written at33, before51: native entry dominance and interrupted initialization are not proved by this source slice.

`exposedcombat::trySideStep` copies the field into local `startingAnim` at185. The counter begins at0 at187. Each query193 uses counter + cached snapshot at189, followed by one conditional subtraction at190–191. After the loop closes223, publication224 writes local **i**, rather than normalized **thisAnim**. A successful break217 leaves i0..5; ordinary exhaustion leaves **6**. Publication stays inside the standing/allowed-stance branch176–225; skipping it preserves the prior cache. The success path may suspend in shared::DoNoteTracks before publication; termination before224 does not publish a new counter.

Given successful init51, only these qualified writers, and ordinary integer literal/increment semantics, induction closes cache0..6. At query time counter0..5 gives sum0..11; a single subtraction of6 yields key0..5. [42 mathematical combinations](conditional-source-check.json) verify this conditional bound and each cache row's six-key permutation. They are **not VM execution or an original numeric oracle**. Values outside the preconditions retain UNKNOWN/undefined/error; cache−1 and cache7 supply simple counterexamples to unconditional normalization.

[Source review](source-review.json) records callers, line anchors, suspension and closure limits. Direct animation-namespace field references found by the targeted review are init51 and exposedcombat185/224. Lexical absence does not prove global alias/reflection/native writes or campaign-wide initialization. Commercial scripts remain local, read-only and unpublished.

## Actual current production boundary

[Pinned source inspection](numeric-boundary.json) separates three facts: integer scalar operations preserve exact int32 payloads; array keys require finite nonnegative integral values and do not normalize; arithmetic mode depends on the selected profile. exposedcombat is absent from the ordinary R232 whitelist, while explicit map-source selection covers dependencies. An allowed missing array entry returns undefined; invalid numeric keys fail. No production defect or evidence permitting admission/profile widening was established.

Accepted: bounded source invariant including exhaustion6. Rejected: cache-always0..5, publication of normalized thisAnim, unconditional modulo, and treating this source result as successful GetMoveDelta execution. No original runtime coercion, global init/alias closure, VM/Session/provider execution, GAME/Actor readiness, numerical parity, campaign completion or speed claim is accepted.

## Reproduction and verification level

From the matching checkout, using the read-only local original installation and a fresh private output:

```powershell
python -B docs/optimization/native-game-runtime/evidence/iteration-0065/source_bound_check.py --output build/native-campaign-runtime/e0067/repro-source-check.json
```

Override `--game-main <Main>` if needed. The one-off evidence probe pins five original members, checks the exact two-member field slice, suspension anchors and finite mathematical bound, and writes metadata only. It does not scan the campaign anew or create a permanent testing framework. Independent source review and current repository line/hash readback are separate evidence. [Final validation](validation.json).

Production/ABI/client/renderer/Pathfinder/resources and binary modules are unchanged. Compile, sanitizer, VM suite and game runs: **not run**, because this iteration changed no executable behavior and its question is source provenance. Performance A/B: not applicable. The initial local metadata read requested lines beyond this member's227 lines and failed before writing evidence; corrected bounds produced the pinned result. This was an authored inspection error, not a game failure.

## Next concrete step

Use the **existing** `gsc_move_delta_resource_test.c` / resource runner and E0048 leaf identities to qualify the six exposedcombat clips through actual production generic_human catalog, owned decoder and MoveDelta DATA. Reuse its finite/atomic refusal cases and provenance; use plain/ASan as appropriate. Do not repeat Corner, all-archive census or this writer review. Retain the conditional preconditions and UNKNOWN paths; successful DATA is still separate from VM/Session/provider/GAME acceptance. Only then change a production mechanism when an actual gap is established.

Cadence: development65, one completed iteration since anchor64; full Training target70/window70–72 or earlier after a major architecture change. No integration change was added; E0066 remains pending and does not block this work. Full Training attempt/pass remain null.
