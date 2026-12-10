# E0290 / iteration0288 — native notify archive and separate damage/trigger boundaries

Parent `4b6f92d832601e4edbe1d5c9204d0dd2ac10694f`; active src `8d4fbe69f7bdd68705ace41a48a6b234d6522be0` unchanged. [Contract](NOTIFY_ARGUMENT_FLOW.json), [manifest](SOURCE_MANIFEST.json), [validation](validation-summary.json), [source verifier](verify_notify_flow.py).

## Accepted bounded source result

Actual API88/468640 passes the current stack top to467f50 and temporarily writes a tag6 sentinel at top-count*8, reusing E0080's actual outer window. The closed inner467f50..4683af appends five-byte values forward from sentinel+8 after its backward scan, retaining each actual. Thus physical native push order survives archiving. Queue restore468ccd..468d82 reconstructs eight-byte values forward, leaving the last pushed actual at the restored top, then frees the archive before interpreter reentry.

Actual wait compiler458ec0 invokes458de0: that helper follows output-node next links and emits literal opcode1e plus the name operand via455d20; wait compilation emits1f cleanup. Actual VM1e target463fe5 stores the current top into the named local via45f430 and pops8. At tag6 it removes an existing binding instead of reading a missing argument. Therefore the last native push reaches the first actually visited compiler output node. Selected opcode1f/4f/50 targets, actual AST statement dispatch and ten ENGINE spans are pinned.

This does not establish which lexical source name corresponds to the first visited output node. Actual kind54 routes to459896 and calls458ec0 at4598a6; kind56 routes to4598ca and calls notify compiler459020 at4598da. Parser/list construction for those AST fields or a genuinely qualified compiled-source witness is the remaining proof boundary. Forward traversal alone is insufficient. No original armed waiter or full filter/endon transaction is executed here.

The original GAME string binder resolves the two producer slots:202e0594 is `damage`,202e0646 is `trigger`. Literal identity, actual call and low16bit store are pinned, accounting for the interleaved next string push. The original immediate segment pushes source entity API21 then damage integer API17 and notifies `damage` with two actuals. The later activation queue notifies `trigger` with one source actual. These are separate transactions; the earlier two-argument producer is not a two-argument trigger.

## Current port and rejected changes

The public Session payload registration and compact/classic delivery bind declared logical values[k] to kth reserved waiter slots. Combat DamageEvent already supplies logical [take,attacker]; grenadeTouch supplies [missile damage,shot]. Reversing all port event vectors would violate established producer contracts and is rejected.

The older R222 bullet/carbine branch emits immediate trigger(player,damage) behind its own ceil deadline and checks that deadline before contact. It is a partial fused path. Renaming or reversing that call alone does not reconstruct the original damage followed by separately gated activation. Contact, deadline, wave, source identity and ownership must be qualified together. The existing native-thread activation queue explicitly accepts only the idle lane and grants neither damage/timer nor world authority; its guards must not be bypassed to force this transaction.

The unreferenced460c20-emitter hypothesis is rejected; actual wait compilation writes1e inline. Training has no damage waiter in the inspected original source, so it is not an output-name witness. Do not repeat either search without new evidence. No original GSC, disassembly or binary bytes are published.

## Verification and limits

The source verifier passed against the pinned private saved ENGINE image and locally installed original GAME, checking ten ENGINE spans, four closed functions, opcode/statement tables, real event-name bindings, producer slices and current production source pins. This is static binary/source evidence, not execution of notify/waittill or a formal full control-flow proof. The public verifier is reproducible with legally owned inputs:

    python docs/optimization/native-game-runtime/evidence/iteration-0288/verify_notify_flow.py --root <checkout> --image <private-ENGINE-memory-image.bin> --game <installed-original-gamex86.dll>

No production or ABI change, new compilation, native component process, original game capture, GAME run, audio/RDP run, Training attempt or performance comparison. Existing active GAME52f05119 and E0286 proposal/78Session results remain reusable and untouched. E0289 remains the latest executed component result. Registered-field execution and WORLD/NONE combat projection retain their previous owner blockers. No full map, campaign or performance acceptance is claimed.

Next: inspect actual parser/list constructors to tie output-node order to lexical GSC names; then qualify the complete common damage/activation producer boundary before a production correction.
