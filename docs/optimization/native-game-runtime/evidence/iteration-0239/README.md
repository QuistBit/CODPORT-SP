# E0241 / iteration 0239 — original numeric result publication

Parent `b1b4f08dde18fd329912d8f4150df5465ce09234`; active src `79991b77caad96c7e8fee48d73e122eca62f3bef` / tools/GAME unchanged. **NCR-100N2 DONE at the numeric publication boundary.** The current typed-float result constructor and compact transport match the demonstrated native contract. No production correction, selector/domain expansion, FP policy or ABI change is warranted.

## Original contract

The saved actual102-entry ENGINE API table binds GAME index18 / slot0x200e9980 to **AddFloat0x46a5a0**, and index17 / slot0x200e997c to **AddInteger0x46a580**. Each complete function is24bytes. Its argument is one raw DWORD at ESP+4, with caller cleanup. Both call the complete316byte push helper0x468f50, obtain the new top, write a type tag and copy the supplied bits. Float tag4 and integer tag5 remain distinct. Neither publication function executes an x87/SSE conversion.

AddFloat therefore preserves all supplied binary32 bits, including signed zero, subnormal, infinity, quiet/signaling NaN payloads. AddInteger stores the exact signed32payload. A float-looking cached representation of an integer is not its authoritative payload. This does not make nonfinite inputs legal for the existing selected randomfloat arithmetic protocol; publication and caller-domain admission are separate.

The complete helper first consumes the current input count, then advances the stack by8bytes and increments output count once. Its inclusive stack limit comparison remains intact. Numeric tags4/5 use the same release-loop target0x469035 without an opaque owner provider. String/vector/object release and fatal overflow are outside this runtime acceptance. [Contract](NUMERIC_PUBLICATION_CONTRACT.json), [complete function hashes/operand bindings](NATIVE_BINDINGS.json), [control-flow audit](CONTROL_FLOW_AUDIT.json). Original image/code/table payloads remain private.

## Comparison and verification

Each of plain and MSVC x86 ASan configurations passes **297936 comparisons**:21explicit edge patterns and2048deterministic bit patterns,12declared masked PC24/53/64 × four rounding modes, float/integer publication, two stack positions and input counts0/1/3. Existing input cells contain only numeric tags. Cases check exact tag/payload, input retirement, output count/top, untouched neighboring cells and unchanged native x87 CW/status and MXCSR. Actual production `scalar_integer` preserves signed32identity separately from its rounded float cache; actual `stack_value_pack/read` preserves the full result and has no string allocation for these numeric cells. Integer cache arithmetic is not claimed to preserve native publication FP status.

The full current `gsc_vm_randomfloat.inc` has the exact E0079 Git blob. Its final result constructor sets the float discriminator and copies the already-projected bits with memcpy. Earlier finite-projection/GetFloat/VM+Session results are reused; the RNG arithmetic and original getter are not rerun. Newly supplied nonfinite bit carriers exercise publication/compact transport only, not a fictional successful randomfloat evaluation. [Plain receipt](numeric-plain-receipt.json), [ASan receipt](numeric-asan-receipt.json), [source/dependency/binary hashes and commands](validation-summary.json).

Three complete native functions total364bytes /9conditional instructions. Rehosting changes only22absolute operands,8direct call displacements and the seven-entry indirect table to corresponding targets inside the complete helper. Every other byte and every conditional instruction remains unchanged. Numeric paths call the original copied push helper. Unreachable foreign release/fatal targets point to an owned PAGE_NOACCESS guard retained until cleanup; no no-op/error-success callback is installed. Both original instructions and any native memory access remain uninstrumented; ASan covers the host production VM/Session/import and diagnostic bridge.

Private failed attempts are retained: initial inline-assembly syntax needed braces; a preferred-base21MB mapping was unavailable before original execution. The accepted address-only rehost does not require that address. Its final version keeps the foreign-call guard alive throughout the cases. These fixture changes did not alter a native predicate, lower an oracle condition or replace a missing production handler.

## Scope and next architecture

This is a functional result, with no speed/tick claim or performance A/B. The two diagnostic executables compile/link/run without warnings. Production modules were not changed/rebuilt. No game/audio/Training run or distribution; the original50ms/20Hz, GSC, client/renderer, Master and Pathfinder remain unchanged. Current layout32/280is reused from E0240. FS16-file, server-owner P206 and OFF sound P197 reviews stay separate/unactivated; E0185 GAME/ZIP is preserved.

The remaining owner question is concrete: original first-output preparation consumes native input owners, while compact host arguments remain rooted until stack_call returns. Extra retention must be assessed against real interner/array/GC and reentrant callbacks before changing it. The numeric-only proof does not authorize an opaque-owner or error-unwind rewrite.

Reproduce in an x86 MSVC developer environment with a privately held matching original image and a fresh output directory:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0239/run_native_numeric.py --root . --image <private-ENGINE-image> --build-dir <fresh-output>
```

Add --asan for the second configuration. No original resources are published. Next: NCR-100N3 / P1/P4: qualify native argument consumption and owner lifetime at first result publication. Reuse E0241 complete468f50 and E0078 saved release/object witnesses; do not repeat numeric AddFloat/GetFloat/RNG or argument profiling. Map original string/vector/object input retirement against active stack_call/stack_deliver_event, string interner, array roots and actual callback/reentry/GC boundaries. Determine whether retaining compact input owners until host return is observable, and which original getters remain legal after first output. Use actual production owners and saved original refcount contracts, no dummy release callbacks or invented heap layout. Implement only a demonstrated lifetime mismatch or justified compact ownership improvement, retaining typed identities/generations, wait/notify/endon and R43–R57; compile GAME and sufficient relevant regressions for a code change. If retention is unobservable in the qualified domain, record that finite result and continue to the next unresolved VM archive boundary. No speculative ABI rewrite, guard deletion, new profiler or client/OFF/FS activation.
