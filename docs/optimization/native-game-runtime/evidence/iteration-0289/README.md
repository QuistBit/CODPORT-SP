# E0291 / iteration0289 — lexical wait outputs qualified; new user Look failure

Parent `f46fde2cf41144aa1fb4a43ff691433d8fb23608`; active src `8d4fbe69f7bdd68705ace41a48a6b234d6522be0` unchanged. [Contract](WAIT_SOURCE_ORDER.json), [verifier](verify_wait_source_order.py), [manifest](SOURCE_MANIFEST.json), [validation](validation-summary.json), [fresh user diagnostic](USER_LOG_DIAGNOSTIC.json).

## Accepted static lexical ordering

The actual source wrapper writes lexer mode3 at46d7a9 before calling actual parser46ae90; the generic lexer default1 is not source-code mode. Static traversal of original DFA tables identifies waittill action76/token329/internal75, notify78/331/77 and identifier90/258/4, with pinned actual return sites. Actual parser action/goto/reduction tables admit three authored source sequences: wait with two/three distinct output names and notify with two distinct scalar inputs. These are static analysis paths, not original parser/compiler executions.

Rule82 (nonterminal101) has RHS [99,75,9,108,10], constructs kind54 and passes its fourth primary into AST+8. Output rule111 is left recursive [108,comma36,identifier4]. Its exact action pairs the current identifier with source position then calls real tail append45cc10 using prior list. Base112 builds a zero-kind sentinel/list owner and appends the event expression. The actual list is sentinel,event,out_a,out_b[,out_c]. Existing E0290 wait emitter skips sentinel, emits the event, then458de0 visits event.next: lexical out_a,out_b[,out_c]. The prior source-name ambiguity is therefore closed at this static boundary.

Combined with E0290 archive/restored-top/VM1e evidence, the last physical native push reaches the first lexical wait output. Original damage's source-then-integer pushes therefore bind damage integer first, source entity second. Existing public port logical [damage,source] vectors are consistent; global reversal is rejected. This does not fix R222's partial fused damage/trigger transaction.

Notify rule84 uses nonterminal110; its recursive rule115 prepends the newest expression via45cbb0. Base116 shares sentinel/event creation. Thus notify(event,1,2) produces traversal [2,1,sentinel,event], and actual459020 walks that order. This establishes relative expression walk, not full VM51/armed notify/filter/endon scheduling or execution of the canonical compiler heap.

Twenty exact ENGINE spans, six closed constructors/list helpers, eighteen table slices and three static paths pass the public verifier. Biased goto table bases are resolved at nonterminal base90; actual parser has252states/124reduction actions. Original bytes, tables and disassembly remain private. Symbolic grammar provenance is never passed to native code; no native AST/Frame/heap/readiness or bytecode oracle is fabricated. Exploratory mode1 and EOF assumptions were corrected against actual wrapper/parser branches; no native or production instruction changed. Unaligned exploratory decodes are excluded.

    python docs/optimization/native-game-runtime/evidence/iteration-0289/verify_wait_source_order.py --root <checkout> --image <private-ENGINE-memory-image.bin>

No production change or new compilation/native execution/game/audio/performance experiment. E0289 remains latest executed component. The fresh full fa1c2ac delivery and its ABI/module checks are reused; old GAME52f05119 and new f7cf0d6f differ only linker timestamps. No unchanged suite needs another run.

## Fresh user evidence takes priority next

New console.log248957B/SHA9150278e6e2b3838842f642cdf5fb4265b166523005d047258f7c34a0bf1049b starts Dec10 and matches new renderer compile stamp; exact loaded GAME hash is not logged. Native Training profile is active. Actual scripted init returns, voice begins at3800 and current VM result1 plus later note progress4100 establish progress beyond the old E0185 boundary. User hears only the start of Foley speech before interruption.

At4300 the named-active Generic mutator prints its [376 generic named] marker and refuses method7 KNOB_ALL on Look ordinal2044, name stand_alertB_look_left_90, from SetLookAnims. Its precise source branch returns only ActorIndependentNamedKnob for the direct KNOB method, while KNOB_ALL returns0 when the older narrow idle-Look gate fails. Existing direct disjoint setter/knob proof does not yet admit this broader stop-ancestor command. Logical3550 plus session origin750 maps to host4300: the typed host was reached, so this is not a clock conversion failure. No guard is disabled and no mission/actor exception is proposed.

Subsequent OPT_FRAME failed0 follows GSC failure and does not prove a running VM. Three save refusals and unsupported FX are separate existing boundaries. No us_intro or full Training acceptance; do not reset cadence or infer CPU/full-tick speed from emulated QPC stage logs. Next reproduce the actual independent named KNOB_ALL transaction with real original resources, prove protected named ancestors stay unchanged, implement only a qualified general correction and build/test a root-layout GAME update. Native damage/activation gate research follows after this user blocker.
