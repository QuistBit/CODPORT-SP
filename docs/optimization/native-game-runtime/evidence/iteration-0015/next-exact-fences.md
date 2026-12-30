# NGR-0108: four full-snapshot equality comparisons

Следующий ограниченный шаг после NGR-0107 — проверить использование **существующего** `R242ExactATRBytesEqual` в четырёх actor/entity comparisons actual `ActorGeneric` transaction Core. Это план нового кандидата, а не принятый production patch. Parent E0017: `1ad5181d8f8511264dd43e6b1f1631aa2fe48616`; production source tree неизменён: `5c53f3c6a396a7021f6cc498f72c7ba1f54f3ce1`.

## Основание и предел вывода

[Final decision](decision.json), [paired measurements](paired.json), [validation](validation-summary.json) и [input manifest](input-manifest.json) подтверждают `ACCEPTED_DETAIL_SOURCE_EVIDENCE`: `fence_guards` крупнейший detail в 8/8 повторов каждой ordinary/specialized×1/32 cell. Median whole-child CPU overhead detail instrumentation: +4.341737%, +2.591787%, +1.374619%, +0.460829% соответственно ordinary1/32, specialized1/32; все ≤+5%. Сохранены 193+5+3 cases, ASan, central15 suites/16 runs и source proofs.

Raw fence spans — 6.846–7.275 µs/sample, 48.58–50.94% instrumented OTHER. Они включают leases и полную цепочку guards; это **не** измерение CRT `memcmp` CPU. Результат обосновывает конечный контроль/кандидат эксперимент, но не обещает ускорения. [Detail review](detail-boundaries.md) описывает partition и исправленный compile-path defect; окончательные данные относятся только к final rebuilt configurations.

## Ровно четыре production sites

В [g_cod1_actor_generic_host.inc](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc), строки 428 и 522, два раза проверяются полные `actorCopy` и `entityCopy`. Возможный будущий diff меняет только эти четыре boolean mismatch expressions:

`memcmp(copy, live, sizeof(*copy))` → `!R242ExactATRBytesEqual(copy, live, sizeof(*copy))`.

Знак `!` обязателен: backend возвращает 1 при равенстве, а прежний guard отказывает при ненулевом `memcmp`. Полные snapshots, padding bytes, размеры, allocations/captures, leases, два callbacks, порядок и short-circuit условий, отказ/rollback/cleanup сохраняются. Request/ref/lease comparisons на строках 427, 431, 520–521 остаются CRT. Ни snapshot shrink, ни zero omission, ни удаление guard, ни изменение частоты/логики симуляции не входит в кандидат. E0003 не повторяется.

Actual GAME размеры из существующего replay: actor13376 B, entity3128 B; оба проходят dispatcher threshold1024. Это всё ещё сравнение каждого необходимого байта полного объекта при равенстве, включая хвосты; никакой hash/cache/sample замены. Core используется другими server handlers, поэтому SETANIM-only PASS недостаточен для общей приёмки.

## Уже существующий backend и consumer proof

[cod1_exact_bytes_r242.h](../../../../../src/qcommon/cod1_exact_bytes_r242.h):

- `R242ExactSSEBytesEqual` (строка 9): unaligned integer SSE2, blocks64/16 B и scalar byte tail; unsupported compile path на строках 30–32 использует CRT equality.
- `R325_Avx2Bits`/`R325_HasAvx2` (40/43): actual CPUID OSXSAVE+AVX, XCR0 XMM/YMM и AVX2 checks; `_xgetbv` вызывается только после соответствующих feature bits. Lazy positive/negative feature cache не содержит GAME state.
- `R325_Avx2Equal` (56): blocks256/32 B, затем actual SSE tail; `_mm256_zeroupper` перед каждым возвратом.
- `R242ExactATRBytesEqual` (81): AVX2 только при n≥1024 и actual availability, иначе SSE/compile fallback. Это boolean equality, а не lexicographic ordering.

Векторные loads остаются внутри каждого valid span, unaligned addresses допустимы. Более ранний отказ на различающемся block и другой порядок loads не расширяют контракт на invalid pointers, MMIO либо одновременно изменяемую память. Между сравнением байтов нет GAME callbacks; существующие fences до/после внешней работы сохраняются. Integer instructions не выполняют FP сравнения, но preservation x87/MXCSR проверяется исполняемым oracle, включая cold feature detection. Header и dispatcher не меняются.

Actual include route существует до Core: `g_cod1_turret_host.inc:128` → `g_cod1_turret_animation_host.inc:1` → этот header, затем `g_cod1_turret_host.inc:129` → generic host. Existing production consumers включают `g_cod1_actor_face_tags.inc:114`, `g_cod1_actor_face_frame.inc:346–348`, `g_cod1_actor_scripted_controller.inc:264–265,465–466`, `g_cod1_actor_float.inc:57–59,90–91`, `cod1_actor_generic_tree14.h:57`. Это повторное применение существующего server механизма, не новый SIMD backend/shared interface.

