# E0031 / NGR-0115B — true CPU-quiet FACE workload

Read-only design audit on accepted E0030 source, HEAD `669ea3ec11970a2f851611711f406d8da83741dc`, src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a`. No production/tests edits or timing by reviewer. This increment measures existing native/dense modes of the accepted bounded original-resource composition. It is not a production candidate, speed gate, live GAME cost or full-tick measurement.

## Why E0030 semantic-quiet is not CPU-quiet

ACTOR_FLOAT_QUERY_TIMING removes EFCOUNT/SACOUNT/COUNT observations, but the accepted semantic fixture still performs unconditional functional bookkeeping. It was intentionally retained for proof. Timing that binary would include asymmetric dense full-pose captures and expensive allocation tracking, so E0030 runtime cannot serve as this CPU baseline.

| Accepted observer path | Work excluded from the new hot path | Actual quiet destination |
|---|---|---|
| SAMalloc/SACalloc/SAFree and EFNew/Drop/Realloc | EFTryAlloc mutation/fault branch;32768-entry allocation table search; live-count writes; observer counts | CRT malloc/calloc/realloc/free, preserving the real production allocations and failures |
| SACopy, QueryCopy/Zero/Exact/Lease | Test counters, poison/frame classification, wrapper-only accounting | Actual memcpy/memset/exact backend/lease function; required payload operations remain |
| ActorXAnimAcquire test wrapper | Extra imported-status computation plus EFObserveAcquire/facts/counters | Actual source body named SAOriginalAcquire by the existing extraction alias |
| ActorFaceTagFence wrapper | efFaceFences/EFCOUNT writes | EFProductionFence, whose body is the actual Current→provided current→Current |
| EFServerBones/EFPlan/EFSample/EFBuild | Serial probes and EFFacts/EFCOUNT mutations | Actual ActorServerBonesFor, C1DObjPlanBone, C1AST14_SampleBones, C1DObjBuildBones |
| Face/Unmounted public observer wrappers | Delegation/facts writes;64-byte efMatrix capture and valid flag | Actual extracted EFProductionFaceMatrix/EFProductionUnmountedMatrix bodies |
| EFDenseBuild | Copy of the entire104-bone pose into the test oracle buffer and flag | Actual C1AD14_Build |
| EFCurrent | Callback count, fault/nested-entry dispatch and sentinels | Counter-free/fault-free fixture authority leaf, with opaque runtime function-pointer/context inputs |
| EFQuery/EFPair/EFWorldState/EFHash | Per-operation request/sentinel/flags/counter resets; mode toggles; native/dense double call; matrix/ready-row comparisons and Generic FNV passes | Direct actual EyeInvoke with a prebuilt request and a minimal output consumer |

SACurrent/SET profile wrappers and clone/stage observers are setup-only for this fixed warm workload; their accepted logic must not accidentally enter the hot loop. Profile/detail macros must remain disabled and emitted assembly/dependencies must not introduce QPC calls. Counted companion bookkeeping belongs to its own binary/run, never subtracted from quiet CPU time.

Redirect the **callers** to actual bodies, not merely EFObserveAcquire to a no-op: the inherited Acquire wrapper still duplicates identity/revision/lease reads before the real Acquire. Likewise removing EFCOUNT alone leaves EFFacts, allocation tracking and dense capture. A return-only wrapper may inline away, but the source proof should make the intended direct destination explicit instead of relying on optimizer assumptions. Existing source aliases are not replacement GAME implementations.

Audit transitively through headers parsed under the inherited allocator/copy macros: a later macro definition does not retroactively change their compiled calls to SAMalloc/SACopy. Any remaining helper called from such a header must be an explicitly observer-free CRT delegate, with its bounded fixture-only replacement recorded and reversible. This also applies to the actual GoalBuffers function compiled before later provider redirects; quiet source must not accidentally retain a wrapper's profiling/accounting through an earlier binding.

## Production work which must stay

Keep full actual Eye Scope/Snapshots, GoalBuffers/lease/source/content/private guards, selected Unmounted delegation, Face Current/Fence/Read/Resource/Bank/sample, actual Acquire, key/cache/Plan/Build/World, and original output/range/math/FP behavior. Every external Current boundary remains in its production position. Root's volatile callback-function-pointer load plus volatile authority gate/context prevents a known always-true leaf from enabling constant-folded callback/Scope elision; the leaf itself adds no counters/faults.

Warm Plan with count0 is still a production operation. E0007's ready-target Plan bypass remains rejected; this benchmark must not reintroduce it as a quiet optimization. Actual native Acquire also remains per native query, even with a current import certificate. Dense sampling/build is recalculated by the actual dense branch; it must not be hoisted to a precomputed matrix because inputs are fixed. Existing EFStoragePrivate/Goal/private ranges are part of the accepted controlled authority and remain; removing them would change the measured component.

Native/dense selection is fixed once per child. Initial state uses the accepted actual SET/import of nontrivial original head-look ordinal2041, selected non-scripted/sourcePose0 Face, real ATR47-clip/model bank, fixed time/placement and current owner data. Prebuild immutable one/32-owner request arrays and warm the shared resource cache plus each owner's native pose cache. Use round-robin owners; do not rebuild requests, toggle mode, reset cache or run EFWorld per query.

Before the hot loop, validate native/dense numeric equality and the non-bind animated vector on the exact prepared state. Then warm the selected mode as required without changing its inputs. Keep final output/checksum checks and cleanup; state/native/dense exhaustive oracle work happens outside the loop. A lightweight accepted/checksum consumer inside the loop is allowed but must be identical and disclosed. Whole-child GetProcessTimes includes setup/prime/oracle/checksum/cleanup; no elapsed subtraction estimates pure GAME CPU.

## Source and measurement gates

Every observer redirection/fixture adaptation must reverse to accepted E0030 source; actual production body bytes/layouts/headers are unchanged and present in final compiler Includes. Verify each direct target actually resolves to its original body, not an unused fragment or old observer alias. Emit a distinct build ID/mode. Canonical/count companion confirms native warm Plan calls, no resample/build/reset/import, dense full work, actual callback/guard counts and unchanged accepted outputs. Quiet output counters must be zero; source review is required because zeros alone do not prove absence of tracking/captures.

Use the same quiet binary/config/compiler, fixed input/query count and original resources for native1/dense0 ×1/32-owner cells. Pilot selects a sufficiently long fixed workload before formal; root plans eight AB/BA pairs per owner-count cell (32 children), pilot margin1.5s, formal minimum1s CPU per child. Record CPU user/kernel, wall, peak WS/pagefile, counts/checksum and exact order separately. This is a comparable **baseline of two existing modes**, not candidate/control proof of a new source improvement; ratios cannot establish full tick, campaign performance, original ENGINE equivalence or current query frequency.

Clock/frame selection and publication, broad storage/map/FS/outer VM/Session authority, excluded scripted/source/jumper/MG branches and Generic fingerprint limitations remain the accepted E0030 boundaries. No new task may be inferred merely to prolong this experiment. [Accepted semantic boundary](../iteration-0028/provider-boundary.md) · [Final E0030 audit](../iteration-0028/final-audit.md)
