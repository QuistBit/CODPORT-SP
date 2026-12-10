# E0289 / iteration0287 — real WORLD dynamic fields and owned reference values

Parent `2e229cf701316846dd967b0e1f4ab1f10de6a427`; active src `8d4fbe69f7bdd68705ace41a48a6b234d6522be0` unchanged. The bounded original component now executes genuine WORLD scalar and object-reference field creation, lookup, assignment, read and clear, across class-cache retirement/rebuild. [Native contract](NATIVE_WORLD_FIELDS.json), [manifest](SOURCE_MANIFEST.json), [validation](validation-summary.json), [plain](native-plain-receipt.json), [ASan-host](native-asan-receipt.json).

## Accepted dynamic-field owner

One final case/configuration PASS plain+ASan-host, warnings0. Actual original MT/VM/class constructors and native string constructor create the owners and property names. The same native field helpers called by the actual VM opcode cases are executed: resolve45ee00, find45ed90, assign45f430, read45f4f0 and clear45ef20. No object rows, roots, readiness flags or field-table contents are injected. Authored scalar arguments are ordinary inputs; object Values refer to genuine native factory objects and use the real Value retainer before transfer.

The world field is created, read as77, updated to99 and cleared through native APIs. A recreated field99 survives actual class-directory retirement while Values retain the old world. Reconstructed cache produces another world with an independent field123; neither lookup nor mutation retargets the old field. Last old-world Value release returns its real row to the allocator and the new world's field stays123.

A second property owns a genuine entity42 object reference. Assignment takes a real retained Value; native read acquires another reference and releasing the returned copy restores the original count. After class caches retire, the field alone keeps that old peer alive. A new entity42 cache object is distinct; reads of the old world's property still return its old peer, without retargeting. The fresh cached peer remains valid after old-world retirement. This proves an object field/reference owner, beyond scalar copying. Complete recursive heap cleanup is not inferred from observed row reuse.

The614 prior exact operand relocations are unchanged. Two actual eight-entry field dispatch tables add16 data-address relocations, total630; both compiled hosts contain that exact table. The206 previous conditional sequences and the selected field helper branch sequences remain byte-identical. No native instruction, branch, allocator, getter, setter or callback is replaced. Original code is not ASan-instrumented; ASan covers the authored host only. Original code/data bytes and decodes remain private.

## Registered fields are a distinct boundary

Actual resolve first checks existing dynamic children. For type13, a miss consults the real class native-field registry. An unregistered name creates a dynamic child. A registered name produces a type8 scratch descriptor holding class, entity number and registered field ordinal. Native read/write dispatch from that descriptor into actual GAME callbacks through ENGINE pointers8d8900/8d88fc, captured targets20041ca0/200419d0. Those callbacks and their full field behavior are not executed or accepted by this component.

The matching GAME registration loop20019e80..20019ee6 reads20byte descriptors at2008b048, uses field root202dfcd8 and calls API56 via200e9a18. Its real dispatch tables, selected VM call edges and eight closed ENGINE helper spans are pinned. Registered native callbacks use the class/entity/field tuple plus the actual VM input/result publication state; a dynamic field is not a substitute for that transaction.

The real constructors leave canonical table pointer8d8ab8 referring to the captured original process's heap. The fixture reads that scalar only; it neither dereferences nor substitutes the pointer. Thus real API56 registration also needs the genuine compiler/canonical owner, alongside original GAME callback/native-world data. That exact execution branch remains BLOCKED. No success stub, fake native descriptor/root or private pointer remapping is added. Source/static ABI evidence does not establish a successful registered native field operation.

Current port native WORLD/NONE source identities remain separate, while their external combat payload stays undefined. No new retail V_WORLD tag, fabricated entity generation, borrowed Actor/Task pin or port interface is introduced. Individual entity invalidation, class-cache retirement and full Runtime/map shutdown remain distinct.

## Attempts and sufficient checks

The first host declared native string creation as a DWORD return; its name bounds assertion failed. The actual original registry caller consumes the low16bit return, so the authored function type was corrected to uint16_t. No native guard or instruction changed. The scalar-only v2 case then passed both configurations. It did not prove reference-field ownership, which is the reason for the final v3 peer-field check; final hashes/receipts qualify v3 only. Earlier private attempts remain recorded. Five native host processes ran in total: one rejected ABI attempt, two scalar-only passes, two final passes; all were bounded and reaped. A static read-span draft stopped one byte before RET; qualification corrected the bound to45f5c4 and excludes the adjacent table. No executable rebuild followed that metadata correction.

Production code and ABI are unchanged. Accepted GAME52f05119 and E0286 proposal/78Session results are reused; there is no reason to repeat those suites or a game run. No original GAME process/capture, audio/RDP/Training run or performance experiment. This is native dynamic-field ownership evidence, not full VM/campaign/SAVE/map shutdown, registered field or armed notify acceptance.

Reproduce the final case in pinned x86 MSVC developer environment with the existing private E0080 image and fresh directories:

    python docs/optimization/native-game-runtime/evidence/iteration-0287/run_native_world_fields.py --root <checkout> --image <private-ENGINE-memory-image.bin> --build-dir <fresh-plain>
    python docs/optimization/native-game-runtime/evidence/iteration-0287/run_native_world_fields.py --root <checkout> --image <private-ENGINE-memory-image.bin> --build-dir <fresh-asan> --asan

Next independent mechanism: establish logical notify output order inside467f50 and waittill restoration before changing actual native-trigger/combat argument construction. Reuse the saved image, outer API88 and original trigger pushes; do not repeat this field matrix or try to fill the missing registered owner with stubs.
