# E0091 — separate native-factory DObj interface proposal

Iteration89, base `6f58810154a411a80f32322135ef05d2ffc47291`, active source `12b5419d4e10b6f8eb05fbe5ddccda78e2bb8222` unchanged. Proposed source `a046465d9a45a4bd14c81e697688238fbb7c889d` is an isolated source copy, **not applied to the working branch or delivered ZIP**. [Patch](proposed-factory-dobj.patch) · [input pins](proposal-inputs.json) · [commands/builds/results](validation-summary.json).

The actual R104 ENGINE Build interface accepts a hidden admitted hull. The real GAME turret constructor produces a linked visible native projection: contents0x200004, bounds(-32,-32,0)..(32,32,56), port ET_GENERAL, stationary/interpolated trajectories. GAME also guards class, full entity/row, allocation/Session/item/weapon resources. Temporarily hiding/unlinking/changing collision merely to satisfy the old bridge would add an intermediate physical transition; this proposal instead gives that authenticated first-object phase an explicit wire variant.

Only request version2 is new. The request layout, syscall number, result version1, exports, old request version1, client clocks/renderer/network fields remain unchanged. An older ENGINE refuses version2 before resource work. New ENGINE factory admission requires an idle physical table, matching map/key, no existing DObj or spatial/Actor record, one untagged base/no tree and the exact native constructed shared projection. It snapshots every shared-entity byte across resource work. It does not authenticate GAME-private allocation ownership by itself: the real private factory consumer supplies pre/post row/entity/Session/item/CW fences. Version1 retains its prior gate; it is not exercised by the bounded proposal fixture.

GAME requests real ENGINE topology, validates the copied summary and exact keyed readback, revalidates the resource and then publishes row/entity model fields and topology. Successful Build receipts canceled after later refusal retain their exact key even after retirement. Negative ENGINE Build results publish no candidate, so they MUST NOT cancel a pre-existing identical key. This differs from a VM prepare call that returns an explicit partial ticket on failure. The original unconditional-cancel prototype was corrected after final review and two new countercases preserve same-key existing objects and unsupported requests. Foreign replacement keys survive. The ordinary before-free hook owns accepted topology cleanup, retains failed cleanup as broken state and never silently frees a foreign instance. No Actor/vehicle grant, replacement DObj, forged tags or visibility/hull rewrite is introduced.

**This is a first-DObj prototype, not ready for activation.** It currently refuses repeated setmodel/existing DObj; applying it alone would narrow the prior registered-field setter. Complete replacement/repeated-assignment semantics and actual current tag/pose/firstthink before accepting it in production. DObj topology/name/bone indices and source bind transforms are not current pose. Do not satisfy firstthink with fabricated/unchanging tags or advance modeled frames without the real consumer. Independent constructor selection stays off.

156cases plain +156ASan PASS (312total): actual proposed ENGINE factory predicate/transaction and GAME row/body/setter/frame/cleanup; all8external boundaries with deletion/reuse/reentry, Session/item/CW/time/init/body mutations, invalid resources/requests/summaries/readback, cancellation/before-free/foreign key protection, absent table/map/object/spatial namespace and physical projection negatives. The fixture's source slot now derives from actual MAX_CLIENTS (128), not its former authored slot64; this corrected support before accepted runs, not production eligibility. World table, allocator/item/resource/configstring/skeletal results are authored leaves; the genuine full ENGINE resource loader, original GAME and real DObj/current pose were not executed here. Existing original constructor/initial-pose source-qualified kernels were reused without another original capture.

The **proposed** standard MSVC x86 ENGINE/GAME/CGAME/UI build PASS. Five modified input files match actual compiler snapshots and ENGINE/GAME dependency records. DLL exports remain dllEntry/vmMain. Whole modules are not ASan. The **active** source/binaries were not rebuilt: E0090 GAME hash remains227dedf4…4b455; requested user ZIP hash0051926a…43f01b verified unchanged. No game/GUI/original repeat, performance A/B or speed claim.

Reproduce the proposal in a separate checkout/copy of base `6f58810154a411a80f32322135ef05d2ffc47291`:

```powershell
git apply --check docs/optimization/native-game-runtime/evidence/iteration-0089/proposed-factory-dobj.patch
git apply docs/optimization/native-game-runtime/evidence/iteration-0089/proposed-factory-dobj.patch
```

In an initialized accepted MSVC x86 prompt, run the base evidence runner against that copy (use fresh build directories under the automation checkout):

```powershell
python docs/optimization/native-game-runtime/evidence/iteration-0089/run_proposal.py --proposal-root C:\path\proposal-copy --build-dir build/native-game-runtime/repro-e91-plain
python docs/optimization/native-game-runtime/evidence/iteration-0089/run_proposal.py --proposal-root C:\path\proposal-copy --build-dir build/native-game-runtime/repro-e91-asan --asan
python C:\path\proposal-copy\tools\build_windows.py --output C:\path\proposal-build
```

The exact base is pinned; copy the evidence patch/runner from this diagnostic commit into the separate base copy if absent. Do not apply to a parallel client branch or merge automatically. This concrete common-server proposal is kept separate per the user's interface rule; no change to the client branch has been made.

NGR-0117B4T2B1 DONE as a compiled/reviewable prototype; T2B remains IN_PROGRESS. Next T2B2: implement the missing retained replacement/repeated-setmodel lifecycle and actual current tag/pose/firstthink contract using existing DObj/owned resource services and saved GAME22630/22960 material. Keep this explicit protocol proposal isolated until complete; then qualify server integration with the existing ownership/currentness acceptance. No broad API census/hidden-hull workaround/repeated registration fixture without a changed dependency. T2C original independent scheduler/selector remains after it. This is internal available work, not an external BLOCKED task.

Technical89/count25; overdue full Training E0071 unchanged, attempt69/passnull. No production integration batch entry89. Observed graph remains86 spawnTurret4/ATR0/postlink absent. Original GSC/commercial resources, Master, Pathfinder, client/renderer and50ms/20Hz unchanged.
