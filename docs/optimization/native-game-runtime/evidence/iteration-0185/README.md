# Iteration 0185 / E0187 — owned original PCM loader prerequisite

Actual S_LoadSound owns immutable original PCM before lossy DMA conversion, feeds those owned bytes to its real resampling/encoding paths, and retains them under SFX registry/resource lifetime. This bounded B2A prerequisite is implemented in the separate OFF review candidate; native original source/shared bus/final PCM B2B is still open. No unused public raw-buffer getter.

Accepted scope: B2A review-only, parent B2 IN_PROGRESS. Existing E0186 content collision justified implementation; no repeated original setter/source/DSP observer series. Full native software output is the next connected part.

Composition: E181 full tree `40fb76eebcd997abdd317a4da2b4276a38f72dc1` -> [already accepted server Core patch](retained-server-core.patch) -> base `32e4857f8a67ba1d03e376efe936eaf669f0614b` -> [seven-file canonical patch](proposed-canonical-pcm.patch) -> full `1fcd2389d4cb318ffb4cf0b96ccd5dfc206c066f`, src `2a32627c9505bf642e05af86746a07a97ba3fe12`, tools `8c487d4079d41b128ffb7a1831df546422864a8a`. Both patches replay to exact trees in private indices; common.c retains its original CRLF rather than whole-file churn. [Input hashes](proposal-inputs.json), [ownership contract](CANONICAL_PCM_CONTRACT.md).

Changed: snd_cod1_source_pcm.h/snd_local.h, new resident snd_cod1_original_pcm.inc, actual snd_mem.c loader/resampler, snd_dma.c load/evict/shutdown, snd_cod1_loaded_owner.inc registry reset and common.c error cleanup. Seven audio/common files; server Core composition overlay is an independently accepted retained change. No client clocks/prediction/renderer, original GSC, master, Pathfinder or SteamDeck edits.

Actual loader/ResampleSfx/ResampleSfxRaw/memoryLoad/eviction with authored FS/Hunk/pool/codec/current-resource leaves: **107 groups per plain/ASan,108raw allocations=108frees**.90rate/width/chunk-boundary cases preserve old DMA PCM byte-for-byte; source collision retains different originals; poisoned file bytes after capture prove actual decoder uses owned input. Callback abort, nested new/blocked loader, foreign-thread same-slot rejection/TLS cleanup, renamed owner, pinned reload refusal, allocation failure, actual eviction and serial exhaustion pass. Authored longjmp invokes actual resident abort, not full production Com_Error.

Retained actual source/native/EAX3/PCM pipeline passes plain/ASan:15wet,14source,12resource plus prior owner/class/body groups. Its authored PCM-loader leaf now includes real canonical helpers rather than stubbing reset cleanup. A focused case runs actual S_Cod1LoadedCacheReset with one published and one staged original, verifying both owners detach. Actual private GAME and outer platform leaves remain authored.

Fresh final complete x86 ENGINE/GAME/CGAME/UI plus dependencies build passes in 136.052s:165actual dependency records (ENGINE62/GAME60/CGAME33/UI10), all8composition edits match compiler snapshot and dependency hashes, no C4013. Actual dllEntry/vmMain exports and paired CG458815/500B,GAME196686/source348 probes pass, bad sizes/old476B refuse without module initialization/syscalls. Preliminary build preceded final TLS/writer refinements and is not accepted. Initial paired probe wrongly expected predecessor476 on the same500B baseline; fixture corrected, fresh final probe PASS. Production was unchanged by this fixture correction.

[Exact commands, build hashes, process CPU/wall/memory and limits](validation-summary.json). MSVC14.52x86/Windows VPS, no GPU requirement. This is a content/ownership correction, not a speed experiment: no A/B or full-tick claim. Added payload copy/residency needs later measurement with the connected consumer. ASan does not instrument the prebuilt OpenAL DLL or whole engine/game.

```powershell
# x86 Native Tools environment; choose fresh output directories.
python docs/optimization/native-game-runtime/evidence/iteration-0185/run_canonical_pcm.py --proposal-root build/native-game-runtime/iteration-0185/proposal --build-dir build/native-game-runtime/iteration-0185/repro-plain
python docs/optimization/native-game-runtime/evidence/iteration-0185/run_canonical_pcm.py --proposal-root build/native-game-runtime/iteration-0185/proposal --build-dir build/native-game-runtime/iteration-0185/repro-asan --asan
python docs/optimization/native-game-runtime/evidence/iteration-0185/run_retained_shock_wet.py --proposal-root build/native-game-runtime/iteration-0185/proposal --build-dir build/native-game-runtime/iteration-0185/repro-wet --openal <local-x86-soft_oal.dll> --asan
python build/native-game-runtime/iteration-0185/proposal/tools/build_windows.py --output build/native-game-runtime/iteration-0185/repro-modules
```

The canonical runner extracts unchanged E181 resampler control from sibling iteration-0181/proposal. Reconstruct in the private sound worktree using E181 proposal-inputs/retained patches, then the two E185 patches in the order above. Use candidate tools/build_windows.py, not active branch script. Original commercial assets/binaries are neither needed by the canonical fixture nor published. Retained backend pipeline alone needs a local x86 OpenAL Soft DLL.

Active main-source tree `cd156ae241e7cce6eb1bc0c781e7142f09023179`/code34f3d38 and user E0185 ZIP SHA `ed4cc14daca8e17171429972cb80d00377b8fe8cd82f90f9bddfbfae920021bd` are unchanged. No audio release. Real user3800+/dedicated clock/fullTraining unaccepted. Fullattempt69/passnull/frontier86/reject118 retained; technical185/cadence121.

Next: C2B4C2E4C4B2B: connect retained canonical bytes to the actual native software2D source/resampler, driver-owned shared DSP bus and final PCM output. Use E0186 source16.16/history/Q11/merge-copy vectors and E0184 DSP/room/tail/gamma-pan evidence; preserve real resource/canonical serial/source/clock/class/PCM/reset/reentry/delete/reuse leases. Extend actual consumers/currentness, not a standalone public buffer getter. Streams/close/190-192-193 loops remain separate. Keep HOLD/selectorOFF and user E0185 unchanged.
