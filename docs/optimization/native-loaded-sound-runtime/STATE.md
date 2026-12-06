# Loaded sound reconstruction — E0131 / iteration129

Own branch optimization/native-loaded-sound-runtime, original base f20622696db7cc08f88f38feba5a05e4c976e4b2/srcC4; this step parent `269d15713b5ab19e136ffbb238d1c9b027dcf9f5`, current source `42151f66b92a12876a4ebdf5528f7266c1e18a60`. Current accepted commit is Git HEAD containing this document. Controller docs remain separate server worktree; common copies in this unmerged branch are historical. Server33file proposal separate/NOT_APPLIED, no merge/rebase.

Connected SAME E0129 C owner to real E0130 OpenAL. A nonwrapping playback cookie is separate from resource generation; fresh/refresh retain native parameter semantics and queue actual source only after Prepare/Commit acknowledgement. Pending candidate pins PCM through flat upload/foreign callbacks; busy/operation revision block nested intake. Scene/resource/rate/lock/clock/listener/volume/master checks surround backend calls; clear revokes operation and clears published rows BEFORE exact-cookie release while in-flight pin lasts until return. No stale stores/reacquisition or refused replacement deleting old logical ownership. Normal refresh has no RNG/upload/seek/restart. Physical restoration after ALab_Clear uses retained modulo DOUBLE cursor without fresh random draws.

Entire actual S_AL_RenderBlock now serves owned output AFTER EAL map-clear/listener setup and BEFORE ALab_Render. Base PCM is still painted. A temporary physical upload refusal keeps base PCM for that block and advances/discards AL using existing Skip; backend remains enabled, next block restores at correct phase. Real backend commit now counts as started for the existing Skip startup condition, and its pending serial is checked after SourcePlay so callback abort cannot commit another lease. No clock migration or simulation change.

[Validation](validation-0129.json):17groups/config actual C owner+entire actual C++ backend/EAL+native local OpenAL Soft, including WHOLE production S_AL_RenderBlock; real PCM, retained source/cursor/pitch/RNG, EAL clear after intake, exact physical restore, base-block fallback/clock advance, refused replacement/pins, clear in prepare/commit/refresh, nested intake/reset refusal, old/reused stop, stale frames, realm revocation DURING stop/end-frame release and runtime backend fault→base PCM. Current scene/panning/FS-cache/no-EAL fixtures are authored leaves; actual target owner, adapter, cache methods, renderer block and OpenAL functions execute.30owner+22backend groups/config plain/ASan freshly pass due changed owner/commit/Skip behavior; unchanged404kernel cases reused. Imported DLL and whole modules notASan. No Game/CGAME/retail/Miles/wet-region/playthrough/Proton/performance claim.

Standard four-module compile/link193.532s+DLL exports PASS; final C owner TU rebuilt after strengthening post-release realm checks; unchanged objects/libs/3modules reused. Actual final owner/header/adapter/C++ include dependencies checked. ENGINE `60ca1001c45a38d3f7fd90567dd98bcfd5338e58f501e80cc4fc4fd4e2f49f51`/2009088B noC4013.2unchanged CGAME C4013 remain CGTA2_Detached/C1AGT49_SiblingPaths, close at actual consumer/header integration. No game/A-B/new user artifact.

Reproduce in x86 MSVC developer environment with a local x86 OpenAL Soft DLL:

```text
python tools/tests/run_cod1_loaded_bridge_test.py --build-dir <new-plain-dir> --openal <soft_oal.dll>
python tools/tests/run_cod1_loaded_bridge_test.py --build-dir <new-asan-dir> --openal <soft_oal.dll> --asan
python tools/tests/run_cod1_loaded_owner_test.py --build-dir <new-owner-dir>
python tools/tests/run_cod1_al_loaded_test.py --build-dir <new-backend-dir> --openal <soft_oal.dll>
python tools/build_windows.py --output <empty-build-dir>
```

**B2B2B DONE bounded private loop bridge.** There is STILL NO GAME/CGAME producer/shared syscall/ABI, no alias/entity membership/reentry authority grant. Parser/provider HOLD and independent selectorOFF. NEXT B2B3A complete genuine finite loaded one-shot/cooldown ownership/output/status in the existing service/backend before defining the paired intake: original0xAC plays a cooldown alias, NOT a direct mixer stop; do not generate sounddone/notify without original caller evidence. Reuse E0127 saved loaded3D/2D worker/status/loop evidence and closed parameter math; qualify only missing finite lifetime/allocation/completion scope if necessary, not another global renderer/math audit. Preserve simultaneous auto-channel one-shots, loop refresh/RNG/phase, pending pins/serial fences, caps and original channel/resource semantics; do not replace original GAME behavior with legacy co-selection or a stream.

Then B2B3B separately reviewable GAME/CGAME/ENGINE producer with actual alias/entity/resource membership/currentness/reentry and real consumers, addressing existing CGAME declarations, BEFORE relaxing server parser/provider/selector. Keep server33file proposal untouched. After genuine full audio/selector/model/FS/CM readiness, one eligible bootstrap/profile/cost run. No new P0 infrastructure, unchanged kernel/global/phase/cache/S1 reruns or full Training retry without input fix.

No original GSC/commercial/OpenAL binary/master/Pathfinder/SteamDeck/renderer/client clocks/input/camera/prediction/DObj changes;50ms/20Hz preserved. User E0101 GAME archive unchanged; full campaign/Training→us_intro/Proton/performance open.
