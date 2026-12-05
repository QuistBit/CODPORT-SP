# E0087 — existing weapon classname query under declaration ownership

Iteration85, parent `708612743ad2a941a2758189089c5e03b9eb5437`, agreed base `be32540c857f6b099eade25f843065263eb19c6b`, source `ec32f3d8acfa97b7b9cabd81bfca51695cb7fca8`. [Commands/builds/results](validation-summary.json) · [reused contract/association](reused-classname-contract.json).

## Change

The next retained-graph refusal was a missing selection of an existing native. The registered original getweaponclassname row0x200a4bc8 points to0x20030db0, developer0. The source-correlated maps/_load.gsc:1677 caller supplies one dynamic expression. Existing VM/Session and GAME/CW implementations were inspected and reused, without another whole-handler audit, getter oracle or new interface.

Two production files now select the existing gsc_session_select_weapon_classname from the genuine independent early metadata path and wrap the real G_Cod1WeaponClassnameHost query with a call-scoped owner. The lease pins Session/id/epoch/receipt/clock/entity extent and forwards the actual VM current callback. It checks prepared/consumed map ownership and the running busy Session before/after declaration callbacks and provider execution. Recursion cancels the lease; output is staged until final validation. It neither constructs Actor state nor grants root-map, vehicle, item registration or model authority.

The original existing query still owns its readonly snapshot of loaded CW definitions, revision, alternate links, copied input and physical map/clock. None, empty/unknown and Radiant-name/alternate lookup behavior comes from that real implementation, not a fixture replacement. VM/Session input/result checks remain unchanged. Supported input remains a plain bounded string; broader original GetString coercions, unsafe percent diagnostic parity and unsupported nonterminating link domains are not silently accepted.

## Verification

-44actual VM/Session/GAME-query cases per configuration, control and stack, plain and ASan:88PASS. All use the original ordered48 WeaponDef intake. Cases cover classname/Radiant witness, ASCII case, none/empty/unknown undefined, bounded percent refusal, registry retirement, Session reentry, borrowed input mutation, invalid result, declaration retirement, clock drift, wait/unload/reload/stale IDs, duplicate selector, invalid owner, world-not-ready and changed Session ID, invalid input/arity and independent Actor-plan selection order.
-The actual GAME selector and owner wrapper compile in the same component TU as the actual query; only map/early/currentness and private-storage leaves are diagnostic. Full ActorGoal storage/entity authority, actual bootstrap and original native execution are not claimed. Fixture header/prototype setup was corrected before the accepted runs; no production guard was relaxed.
-Standard MSVC x86 ENGINE/GAME/CGAME/UI PASS. Two changed source snapshots are byte-identical to current inputs and both occur in the real GAME TU dependency record; exports remain dllEntry/vmMain. GAME4044288B SHA256 `174ddebc06e32337756cfc9ace2900add4e428006aee336fc729a216f576f436`. No new C4013 warning; whole GAME not ASan. Unchanged E0086 item/VM/Session and E0081–84 numerical/model/duration suites were reused.
-One source-bound dedicated probe passes getWeaponClassname1677 and reaches **getstartOrigin:671**, uniquely source-correlated to pak4 maps/_anim.gsc26623B SHA`47ff164b8e5e3f65100129fd904058434bca13ec10eabc2f0216f5de07e879b7`. Console module remains unqualified. Exit0/reaped/no timeout; CPU6.296875s/wall6.775603s. All16 original PK3/runtime pins unchanged. ATR intake0/postlink absent: this is not an actual GAME query, world/item execution, full Training or campaign acceptance.

The existing full-CW snapshot/copy and repeated stability checks remain unmeasured overhead. This stage connects a necessary existing mechanism and claims no speed improvement. A/B and unchanged GUI scenarios were not required; process CPU/wall are functional diagnostics, not GAME tick measurements.

## Reproduction and next task

In the accepted x86 Native Tools prompt, from the repository root:

```powershell
python tools/tests/run_gsc_declaration_weapon_classname_test.py --build-dir build/native-game-runtime/repro-e87-classname
python tools/tests/run_gsc_declaration_weapon_classname_test.py --build-dir build/native-game-runtime/repro-e87-classname-asan --asan
python tools/build_windows.py --output build/native-game-runtime/repro-e87-windows
```

Original resources are read from the local Steam Main directory (override --main if needed); owned temporary WeaponDef copies are verified/deleted by the existing resource helper. No original data are published. The genuine probe +set settings, accepted E0029 ENGINE/current GAME, source/runtime hashes and bounded owned process results are recorded in the summary; raw logs/resources stay private.

NGR-0117B3B2C DONE bounded wiring; real campaign invocation remains TESTING. Next **NGR-0117B3B2O**: inspect existing namespace GetStartOrigin selector/host and the current maps/_anim caller, using saved original root-pose/XAnim evidence and E0082 duration/declaration lifetime findings. Separate an actual read-only root query from Actor/root-map execution where justified; select the existing real provider or implement a necessary bounded private bridge together with its consumer. Preserve namespace/catalog/generation and copied resource/currentness semantics. Do not re-audit closed classname/spawn handlers, repeat unchanged frontier/GUI tests or invent another generic harness.

Technical85/count21. Full Training70–72 overdue/BLOCKED E0071 unchanged input; last attempt69/passnull preserved. The new query joins pending integration. Actual E0086 item lifecycle/pickup/Actor fields, wider spawn/GetString/range semantics, root-pose/MoveDelta, duration/CW copy cost and full magicbullet remain open. No Value/shared/module/client ABI, renderer/Pathfinder-specific/original GSC/Master/50ms/20Hz changes.
