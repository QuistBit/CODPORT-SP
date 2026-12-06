# Loaded sound reconstruction — E0128 / iteration126

Own branch `optimization/native-loaded-sound-runtime`, created from agreed active server HEAD `f20622696db7cc08f88f38feba5a05e4c976e4b2` / src`c4a6dffb4b87f22659a52ca016ed6f7a8421a1ef`. Current source tree `c8757b1321a38acf551a2499fca39c54218ddcbb`. Current accepted commit is the Git HEAD containing this document. No branch merge/rebase; server33file proposal remains separate and NOT_APPLIED.

Implemented the loaded PCM loop kernel in `snd_cod1_loaded_loop.inc` and its actual selected legacy-loop call in `snd_mix.c`; `S_AddLoopSounds` initializes the private marker/pitch on every reused slot. Fractional pitch crosses logical EOF and chunk boundaries; interpolation at EOF wraps to the first real PCM sample. Existing one-shot interpolation still clamps its final sample, and the original integer painter is unchanged. Current live legacy adapter retains unit pitch/global phase and directly uses that integer painter: this is a prerequisite, **not restored native alias ownership**.

[Validation](validation-0126.json):404cases/config plain/ASan, actual production kernels and actual producer with real headers/synthetic signed PCM. Unit-pitch differential against the unchanged production integer painter, chunk/EOF/multiple wraps, block splitting, nonzero output offsets/guard values, invalid input, one-shot EOF distinction and slot reuse PASS. Spatializer/slave-scale/time are authored external leaves; no GAME replacement. Four modules compile/link in161.041s; changed ENGINE has no C4013. Two C4013 warnings in unchanged CGAME (CGTA2_Detached/C1AGT49_SiblingPaths) are recorded, not silently reported clean. DLL dllEntry/vmMain exports PASS; whole modules notASan. No new game or A/B benchmark; CPU/memory in receipts belong to supervisors/test processes, not the complete build tree or full server.

Reproduce from x86 MSVC environment:

```text
python tools/tests/run_cod1_loaded_loop_test.py --build-dir <new-plain-dir>
python tools/tests/run_cod1_loaded_loop_test.py --build-dir <new-asan-dir> --asan
python tools/build_windows.py --output <empty-build-dir>
```

NEXT: implement actual private per-owner loaded sample lanes with exact alias/channel/entity/allocation/resource identity, a retained cursor/handle/pitch, original fresh-vs-refresh parameter/RNG behavior, stale-loop/map/slot-reuse retirement and numeric master/slave selection. Use this kernel; do not redesign/retest it without changed dependencies. Existing SCV owned-stream masters and selected loaded slave caps already exist and must be preserved. They do not provide general loaded-master ownership. Keep original gain/pitch/TLS/distance math evidence closed. Shared GAME/CGAME/ENGINE ABI must be a separate reviewable paired patch with actual consumers; keep parser/provider HOLD and independent selectorOFF until ready. No forced auto, loaded-as-stream or per-tick server parse/RNG substitute.

No commercial data, original GSC, master/Pathfinder, SteamDeck, shared ABI, renderer or client clock/input/camera/prediction/DObj changes. This branch is not included in the user's E0101 GAME archive. Whole native audio/campaign/Training→us_intro/Proton and performance acceptance remain pending.
