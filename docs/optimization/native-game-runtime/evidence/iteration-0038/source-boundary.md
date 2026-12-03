# E0040: minimal float32 randomfloat proof boundary

The next useful evidence is an arithmetic comparison against the actual original native caller under declared binary32 accessors and FP profiles. It is not another capability-flag experiment or a general GetFloat reconstruction. Production remains src-tree `5bb7b8dfe6028421ce9cb716b87eb7c968baf131`, HEAD `38d8fe1ddc901a968627181718227486d842cf8d`; this source audit changes no production code and runs no compiler/native/GAME job. [Exact current witnesses](source-boundary.json) bind9 files/30 bodies with raw hashes, Git blobs and explicit CRLF-to-LF bridges.

## Reuse and history

The whole current `gsc_float_arithmetic.inc`, `gsc_vm_randomfloat.inc`, `gsc_randomfloat_payload.inc` and `gsc_vm_r232_source_float.inc` are identical after LF normalization to release724A commit `22b3a11`. These are existing kernels, not a new reconstruction. E0039 already established the public compiler/capability boundary and must not be repeated as evidence of numeric execution.

The inspected tracked tests do not supply a standalone general R134/R232 randomfloat execution proof. The existing [retail face fixture](../../../../../tools/tests/verify_retail_face_game.py#L30) stubs the GetFloat-shaped slot and authors CW `0x027f`; it tests a different GAME method using an unavailable decoded image. It proves neither the original ENGINE conversion service nor its ambient FP policy. The [new original handoff audit](original-boundary.md) separately qualifies an actual command13 script-API exchange and the closed native caller.

## Rounded projection and its private contract

[float_arithmetic_project](../../../../../src/game/cod1_gsc/gsc_float_arithmetic.inc#L55) decomposes a binary32 payload, multiplies its24-bit significand by a15-bit draw in uint64, then calls [integer rounding](../../../../../src/game/cod1_gsc/gsc_float_arithmetic.inc#L9). The product needs at most39 significant bits. Zero is signed; otherwise the admitted bound is finite normal binary32 with biased exponent16..254, and draw is0..32767. That lower exponent ensures the smallest nonzero result remains normal after division by32768, avoiding an unproved subnormal/FTZ boundary.

For this domain, PC53/64 retain the exact product until the final binary32 store; PC24 rounds directly to the final24-bit significand and power-of-two scaling is exact in x87's wider exponent range. The four rounding policies are explicit. This is a source-derived reason to test equality under exception-masked PC24/53/64 × four RC, not a claim that original ENGINE necessarily used one of those settings after GetFloat.

This static helper expects a non-null local output and a valid selected rounding policy. Its zero-product fast path returns before the lower rounding routine validates the RC argument and writes its output directly. Do not invent a universal null-output/invalid-RC public contract or change production to satisfy such a test. The actual VM validates its output and selected profile; finite rejection tests should exercise the real caller domain and verify unchanged sentinels where the existing function returns false.

The integer kernel does not touch x87 state. The original x87 arithmetic can set sticky precision flags even when numerical results and CW agree. Compare payloads and declared control/stack properties; record status flags separately, and restore the caller's full FP state on every exit. Unmasked exceptions, reserved precision modes and general status-state equivalence are outside this proof. MXCSR is a distinct state from x87 CW.

## Conversion is a separate boundary

The existing [lexer](../../../../../src/game/cod1_gsc/gsc_fixture.c#L1278) uses `strtof`; E0039 observed the resulting0.2 bits `0x3e4ccccd` in the actual compiler. The reusable [decimal_nearest](../../../../../src/game/cod1_gsc/gsc_float_arithmetic.inc#L30) is a bounded integer rational conversion for positive fixed-decimal spelling, at most18 digits and9 fractional digits, without sign or exponent. Its historical comment explicitly limits native CRT witnesses to0.4/0.8. A few matching tokens do not establish original general decimal parsing, locale, scientific spelling, integer coercion or all GetFloat errors.

An initial float32 operation can keep the existing lexer and Value ABI unchanged and test the already typed payload. A general integer/string GetFloat conversion, broader numeric arithmetic or new literal parser is a separate change. The old exact lane must retain its token proof, odd-significand bound511 and all existing refusals. R152 variable/field link admission is conditional: it does not make a runtime0.2 payload valid in the old exact path.

## Shared draw and authority remain real requirements

[randomfloat_call_selected](../../../../../src/game/cod1_gsc/gsc_vm_randomfloat.inc#L37) already keeps a selected numeric bound private and sends neutral1.0 bits to the existing shared draw transport. [The Session wrapper](../../../../../src/game/cod1_gsc/gsc_session.c#L922) checks ID, logical time, running/busy state, flags, abort and immutable request/reply fields. [The GAME host](../../../../../src/game/gsc_host/g_cod1_randomfloat_host.inc#L7) checks fresh map/epoch/time, Session liveness and reentry around external capability reads. Its final committed draw uses the actual [RNG owner](../../../../../src/game/g_cod1_rng_owner.inc#L113), with one low32 LCG state transition and no rollback after consumption.

A future scalar capability must preserve this chain, token exhaustion, callback failure after draw and post-callback liveness. It must not seed a second RNG, remove ownership checks, grant execution from link success or inherit a stale current certificate. Enabling the existing entire turret/root-map arithmetic bundles is not a minimal scalar change; their resource/startup authority guards remain intact.

## Conditional original-DLL oracle

The approved diagnostic design uses the pinned original PE32 DLL at preferred base `0x20000000`, actual `vmMain(13, ...)` handoff of102 DWORDs and only typed binary32-input/result callbacks at indices4/18. The manually written state after that real handoff is one private4-byte RNG word. It calls the unmodified native at RVA `0x34a80`; this is stronger arithmetic evidence than an authored x87 transcription while still excluding original ENGINE GetFloat/AddFloat bodies.

With `DONT_RESOLVE_DLL_REFERENCES`, only the independently closed dispatcher/binder/native branch may execute. Code/range/PE/base/protection checks must precede the first call; every unbound IAT/CRT/TLS/DllMain/GameInit path must remain unreachable. A changed image, wrong preferred base or unexpected callback must refuse. No code bytes or original disk files may be patched. The actual binder's table copy/export writes and the explicit seed must be distinguished from full GAME initialization.

The finite proposed comparison is16 bounded payloads × all32768 draws ×12 PC/RC profiles, plus declared rejection/decimal/classifier cases; a smaller1536-call smoke precedes full runs. Each sample needs expected seed/LCG/output, exact callback counts/index, balanced stack/TOP and CW checks. The oracle's typed input callback deliberately returns a supplied float32 payload; it does not implement original missing/type/int/string conversion. Neither this conditional oracle nor an ASan-instrumented test harness makes the original DLL instrumented or supplies real port GAME/Session authority.

## Candidate boundary

No production expansion follows from this source audit alone. After a successful conditional numeric proof, the smallest plausible direction is a separate explicit typed-float32 randomfloat selection: reuse the existing rounded projector and neutral shared draw request, leave the old exact lane, lexer, other arithmetic, Value ABI and all real owner checks unchanged. Its selector/runtime lifetime contract requires separate review; global profile flag copying is rejected. Original conversion/ambient-FP semantics and magicbullet remain independent work, and no startup/campaign/full-tick/performance claim is made here.
