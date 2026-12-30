# E0082 — independent declaration GetAnimLength

Iteration80, parent `dbad98d7d59560940b3463a480ddd996ae608f8c`, agreed base `be32540c857f6b099eade25f843065263eb19c6b`, source `a30fe45d1e3478330844109c8ed02437e8136fa8`. [Commands, source/resource/binary pins and results](validation-summary.json) · [GAME-private interface patch](private-interface.patch).

The unique original source match for the preceding getanimlength:24 frontier is animscripts/traverse/ladder_up.gsc in accepted pak5, generic_human leaf duration in the climb-rate calculation. The ENGINE console itself did not emit module identity; the correlation is source-bound, not a claimed new console field. No GSC was changed or published.

Existing R233 length selection requires native Actor/turret roots and loaded banks. Its GAME provider requires world-ready Actor/turret receipts and cannot serve this independent early declaration profile. Existing map length requires root-map execution/map arithmetic and a separately preloaded bank. Enabling either profile merely to admit this call would grant unrelated execution/resources. The new production capability is selected separately on an EMPTY declaration Session, before parsing. It copies a host and explicit PC/RC profile into Program/Session/Runtime without enabling scalar arithmetic, Actor/turret or root-map execution. Legacy selectors retain their paths.

The actual namespace consumer resolves a current leaf and immutable catalog ordinal; Session validates catalog membership/runtime identity and uses its own declaration certificate instead of an Actor lease. Runtime/task/namespace/operation/currentness/reentry guards remain. Duration reuses the accepted processed interval-count/FPS calculation and bounded binary32 rounding. The GAME profile explicitly selects53/nearest; original ambient state is not inferred.

Both automatic and explicit GAME declaration intake now connect the real read-only provider. It builds a bounded canonical xanim path, reads through production VFS, validates with production C1AR14_Decode, returns intervals/FPS, then releases bytes/root. Borrowed current/context are checked across open/read/close/decode; failed or retired requests publish no metadata. No mutable duration bank, fake readiness, constant duration, playback/Actor grant or mission-specific name is introduced. VFS/decode is currently per query: this remaining intermediate resource cost is documented, not an optimization claim. A future loaded-resource cache requires its own owner contract and measurement.

## Verification

-54duration cases × plain/ASan =108: real full VM/Session, actual GAME query and production clip decoder. Original ladder_climbup gives20intervals/30FPS. Both executors, PC24/53/64 and four RCs compare exact-rational expected bits. Missing/empty/oversized/short reads, allocation failure, retirement at open/read/close, public Session reentry, wrong argument, copied profile, invalid-profile retry, wait/resume, unload/stale-ID/reload and catalog8 are checked. Owned handles/allocations balanced. Owner/VFS endpoints are fixtures, not genuine GAME map authority.
-44actual GAME declaration-provider groups ×2 =88 PASS after the final include fix.52old namespace groups ×2 =104 PASS; exact compiler Source/Includes remained unchanged, so reused after the GAME-only include fix.300accepted component groups total; no unrelated suite repetition.
-Standard x86 MSVC14.52 ENGINE/GAME/CGAME/UI PASS.9production snapshots byte-identical;3actual GAME/VM/Session TU dependencies and unchanged exports dllEntry/vmMain checked. Initial full build exposed a missing direct include, corrected before final build and affected fresh component runs. Whole GAME DLL is not ASan.
-One source-bound dedicated early probe with original16PK3/proven E0029 ENGINE and fresh GAME: exit0, no timeout/reaped, wall6.1674598s/CPU5.828125s; provider selected/completion markers/immutable inputs PASS. getanimlength:24 is absent. Next frontier is **getWeaponModel:560**, console module unqualified. Automatic ATR reads0; postlink, actual duration invocation in a real GAME frame, world/Actor/gameplay remain unaccepted.

GAME actual byte count/hash: 4031488B / `a968757e807418464af106d45cd2391f1dcf413203da9597b29ffc908ecaee74`. The summary records all four binaries, real warnings, toolchain and exact +set/launch commands. Build: `python tools/build_windows.py --output build/native-game-runtime/repro-e82-windows` in the agreed x86 Native Tools prompt. Components:

```powershell
python tools/tests/run_gsc_declaration_length_test.py --build-dir build/native-game-runtime/repro-e82-plain
python tools/tests/run_gsc_declaration_length_test.py --build-dir build/native-game-runtime/repro-e82-asan --asan
python tools/tests/run_gsc_game_declaration_provider_test.py --build-dir build/native-game-runtime/repro-e82-provider
python tools/tests/run_gsc_declaration_namespace_test.py --build-dir build/native-game-runtime/repro-e82-namespace
```

Add --asan for the latter two configurations. Original resources are read from the local Steam Main directory and never published. New test extracts the locally identified original clip privately, records its winner/hash and deletes its owned temporary input. Process CPU/wall/memory describe functional work, not GAME tick cost or acceleration. Performance A/B not applicable to this correctness stage.

Next NGR-0117B3B2W: qualify getWeaponModel:560 from saved original sources and inspect the existing generic weapon-model Program/Session/GAME host and early selection/lifetime. Connect the proved provider without granting Actor/turret execution, fake models or weakening resource guards; then sufficient components/build and one justified changed-frontier probe. Do not repeat this unchanged getWeaponModel run or the closed GetFloat/duration study. World retirement/notify/full magicbullet remain independent open work.

Technical80/count16. Full Training70–72 overdue/BLOCKED unchanged E0071 input; attempt69/passnull preserved. No new full Training attempt. This mechanism joins pending integration. No client/shared ABI, renderer, Pathfinder, Master, GSC or50ms/20Hz changes; no full campaign/performance claim.
