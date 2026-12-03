# E0039: native preflight capability boundary

Two distinct reconstruction gaps explain the current general-profile refusals: `randomfloat` already has a real selected host but a narrower numeric domain; `magicbullet` has no restored native descriptor/host in the inspected GAME implementation. Neither is evidence for blindly enabling more profile flags. This read-only audit changes no production code and executes no native component or GAME process.

[Exact source witnesses](source-boundary.json) bind17 current files/39 function bodies, raw offsets/hashes, Git blobs and explicit CRLF-to-LF bridges. HEAD `7263dd1a79c7f2c479b833f9df597d49f2be6ecb`, unchanged src-tree `5bb7b8dfe6028421ce9cb716b87eb7c968baf131`. Original GSC text was read only in memory; published stock-site data contains names, argument classes, lengths/hashes and numeric bits, without source lines.

## The actual selection and resolution chain

| Source boundary | Guard/behavior relevant here |
| --- | --- |
| [GscTestCreateMode40](../../../../../src/game/gsc_host/g_cod1_gsc_test.c#L770) | Mode43 uses this factory, supplies `GscTestRandomFloatDraw`, and creates the dynamic-randomfloat Session. |
| [Session factory](../../../../../src/game/cod1_gsc/gsc_session.c#L2716) | Delegates through the numeric-randomint constructor chain and sets `dynamic_randomfloat_enabled`; the earlier randomfloat factory also copies the host and sets `randomfloat_enabled`. |
| [Module loader](../../../../../src/game/cod1_gsc/gsc_session_modules.inc#L78) | That flag chooses the actual dynamic-randomfloat Program factory. Independent source-float selectors are applied separately before compilation. |
| [Prepare/link](../../../../../src/game/cod1_gsc/gsc_session.c#L1739) | The same flag chooses dynamic-randomfloat linking. Its wrapper sets the dynamic mode, delegates to the existing chain and rolls the mode back on link failure. Failed-link audit state must not be mistaken for an active capability. |
| [Expression resolver](../../../../../src/game/cod1_gsc/gsc_expression_bind.inc#L4) | Preserves local script resolution and selected builtin/native policies; `randomfloat_descriptor` must actually admit the site before a RANDOMFLOAT native binding is returned. |
| [Strict preflight](../../../../../src/game/cod1_gsc/gsc_fixture.c#L3289) | Unresolved statement and expression calls fail separately at3645 and3711. Ordinary whole-program linking includes unentered bodies; the diagnostic does not show that the failing function ran. The existing separately selected function-admission lane has its own narrower proof, which is not an excuse to suppress this refusal. |
| [Runtime/Session/real GAME draw](../../../../../src/game/cod1_gsc/gsc_vm_randomfloat.inc#L37) | Typed payload/domain validation precedes a synchronous Session wrapper and genuine shared GAME RNG host. Session ID/time/flags, operation intent, reply, map owner and reentry checks remain meaningful even when a program links. |

General mode43 therefore does not lack the randomfloat host. Its current source-float selection differs from the existing reference profile; that is a real capability-domain distinction, not proof that its flags should be copied wholesale.

## Training: numeric literal admission, not syntax or RNG absence

The original metadata-localized site is `pak5.pk3/animscripts/combat.gsc`, line350,28037B / SHA256 `0af12f2ccebba5eaa2b0e970c869b691cf54b06228ad8231e65e3dc2bd6fc60e`. The single numeric argument is0.2. Static enclosing-function inference is `RechamberThread`; a typed compiled-site audit must independently confirm that owner. The prior runtime diagnostic reports only line/call name, without a module ID.

The source parses this numeric syntax. [dynamic_randomfloat_argument](../../../../../src/game/cod1_gsc/gsc_dynamic_randomfloat_descriptor.inc#L5) then admits an E_NUMBER only when `float_arithmetic_literal_bits` or `randomfloat_literal_bits` succeeds. In the general unselected scalar profile, [randomfloat_decimal_bits](../../../../../src/game/cod1_gsc/gsc_fixture.c#L692) requires an exact bounded dyadic decimal: reducing0.2 requires division by5 with a nonzero remainder, so the descriptor refuses it. This is separate from parser rejection or a missing draw callback.

Nearest binary32 for0.2 is `0x3e4ccccd`, with odd significand13421773. [The exact runtime payload](../../../../../src/game/cod1_gsc/gsc_randomfloat_payload.inc#L5) permits only odd significands at most511 so draw×bound is exact under every retained FP mode. The same0.2 bits remain outside that domain. Merely relaxing the descriptor would not implement the operation: `randomfloat_call_selected` and Session request validation would still reject the payload before the draw.

The computed-value caveat is essential: R152 may admit a variable/field/callee expression at link time because its actual Value is checked at runtime. Assigning0.2 to a variable can thus change link admission without making the runtime numeric domain valid. Link success does not prove a successful draw, correct projection or shared RNG state advancement.

## Existing rounded arithmetic is not a free flag

The R232 selected source lane already parses nearest binary32 and uses a qualified projection. [new_expr](../../../../../src/game/cod1_gsc/gsc_fixture.c#L1424) marks the selected modules with arithmetic mode2. The module list includes `animscripts/combat`; [float_arithmetic_literal_bits](../../../../../src/game/cod1_gsc/gsc_fixture.c#L782) then admits its finite selected numeric representation. At runtime, selected mode2 keeps the original bound private and sends a neutral1.0 bound to the unchanged shared GAME draw host; [float_arithmetic_project](../../../../../src/game/cod1_gsc/gsc_float_arithmetic.inc#L55) performs the selected rounded projection afterwards.

That public Session selector requires an idle two-ATR/turret-animation Session, selected random-range capability and current animation-resource scope. Its runtime selector repeats animation/quiescence checks. The independent map-source-float selector instead requires a genuine root-map certificate, execution extensions and shared RNG; root-map startup and map-Actor composition have additional authority/resource contracts. Expanding the current GAME branch that selects an entire map/vehicle/turret bundle would enable unrelated operations and alter startup authority. Neither bundle is a minimal numeric repair.

## Burnville: a separate missing native

The inspected restored GAME GSC implementation/host files contain no case-insensitive `magicbullet` name. The original source-localized site is `pak4.pk3/maps/burnville.gsc`, line563,54680B / SHA256 `91bdabbbf0a5f539c8406ef37582596a447db00afa106200bb647f2d735e948c`. Its three static arguments are a string literal and two nested call/expressions; the inferred function is `temp_bullet`. Runtime module identity and execution of that function are not observed.

`blast_descriptor` recognizes only `radiusDamage`; the existing `bulletTrace` capability is a query with its own result/host contract. Neither supplies a hidden magicbullet handler. The statement linker ultimately finds neither a selected native nor a local script target and reports the observed unresolved statement call. This is not a disabled known flag or a reason to synthesize a no-op/script replacement.

## History, next proof and implementation boundary

[E0035 blockers](../iteration-0033/bootstrap-blockers.md) explicitly did not identify the original randomfloat operand or its selected numeric domain. Its [reference-profile attempt](../iteration-0033/reference-attempt.md) reused the established Training resource/capability bundle under a distinct profile; that was not a general-map correction. [E0038](../iteration-0036/engine-boundary.md) then source-qualified Burnville’s later native refusal after the actor-module identity repair. No new blind flag combinations were tried here. R134/R152 source contracts intentionally describe exact-domain reconstruction, not complete retail GetFloat support.

The next bounded proof should use whole actual GSC translation units/public factories and typed link audit for both untouched stock modules plus authored numeric/unknown-native/lookup/refusal cases. It must distinguish parser acceptance, descriptor selection, link rollback and runtime behavior; a link-only fixture makes no draw or GAME-authority claim. Original native-binary semantics are a separate reviewer witness, not established by this restored-source audit.

After that proof, the smallest plausible numeric implementation is an explicit general scalar capability with established literal conversion, Value coercion/domain, original FP projection and genuine shared RNG intent/lifetime semantics. It should reuse proven numeric kernels without requiring turret resources or selecting a map-startup bundle, and retain every existing exact-lane refusal/owner/reentry check. A new Session/VM interface needs its own integration review. Missing/invalid type, NaN/infinity/subnormal/overflow, integer conversion, zero/negative bounds, extra/missing arguments, callback failure after draw and operation-token exhaustion require explicit behavior evidence.

Magicbullet remains an independent server-native reconstruction: first establish original getter order, arity/optional arguments, weapon resolution, trace/damage/event behavior and owner/reentry boundaries, then design a real host and tests. Neither numeric capability work nor unchanged original GSC can substitute for that evidence. No production patch is justified solely by the present localization, and neither refusal is full campaign/Actor/warm-runtime acceptance.
