# NGR-0205A — actual Core harness integration

Parent `729cf76b2952e41f7abea04a35f13f4ee5983431`, accepted production src-tree `f0c1edaf5900c40a11e7094f2b9f03e78fa92554`. This increment changes only new proof tooling. E0027's outside wrapper, timings, source files and compiler manifests remain frozen.

The smallest useful prototype is a private best-effort helper immediately after the existing `ActorXAnimAcceptMetadata` in the generated XAnim fragment, plus exactly one call in the actual Core's existing `lookState` commit arm, after `memcpy(Look64)` and `++revision`. Source integration order already provides the XAnim types/helper before Core. No new public signature or client dependency is required.

Use the **latest** published record and native owner after the original final Current/lease/revision fence and existing Face/command guards. Check record/index/triple/name count, `previous != MAX`, `new revision == previous+1`, native mode, nonzero identity, full lease, importChecked, both truthful positive flags, `importedRevision == previous`, expected initialized topology/slots/count and native tree revision not MAX. Then call the existing metadata helper. A skipped opportunity never changes Look acceptance and leaves normal Acquire fallback intact. No Acquire, allocation or callback is added to certify the commit.

This avoids a descriptor captured across Current. A pre-callback local owner snapshot would need its own privacy/lifetime treatment, including retirement; it is unnecessary when the current certificate and unchanged dense clock publication already establish correspondence. Do not copy E0027's snapshot gate into production mechanically. Callback acquisition/publication can legitimately establish a fresh certificate, so this proof has a wider forwarding domain.

Compose a new C envelope from the frozen metadata and four-edge fixtures with explicit reversible main renames. Compile `LM_EXPERIMENTAL=0` for both sides: outside capture/forwarding must be absent. Control Core remains exact current source. Proposed generated Core adds the one call; cancelling that call restores the current Core exactly. The new private helper has a separately pinned source include. Transparent observers count helper calls, outcomes and provided-Current entries; a Core-return observer asserts that no provided Current ran between the post-fence helper and Core return. The helper body itself contains no engine callback.

Retain all 18 primary and four supplemental cases. Pin new expected import paths explicitly: warm/repeated metadata and callback publication may forward in Core even though E0027's outside snapshot refused. Add stale **numeric** and registration state, their callback-Acquire counterparts, cold-owner callback acquisition, callback1 revision bump followed by acquisition, tree MAX-1, serial/pose saturation, both negative flags and `Look → Look → real SETANIM → Look`. Use actual Core/native command/Acquire/NamedActive/NamedPending/NotifyDrain, original 48 resources and full dense/sparse row/generation/client-clock/tree-counter oracles. Do not normalize tree revision differences.

Build four canonical fresh children and one ASan child per side. Save actual final primary source, command/defines, Includes, source/fragment/helper hashes, main/body reverse proofs and cleanup. Parent manifests remain labelled intermediate; their old commands are not final compiler commands. No timing or production adoption occurs here.

Reproduction after the new tools are accepted:

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
python tools/tests/run_actor_look_core_metadata_test.py --main 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main' --build-root build/look-core-metadata-repeat --output build/look-core-metadata-repeat/proof.json
```

This closes a private commit-location proof only. Actual production implementation, fresh performance gates, full GAME integration and campaign/frequency validation remain separate.
