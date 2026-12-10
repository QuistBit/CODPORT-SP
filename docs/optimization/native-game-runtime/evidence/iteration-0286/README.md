# E0288 / iteration0286 — native WORLD cache ownership and class retirement

Parent `f03b23b497b14574f12055a0a78a4bc218b1732a`; active src `8d4fbe69f7bdd68705ace41a48a6b234d6522be0` unchanged. The new result executes the actual original ENGINE WORLD producer and class-directory retirement. It closes the bounded cache/type/alias part of NGR-0117B4C2V2; script fields, armed notify and complete map/Runtime shutdown remain separate. [Native contract](NATIVE_WORLD_OBJECT_LIFETIME.json), [manifest](SOURCE_MANIFEST.json), [validation](validation-summary.json), [plain](native-plain-receipt.json), [ASan-host](native-asan-receipt.json).

## Native result

One genuine WORLD lifecycle case/configuration PASS, plain and ASan-host, warnings0. The host calls actual original MT45b670, VM462e30 and class-directory45f9b0 constructors, with two writable class output rows. No object rows, roots or readiness flags are seeded. Existing E0255's614 exact operand relocations are reused unchanged; no new native branch, callback or allocator is patched or replaced. Original code is loaded only from the hash-pinned private E0080 image. ASan instruments the authored host, not original machine-code memory accesses.

The actual get/create51 for world2046/class0 produces object8, low kind13 and metadata0x6d, entity-number word2046. Repeating that lookup returns the same cached object. Number2046/class1 produces distinct object9/metadata0x16d; ordinary entity42/class0 produces object10. Thus original world uses the common class/entity object factory. Tag7 Value publication is the existing E0080 proof; no separate retail world tag is introduced.

Two real Value retains leave world8 with two extra references. Actual class-directory retirement API53 clears both class caches and releases their references. The retained world object remains kind13 with one extra reference and its number2046; it is not changed to dead kind17. Reconstructing the real class directory creates a different cached world object4 while aliases retain object8. Releasing the first old Value preserves it; releasing the last returns its physical row to the actual allocator. The fresh cached world4 stays unchanged. Native IDs are recycled and need not increase.

| Native operation | Retained old object | Evidence scope |
|---|---|---|
| Individual entity invalidation API50 | kind13 becomes dead kind17; old Values retain identity | Reused E0255 ordinary entity case |
| Class-directory retirement API53 | world remains kind13 while old Values retain it; cache is absent | New E0288 original WORLD execution |
| Complete map/VM shutdown | Not established by either operation alone | Still requires thread/field/notify/Runtime teardown order |

API53's real table target is45fad0. The new closed span45fad0..45fb99 has201bytes, five internal direct branches and six calls to three existing variable/key-disposal helpers. Hashes, addresses and bounds are published; original bytes/disassembly remain private. All13 absolute operands of this body were already included in the existing relocation table. The206 previously recorded conditional-instruction sequences remain byte-identical after relocation; both compiled hosts contain the exact614-entry table. Matching GAME's200300d0 tail thunk targets its actual API53 slot200e9a0c. That six-byte thunk is pinned statically, not executed here; the earlier exploratory dump began unaligned before it, and those leading lines are excluded from the qualified span.

## Implication for the port

Current production native WORLD identity is map-owned and intentionally has no allocated gentity generation. `g_cod1_damage_source.h` and its actual GAME capture/current implementation already preserve NONE/ENTITY/WORLD separately. Combat capture still publishes an entity payload only for ENTITY; WORLD and NONE remain externally undefined. Three exact current source pins record that gap. Original2046 is not automatically a valid port slot or Actor allocation.

The original world Value retains a script object/cache identity independently of native world storage. API50 and API53 have different effects, and API53 alone is not full map shutdown. A bare source epoch/number or a fabricated gentity tuple is therefore insufficient proof for a new VM/field/notify owner. The next step is the actual class0/type13 field resolver and dynamic/native field lifetime, then a qualified common typed VM bridge. No provisional WORLD payload, V_WORLD retail tag, fake Actor/Task pin or success handler is added.

## Verification and limits

The public runner was actually executed in both configurations; exact fixture/runner/header/image/EXE hashes, warning-free compile/link, bounded owned process/reap and outputs are verified. No production source changed, so the exact-source accepted GAME52f05119 and E0286 proposal build/78Session results are reused. There is no reason to repeat those suites or a game scenario for this isolated native contract. E0286 remains NOT_APPLIED and lacks its addressed genuine full ENGINE composition.

The case has no script child fields or armed waittill/endon/archive owners. It executes real class-directory cache destruction, but does not execute the full original GAME shutdown caller, native gentity teardown, complete VM heap cleanup, campaign or server tick. The private image is released when the host exits. No full map-reset/notify/ABI/SAVE/magicbullet/gameplay equivalence or performance gain is claimed. CPU/wall/memory describe these processes only, not a benchmark. No new original game capture, RDP/audio/Training run or commercial payload publication.

Reproduce with the pinned x86 MSVC developer environment and an existing private E0080 image; use separate fresh directories:

    python docs/optimization/native-game-runtime/evidence/iteration-0286/run_native_world_object.py --root <checkout> --image <private-ENGINE-memory-image.bin> --build-dir <fresh-plain>
    python docs/optimization/native-game-runtime/evidence/iteration-0286/run_native_world_object.py --root <checkout> --image <private-ENGINE-memory-image.bin> --build-dir <fresh-asan> --asan

Static API53 decoding uses `dumpbin /disasm /range:0x45fad0,0x45fb99 <private-E0080-decoder-PE>`; check the pinned raw span and existing relocation metadata. Do not recapture or publish the original image.