В [actor_float_query_test.c](../../../../../tools/tests/actor_float_query_test.c) actual header подключён на строке 11; `QueryExact` (208) делегирует ему. Alias на 217 действует лишь вокруг float include и снимается на 223: последующий actual Generic Core в SETANIM replay получает real header. Нельзя подменять доказательство [xanim_game_command_test.c](../../../../../tools/tests/xanim_game_command_test.c):30 либо xanim_face_command_test.c:45: там локальный `!memcmp` shim. Новый focused test должен явно доказать actual backend provenance, без глобального `memcmp` alias и без четырёхузловой fake GAME структуры.

## Proof-first focused regression

До production candidate нужен небольшой новый exact-byte suite с actual header и `(memcmp(a,b,n)==0)` control:

- Equality и bounded exhaustive byte/bit differences; начало/конец и каждый byte на actual13376/3128 B, воспроизводимые random patterns, padding, +0/−0, qNaN/sNaN/Inf как сырые bytes.
- Размеры вокруг 0/1/15/16/17/31/32/33/63/64/65/255/256/257/1023/1024/1025 и actual sizes; независимые unaligned offsets обоих inputs, все хвосты. Canary/read-only checks подтверждают отсутствие записей.
- Guard-page spans с обеих сторон каждого input, включая конец ровно перед inaccessible page; equal и differing tails, оба порядка inputs. Проверяется отсутствие overread, затем ASan. Используются valid spans; новый контракт для NULL/nonzero не вводится.
- Direct **`R242ExactSSEBytesEqual`** — реальный доступный seam для SSE fallback kernel даже на AVX2 host. Direct `R325_Avx2Equal` вызывается только если actual `R325_HasAvx2()` true. Pure `R325_Avx2Bits` отдельно проверяет отрицательные/положительные feature combinations без исполнения неподдерживаемых инструкций. Non-AVX hardware dispatch нельзя объявлять пройденным только по direct SSE test; unavailable compile/hardware paths отмечаются явно.
- Полное сохранение x87 control/status и MXCSR control/status, включая sticky flags, hostile valid masks/rounding и raw sNaN. Cold dispatcher проверяется в новом процессе **до** первого feature query; затем warm dispatcher/SSE/доступный AVX2. Test oracle сам сохраняет/восстанавливает environment, static detection cache не взламывается.

Затем control/candidate проходят тот же actual Invoke/Core replay с actual full GAME records, original ATR2078/five clips: canonical193+5+3, quiet, ASan, callback mutations/rollback/Reset, receipts/checksums/branch/journal/allocation invariants. Central regression suite и доступные исторические ownership R43–R57/прочие consumers остаются обязательными; interface и source broker fixture limits не исчезают. Exact diff/source/dependency proof разрешает только четыре sites, header SHA неизменён.

## Заранее фиксируемая приёмка кандидата

Quiet control/candidate builds имеют выключенные clocks/profile/counter observation writes. Повторяется **8 чередующихся A/B и B/A пар в каждой** из четырёх ordinary/specialized×1/32 cells; workload и длительность фиксируются после pilot, до formal series. Whole-child Windows CPU измеряется отдельно от wall/QPC, достаточная длительность каждой пробы сохраняется. Binary/source/toolchain/dependency/resource hashes, exact commands, typed receipts/checksum, raw stdout/stderr и неуспехи сохраняются.

Для **каждой из четырёх cells** одновременно требуются median CPU delta `100×(candidate/control−1) ≤ −5%` и ≥6/8 candidate wins; никакая cell не регрессирует. Aggregate improvement не скрывает провал одной cell. Все semantic/build/provenance checks должны PASS. Если хотя бы один gate не проходит — REJECT, вернуть control и сохранить результаты; для одной замены equality backend нет отдельного ARCHITECTURAL_ONLY основания. Нельзя выводить ускорение из числа сравнений, SIMD width, raw fence wall или allocation counts.

Перед приёмкой — MSVC x86 full four-module build существующим [tools/build_windows.ps1](../../../../../tools/build_windows.ps1) в новый output: WolfSP.exe/qagamex86.dll/cgamex86.dll/uix86.dll, source SHA/config/binary manifests. Повторить существующий bounded graph smoke через [run_native_game_probe.py](../../../../../tools/tests/run_native_game_probe.py) с isolated `--runtime`, original `--game`, новым `--output`, сохранёнными markers/logs. [Ранее принятая граница](../iteration-0009/headless-probe-boundaries.md): original resources/constructors и graph publication receipt1/nodes199/links2234/BeginRefs20; известный campaign continuation refusal не превращается в успех, exit0 недостаточен. Новый crash/отсутствие markers/новый отказ — regression для разбора.

При принятии подготовить intermediate test archive rebuilt modules, hashes, конфигурацию, воспроизводимые команды и необходимые игровые проверки без коммерческих assets. Ни focused equality PASS, ни SETANIM CPU delta, ни graph smoke не доказывают полный tick≈2 ms, оригинальное CPU соответствие или прохождение кампании. Production patch/публикация возможны только после этих gates следующей итерации.
