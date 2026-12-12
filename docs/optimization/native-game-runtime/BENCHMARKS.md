# Измерения нативной GAME

## E0421 /0419 — конструктор записи Actor

Изолированный x86 /O2, один поток, нециклический клип 899 на исходном generic_human. Два блока A/B/B/A по 2500 вызовов. Медианы CPU потока 3471,875 → 184,375 мкс с подготовкой исходного состояния. Число запросов памяти 56 → 1, байты 3 682 220 → 66 496. Время целого тика и FPS не измерены. [Метод и ограничения](evidence/iteration-0419/README.md) · [Серии](evidence/iteration-0419/cpu.txt)

## E0328 /0326 — проверки допуска позы GetEye

На холодном частичном ASB число проверок ActorPoseReadAllowed сократилось с 193 до 101, а проверок VM с 405 до 313 в обоих профилях GAME. Совпавших границ Look и FaceTag 46. Сопоставимое время CPU остаётся отдельной задачей. [E0328](evidence/iteration-0326/README.md)

## E0327 /0325 — проверки VM на GetEye

На холодном частичном ASB число проверок VM сократилось с 509 до 405 в обоих профилях GAME. Счётчик проверки владельца для этого запроса равен 52. Сопоставимое время CPU остаётся отдельной задачей. [E0327](evidence/iteration-0325/README.md)

## E0326 /0324 — выделение при повторном GetEye

В обоих профилях повторный запрос 141 сократил число временных heap-аллокаций с 1 до 0 и выделенные байты с 17 000 до 0. GAME резервирует 16 504 байта статической памяти для полного синхронного снимка. Сравнение CPU остаётся отдельной задачей. [E0326](evidence/iteration-0324/README.md)

## E0325 /0323 — снимок FrameRead в GetEye

В открытом и частичном ASB копируемые метаданные сократились с 66 304 до 768 байт. Оба профиля сохраняют полный размер workspace. Компонент подтвердил выбор области обнуления. Сопоставимое время CPU остаётся отдельной задачей. [E0325](evidence/iteration-0323/README.md)

## E0324 /0322 — счётчики GetEye

| Открытый ASB с готовыми ресурсами | 7 584 | 175 | 49 512 | 66 304 |
| Частичный холодный SourcePose | 63 778 | 589 | 33 008 | 0 |
| Частичный холодный ASB | 72 787 | 652 | 49 512 | 66 304 |
| Повтор ASB в том же тике | 4 862 | 177 | 16 504 | 0 |

Плотное дерево и native XAnim/DObj дали одинаковое число проверок указателя для сопоставленных вызовов. Снимки и оставшиеся копии измерены на указанных участках GAME. Сравнение CPU с retail остаётся открытым. [E0324](evidence/iteration-0322/README.md)

## E0313 /0311 — функциональная проверка

24 plain и 24 ASan, GAME x86 и ABI 77/59. Connected контроль подтвердил доставку анимационного уведомления. Отсчёт GAME используется для порядка событий, время процесса — для супервизора. Измерений CPU, цены чтения или масштабирования не проводилось. [E0313](evidence/iteration-0311/README.md)

## E0312 /0310 — функциональная проверка

20 plain и 20 ASan, GAME/ABI PASS, native сервер зафиксировал 10 состояний INIT. Время запуска в receipt служит только учёту watchdog. Измерений CPU, стоимости pose/window или масштабирования не проводилось. [E0312](evidence/iteration-0310/README.md)

## E0311 /0309 — проверка происхождения и регрессия ASB

Два набора по 16 plain и 16 ASan, отдельная GAME/ABI PASS. Изменённый receipt и чистые проверки владельца требуют последующей оценки стоимости после полной семантики. Измерений CPU, wall и масштабирования в E0311 не было. [E0311](evidence/iteration-0309/README.md)

## E0310 /0308 — функциональная проверка чтения ASB

ASB 16 plain/16 ASan, фазовый допуск и финальная публикация 20 plain/20 ASan, отдельная GAME/ABI PASS. Измерений CPU, wall, памяти и масштабирования не проводилось. Перед активацией оценить повторные проверки VM task membership, свёрку заголовков и удержание snapshot до финальной точки публикации. [E0310](evidence/iteration-0308/README.md)

## E0309 /0307 — функциональный time/provenance bridge, не benchmark

Windows VPS/MSVCx86,без3D процесса.32plain/32ASan groups,2origin offsets,actual clock bridge и authored vector transport/certificate retirement. [Validation](evidence/iteration-0307/COMPONENT_VALIDATION.json). CPU/wall/memory/copytime/actor scaling не измерялись;убраны толькоintroduced draft duplicate logical/reply stages,скоростнойэффект не заявляется. Remainingstack/receiptcopies/taskscans требуютcostreviewпослесемантики. ActiveGAME/ABIreuseunchanged;originalENGINE/GAMEreference,2мснеacceptance.

## E0308 /0306 — неприменённый provenance prototype, не speed result

VPS/Windows/MSVCx86,без3D процесса.16plain/16ASan functional groups,12actual VMreceipts/config;4transport/4retirement checks иexpectedGAMErefusals;322compilerdeps exact. [Validation](evidence/iteration-0306/COMPONENT_VALIDATION.json). CPU/wall/memory/scaling/alloc/copytime не измерялись;source-level issuer не выделяетheap,ноstack/receiptcopies/task_member scans pendingcostreviewbeforeactivation. Нетсравненияскоростисoriginal/целойигрой. ActiveGAME/ABIreuseunchanged;originalENGINE/GAMEreference,2мснеacceptance.

## E0307 /0305 — reachability, без измерения производительности

Windows VPS/MSVC x86,без3D процесса.8plain/8ASan functional cases:4no-notify controls и4deliberate backend refusals. [Receipts](evidence/iteration-0305/COMPONENT_VALIDATION.json) содержат source/binary/input hashes;CPU/wall/memory/copy/alloc/scaling здесь не измерялись,matchedoriginal comparison отсутствует. Это не speed benchmark. GAME/ABI reused unchanged. Costreview послеобщейсемантики,originalENGINE/GAMEreference,2мснеacceptance.

## E0306 /0304 — semantic ASB/frame ownership component

ТотжеVPS/Windows/MSVCx86,без3D процесса.18control/29candidate plain+ASan,realASB/full60bank/headmatrix,9late reads restored bypriorE0303. [Receipts](evidence/iteration-0304/COMPONENT_VALIDATION.json) раздельно хранятprocessCPU/wall/memory какfunctional-run характеристики. НетmatchedruntimeperformanceA-B/scaling/general speed claim. GAME/ABI reusedunchanged. Sharedreadonly/clockowner semantics ещёpending;costreviewпослеобщейсемантики,originalENGINE/GAME reference,2мснеacceptance.

## E0305 /0303 — semantic component,не новый speed benchmark

Тот же Windows VPS/MSVC x86,без3D процесса.18control/28candidate plain+ASan;9late resource-backed source reads иowner refusals подтверждают priorE0303 semantics. Full60Scriptedbank иrun166,base47Face/4models/104bones. [Receipts](evidence/iteration-0303/COMPONENT_VALIDATION.json) раздельно хранятprocessCPU/wall/memory какfunctional-run характеристики;matched runtime A/B/scaling/general speed claim отсутствуют. GAME/ABI reusedunchanged. Costreview послеобщейсемантики,originalENGINE/GAME reference,2мснеacceptance.

## E0304 /0302 — функциональная композиция,не новый speed benchmark

Тот же VPS/Windows/MSVC x86,без3D процесса.22control/34candidate plain+ASan,real4models/47clips/104bones,9late reads restored by priorE0303. [Receipts](evidence/iteration-0302/COMPONENT_VALIDATION.json) хранят отдельные processCPU/wall/memory как характеристики функционального запуска. Нет matched runtime performance A/B,actor scaling или общего прироста игры. GAME/ABI reused unchanged source;costreview послеобщейсемантики,original ENGINE/GAME reference,2мснеacceptance.

## E0303 /0301 — функциональный контроль контекста, не runtime benchmark

Тот же Windows VPS/software OpenGL environment;game/render не запускались. Parentaf5fd4f7706bbf0dc949d52e4fdb38ff752ae20b,candidate src3ceeb3d9e35de33e46a14e4a81128693cc2e243b,MSVC x86.24control/26candidate plain+ASan,три late command refusals→acceptances;GAME/ABI PASS. BuildSHA3d246f46e4865940b0c7d955d0f17cf669d498b0bcaafa7e6b0cec29a2974ae7/4079104B,60TUs,2090existingwarnings. Build wall67.264s; supervisor CPU отдельно в [receipt](evidence/iteration-0301/GAME-build.json),не whole compiler/runtime CPU. Нет повторных runtimeA/B/scaling/memorycost measurements иприростаигры. Producerне добавляетAnimTreeclone/аллокацию/elapsedstep; новый stage seal имеет необходимое lifetime назначение. Quantitativecost review после общей семантики,original ENGINE/GAME reference,2мснеacceptance.

**0300/E0302 — performance NR.** Control3/candidate14 functional cases per plain+ASan:1vs2VM buckets доyield, одинаковые4actorbuckets+2latephases ипо1Begin послеfinish. Это гранулярность продолжения, не CPU speedup/снижение работы. GAME/ABI PASS; runtime A/B отсутствует. New receipt/check cost включить в последующий semantic cost review; softwareFPS/полныйSV/2мс claims отсутствуют. [Evidence](evidence/iteration-0300/README.md).

**0299/E0301 — performance NR.** Qualitative control/candidate:2versus1currentVM buckets beforefirstyield;both completed witness5buckets/3actors/oneBegin each. Это budget granularity,неCPU speedup/снижение работы.35candidate cases perplain+ASan,GAME/ABI functional PASS. New receipt/check/copy cost pending semantic cost review;no A-B,no wholeSV/FPS/2мс claim. Build wall75.9859475s is compilation receipt,Python supervisorCPU не полныйcompiler tree инеGAME. [Build](evidence/iteration-0299/GAME-build.json).

**0298/E0300 — performance NR;src unchanged.** New8case plain+ASan functional composition,not timedA/B. Original-resource sparse step/receipt/cancellation qualified;phase numeric witnesses are local test values,not campaign timing. Existing GAME/ABI reused,no repeated unchanged benchmark. Yield-granularity discrepancy is an architectural finding,not measured speedup. Whole-game/2мс claims absent. [Evidence](evidence/iteration-0298/README.md).

**0297/E0299 — performance NR.** General typed command admission изменён;61control/91candidate functional cases,retained43phase/139Scripted plain+ASan/GAME/ABI PASS. Измеряемого ускорения нет. Функциональный paused softwareGL run1761.440983wall/5568.765625totalCPU s/565334016peakWSB содержит startup/client/GAME/renderer и не является GAME benchmark. CPU всех threads процесса,не supervisor и не полныйtick. Target logical7000 не проверен. Новая prospective closure требует cost accounting после семантики;comparisonoriginal/equivalentwork,CPUwall/copies/allocations/checks/traversals/scaling/memory и физическийGPUfullperformance остаются обязательной областью последующей проверки. [Receipt](evidence/iteration-0297/GAME_ACCEPTANCE.json).

**10декабря — обязательный original reference и границы VPS.**2мс не acceptance criterion. После общей семантики измерять AnimTree copies/bytes,allocations,checks/owners/phases/resources,passes,command work and actor scaling;при равной работе по возможности original ENGINE/GAME на том же оборудовании. На VPS isolatedCPU/counters/memory,wall/ожидания/вытеснение отдельно;softwareFPS/frametime/camera не hardware metrics. Full comparative game performance отложен до физическогоGPU и не блокирует архитектуру. Новых performance измерений этим изменением регламента нет.

**E0298/0296 — functional restoration, no benchmark.**15control/23candidate cases/config plain+ASan; GAME60TUs/4076544B,build wall65.0056026s (supervisor accounting,not aggregate compiler CPU). Contact during cooldown does required work previously skipped; no speedup/full-tick/FPS/A-B claim. [E0298 / контактный damage и новый runanim frontier](evidence/iteration-0296/README.md)

**E0297/0295 — diagnostic whole-process accounting ONLY.** Windows VPS,llvmpipe26.3.1,sourceb80197ac7d19ee6dbeb936fffc3eaa28de6c0775,GAME63d5a7c1ef54b7cac9cc0ce3239d2826ba56fb8a116ae079871626fed04fcea8,one420s owned run. CPU1191.015625s/user1164.671875/kernel26.34375,wall420.2811289s,peakWS561516544B/pagefile810668032B. No control/candidate,A-B/repeats or hardware-performance conclusion. Includes loading/CPU renderer; target4300 not reached. [E0297 / связанный Look audit и batched acceptance](evidence/iteration-0295/README.md)

**E0296/0294 — functional restoration, no benchmark.**54control/198candidate cases/config plain+ASan; GAME60TUs/4076032B,build wall60.8304805s. Receipts CPU/wall/memory are accounting, no A/B/throughput/full-tick/FPS claim. [E0296 / typed NODES и eye retiming](evidence/iteration-0294/README.md)

**E0295/0293 — архитектурная команда, без benchmark.** Control6/candidate275cases/config plain+ASan; CPU/wall/memory в receipts — учёт процессов. GAME60TUs/4075008B,build wall63.7250052s. Нет A/B/CPU gain/full-tick/throughput claim. Дополнительные named checks — correctness fence для нового допуска, не заявленная оптимизация. [E0295 / NODES command stage](evidence/iteration-0293/README.md)

**E0294/0292 — original-source qualification, no performance measurement.**5pinned regions/2closed functions/current source checks PASS. GAME/ABI and E0292/E0293 component results reused with unchanged dependencies. No new build/run CPU/wall/memory or A/B/full-tick claim. [E0294 / native NODES и границы Look frame](evidence/iteration-0292/README.md)

**E0293/0291 — функциональная классификация, без benchmark.** Parent57/candidate76cases/config plain+ASan; сохранены CPU/wall/peak-memory receipts. GAME60TUs,build wall62.4025814s,4075008B. Ни сокращение active full-tick, ни CPU/throughput/memory gain не измерялись. E0292 неизменные230/config повторно не запускались. [E0293 / Stop и исходная Look цепочка](evidence/iteration-0291/README.md)

**E0292/0290 — функциональное исправление, benchmark отсутствует.** Control3, candidate230/config plain+ASan; CPU/wall/peak memory сохранены как учёт процессов. GAME build wall78.4794266s,60TUs/4075008B; это не нагрузка сервера. Нет A/B throughput/full-tick/ускорения/memory-gain. Архитектурный допуск принят по оригинальной stop semantics и компонентной корректности. [E0292 / независимые команды Look](evidence/iteration-0290/README.md)

**E0291/0289 — static source proof and user functional log, no benchmark.**20spans/18tables/6closed helpers/3paths verified; no new native/GAME compile/run or A/B. User QPC/OPT_FRAME result after GSC failure is not active full-tick CPU evidence; no speed claim. Reuse fresh fa1c2ac full build/ABI and existing component results. [E0291 / lexical outputs and new user frontier](evidence/iteration-0289/README.md)

**E0290/0288 — static notify/source qualification, no performance measurement.** Source verifier PASS,10ENGINE spans/4closed functions plus named original GAME event boundaries. No new compile, native component/game process or CPU/wall/memory A/B. Active GAME and existing component results reused; no speed claim. [E0290 / native notify source flow](evidence/iteration-0288/README.md)

**E0289/0287 — functional native field case, not benchmark.** Final2x86 compile/link/run configurations,1case each,warnings0; earlier1rejected ABI/2scalar passes retained. Process CPU/wall/peak memory are accounting, not A/B or speed/full-tick/memory-gain proof. ASan instruments host only. GAME unchanged/results reused. [E0289 / genuine WORLD dynamic fields](evidence/iteration-0287/README.md)

**E0288/0286 — functional original WORLD component, not benchmark.** Two fresh x86 host compile/link/run configurations,1case each, warnings0. Process CPU/wall/peak memory are in plain/ASan-host receipts; original code is uninstrumented. No A/B, full-server/component throughput or memory-gain claim. Production GAME unchanged/results reused. [E0288 / native WORLD class-cache aliases](evidence/iteration-0286/README.md)

**E0287/0285 — source investigation only.** No new execution or performance measurement. E0286 78Sessions and GAME receipts reused because source dependencies did not change;24source spans are not runtime tests or throughput evidence. [E0287 / genuine native producer route](evidence/iteration-0285/README.md)

**E0286/0284 — ownership protocol, no benchmark.**78Sessions plain+ASan, proposal GAME `a9e99350d1c4ea1fb6246fc40dcd2e1395794b054964b799fe67ddee8afb4110`. Native success unavailable in unit producer; no native graph throughput/CPU/full-server or comparative memory claim. [E0286 / late protocol and native producer boundary](evidence/iteration-0284/README.md)

**E0285/0283 — architecture proposal, no benchmark.**58Sessions plain+ASan and GAME `1f9b675455dbb50c8fd71896578d4d4aa3574fd4dddcbc393c8db1b19e9fd90b`. Actual x86 two-row/four-operation ledger168B, record24B, without Frame/Value copies; no comparative memory/CPU/full-server claim. CPU/wall in receipts describe processes. [E0285 / canonical INIT operation provenance](evidence/iteration-0283/README.md)

**E0284/0282 — architecture proposal, no benchmark.**38Sessions plain+ASan, proposal GAME `a607326dc1530b69baa991fe7415ff88b3891a1d19e330dab29b21faf8f5eb0d`; active source/build reused. CPU/wall receipts are process metadata; no throughput/full-server or comparative memory claim. [E0284 / constructed-aitype Task owner](evidence/iteration-0282/README.md)

**E0283/0281 — functional ownership qualification, no benchmark.**16Sessions plain+ASan; CPU/wall in receipts describe processes, not throughput. Exact unchanged E0282 proposal GAME/build reused; no full-server or comparative memory claim. [E0283 / multi-row lifetime and actual consumers](evidence/iteration-0281/README.md)

**E0282/0280 — architecture proposal, no benchmark.**32Sessions plain+ASan and proposal GAME `c136b233f078da63a33dabdef61f7316b8220a299322ef805f838245201007f5`; active source/build reused. One bounded birth ledger allocation during opt-in startup; no retained Frame/Value copies/new MAIN pin. No CPU/full-tick gain or comparative memory claim. [E0282 / isolated Task lifetime handoff](evidence/iteration-0280/README.md)

**E0281/0279 — architecture proposal, no benchmark.**10Sessions plain+ASan, proposal GAME `f0bd24ec1e3862a4756f934f189d5e294ad80c7238e183535741717d54d359d9`; active source/build reused. No CPU/full-tick gain or new retained-memory claim. [E0281 / isolated initial Task-owner proposal](evidence/iteration-0279/README.md)

**E0280/0278 — owner diagnostic, no performance experiment.**4new constructor Sessions plain+ASan and pinned original boundary verification PASS. E0279 source/build/32comparison trials are unchanged and reused; process metadata from this probe is not throughput or a full-tick result. [E0280 / original postinit and constructor owner](evidence/iteration-0278/README.md)

**E0279/0277 — fixed archive A versus variable ledger B.** KVM4vCPU/Windows Server2025/MSVC x86 /O2, candidate src `8d4fbe69f7bdd68705ace41a48a6b234d6522be0`.32fresh trials,4/variant/depth2/4/8/14,100Sessions+2warmups,ABBA BAAB. Child776→328/392/520/712bytes; checkpoint max1456→528/592/720/912 (not lifetime peak), same calloc calls/requested bytes −1408/1344/1216/1024 per Session. Whole-Session paired CPU medians .9928/1.0256/1.0265/.9489, all ranges cross1; CPU gain/full-tick not established. CPU/wall/process peaks/raw binary/input hashes in [E0279 / variable live-depth ledger](evidence/iteration-0277/README.md).

**E0278/0276 — fixed archive B versus live StackTask A.** KVM4vCPU/Windows Server2025/MSVC x86 /O2, exact src `2344a0ea62df0f5380eea1a13ed756c43ab5587f`.4samples/profile at depths2/4/8/14,100Sessions+2warmups, ABBA BAAB. Fixed776 vs528child bytes; observed two-checkpoint max1456 vs1056, not lifetime peak; calloc-only +8calls/+3224requested bytes/Session. Full Session paired CPU B/A medians .9812/1.0759/.9617/.9940; no general gain and depth4 slower. CPU/wall/ranges/process memory/raw hashes in [E0278 / fixed frame ledger measurements](evidence/iteration-0276/README.md). No variable candidate or full-tick measurement.

**E0277/0275 — owned transport reconstruction, no A/B.**32baseline/44candidate public Actor-plan Sessions; GAME `059fe49c1c76ea5d8691ba017fedb44e8b73cb76d9ec20766f634ab8c5e5a3bc`. Existing non-owned/common suites reused by unchanged branch/transaction proof. Process CPU/wall/memory metadata are not throughput or full-tick measurements; fixed-frame archive cost remains the next measured question. [E0277 / public Actor-plan owned event archive](evidence/iteration-0275/README.md)

**E0276/0274 — typed ownership reconstruction, no A/B.**16baseline/36candidate+28fresh regressions; GAME `5c93048dad4bac774fc8098bd5fe1ec581ec5604eccdebe96cfec318c897930b`. Ordinary parent membership moved before typed predicate is the regression reason. CPU/wall/memory process receipts support reproducibility only, no full-tick speed result. [E0276 / typed prepared child event release](evidence/iteration-0274/README.md)

**E0275/0273 — namespace ownership reconstruction, no A/B.**16baseline/44candidate+46fresh inline regression Sessions; GAME `6d684871a5c2806a8f795ad9359638bab23e707863be47a877dcda10ebf4fda8`. Shared profile/root change is the inline rerun reason; unchanged timed/checkpoint suites reused. CPU/wall/memory process receipts support reproducibility only, no server-tick/renderer speed claim. [E0275 / immutable physical event root seal](evidence/iteration-0273/README.md)

**E0274/0272 — physical owner diagnostic, no A/B.**32fresh VM/Session component Sessions, original metadata private; GAME `28c8310b58dad03cf1719f27a07bc0019d9a77ee8d9215a7daf81fe29376e692` and unchanged archive regressions reused. Process CPU/wall/memory receipts are reproducibility metadata, not full tick or speed results. [E0274 / allocated R243 event owner diagnostic](evidence/iteration-0272/README.md)

**E0273/0271 — matcher storage ownership, no A/B.**8baseline/32candidate Sessions; unchanged simple-event/child/timed/GC/COW/Task-reuse matrices reused. GAME `28c8310b58dad03cf1719f27a07bc0019d9a77ee8d9215a7daf81fe29376e692`. CPU/wall/memory process receipts support reproducibility only; no speed/server-tick claim. [E0273 / Task-owned waittillmatch filter archive](evidence/iteration-0271/README.md)

**E0272/0270 — child ownership reconstruction, no A/B.**6baseline/28candidate Sessions, existing E0271 shared transaction suites reused. GAME `dec43d57578327b5929af06586b06d885689a23a166527744854b5617c36e676`. CPU/wall/memory process receipts support reproducibility only, no server-tick/renderer speed claim. [E0272 / released immediate child event archive](evidence/iteration-0270/README.md)

**E0271/0269 — ownership reconstruction, no A/B.** E0270 baseline20 reused, candidate24Sessions plus changed timed/shared-storage suites plain+ASan. GAME `183a76ff4c70afdbc3fb30eb3b6e7ff4ba4534a47788d88efd45e6f4965553a3`. CPU/wall/memory process receipts support reproducibility only, no server-tick/renderer speed claim. [E0271 / private inline event archive and committed delivery](evidence/iteration-0269/README.md)

**E0270/0268 — event transport diagnostic, no A/B.**20baseline Sessions; production unchanged, GAME `47f4e2ef14553735f8c22ac7fb167dcbaa3cc62860e9e155e41e07c5bcd9371d` reused. CPU/wall/memory process receipts support reproducibility only, no server-tick/renderer speed claim. [E0270 / actual waittill transport and owner contract](evidence/iteration-0268/README.md)

**E0269/0267 — semantic copied animation identity, no A/B.**2baseline/18candidate Sessions; GAME `47f4e2ef14553735f8c22ac7fb167dcbaa3cc62860e9e155e41e07c5bcd9371d`. CPU/wall/memory process receipts support reproducibility only, no server-tick/renderer speed claim. [E0269 / copied animation binding identity archive](evidence/iteration-0267/README.md)

**E0268/0266 — semantic class3 identity, no A/B.**2baseline/14candidate GAME-component Sessions. GAME `017437d18efce5fe601c4269ca99008e43782df48b0b353824f8bfa5597e1877`. CPU/wall/memory process receipts support reproducibility only, no server-tick/renderer speed claim. [E0268 / actual GAME class3 VehicleNode identity archive](evidence/iteration-0266/README.md)

**E0267/0265 — semantic identity, no A/B.**2baseline/14candidate GAME-component Sessions; real registry epoch rebuild and unchanged old tuple. GAME `d542018c0a94574388d52109078d6c14916c2806ca823370ad29db9f28fe471c`. CPU/wall/memory process receipts are reproducibility data, not full server tick/renderer performance. [E0267 / actual GAME Node identity archive](evidence/iteration-0265/README.md)

**E0266/0264 — semantic owner admission, no timing claim.**2baseline/12candidate Sessions total; real mutable field/COW outcomes408/402/10/91 and0archive array-root visits. GAME `f1eb365b929e7f328279104bceac89a230d39d8024c56597e411568bc1b17fb2`. CPU/wall/memory process receipts are reproducibility data, no A/B or inferred server tick gain. [E0266 / mutable anim singleton archive](evidence/iteration-0264/README.md)

**E0265/0263 — semantic owner admission, no timing claim.**2baseline/12candidate Sessions total; four copied metadata operands,0archive array-root visits. GAME `fe5318e16c65e24ab7df76f8958bfa5daa1e5e5c8498b62fe235b1a24c9e1943`. CPU/wall/memory process receipts retained only for reproducibility; no A/B or inferred full tick gain. [E0265 / Runtime-copied animation namespace archive](evidence/iteration-0263/README.md)

**E0264/0262 — conformance research, no timing change.**12new public Sessions total, original literal/type/dispatch source qualification, no new native/game run or A/B. Unchanged GAME `3e5cde760ccd2e9e6b9573b77c246d8fd5a6ec9bb45011c3b54ecaa286a056e0` reused; component CPU/wall/memory receipts do not imply speed or server tick cost. [E0264 / original Function comparison refusal](evidence/iteration-0262/README.md)

**E0263/0261 — semantic comparison, no timing claim.**6public Sessions total plus classic/refusal leaves; natural collector ID4→3/3live arrays and COW401/402 outcomes. GAME `3e5cde760ccd2e9e6b9573b77c246d8fd5a6ec9bb45011c3b54ecaa286a056e0`. Compiler/component CPU/wall/memory receipts retained, no comparable A/B and no inferred full tick gain. [E0263 / owned COW Array reference comparison](evidence/iteration-0261/README.md)

**E0262/0260 — semantic reconstruction, no speed claim.**6original native cases,6public Sessions total plus classic/refusal leaves; GAME `45c05aacf522b476691f5f028804347631d3789c66bd56679c8590d0f26fd67a`. CPU/wall/memory process receipts retained for reproducibility only, no comparable A/B or full server tick measurement. [E0262 / typed object-reference comparison](evidence/iteration-0260/README.md)

**E0261/0259 — semantic admission, no timing comparison.**2baseline/14candidate Sessions total; saved401 versus mutated Struct402 and direct GC/COW roots verified. GAME SHA1bb1cec44e870456cdb875d253b5e5e23528669717e27769aa756b5472c5781d. Compiler/component CPU and wall receipts are not full tick performance; no speed claim. [E0261 / Runtime-owned Struct wait identities](evidence/iteration-0259/README.md)

**E0260/0258 — architectural owner restoration, no CPU/wall A/B.** In isolated candidate actual child fields3→0, orphan root1→0, sharedrefs2→1;44Session checks across plain/ASan VM/Session. Candidate GAME60TUs/link SHA780f2cca9f31e34f68ee9ce3315e5951fbc61a880018019604b5d7dac98344cc, inactive. Resource receipts describe components/builds, not full server tick cost; no performance gain claimed. [E0260 / isolated child-retirement facade patch](evidence/iteration-0258/README.md)

**E0259/0257 — functional owner baseline, no timing comparison.** Actual external GAME free leaves3old fields, orphan mark/root1 and sharedrefs2;3plain processes PASS. Component executable SHA6a90645647e2e6949d2076de5cc60699ea7938d85aa74e9dd4bf1ce5f757a720, src3ea2cbe8305ece13f1f2662cb49d0b81723f1c43. Compiler/process CPU/wall/memory receipts describe this diagnostic, not full GAME tick cost; no performance A/B or speed claim. [E0259 / actual GAME free and Session field roots](evidence/iteration-0257/README.md)

**E0258/0256 — no timing experiment.** Consumer mapping/source audit only; source unchanged `3ea2cbe8305ece13f1f2662cb49d0b81723f1c43`. Reused GAME SHAab33333237807f245c546bdb53d1735f8cb8836dd226d5bd28771d51072de37a and E0257 component evidence.112direct/36indirect references are static inventory counts, not dynamic call frequency, CPU cost or whole-server performance. No A/B or FPS claim. [E0258 / GAME free owners and missing invalidation boundary](evidence/iteration-0256/README.md)

**E0257/0255 — semantic field lifetime restoration, no timing series.** Functional before/after:3stale rows removed, orphan GC root1→0, surviving shared refs2→1; natural COW mutation changes from detach to in-place.2baseline Sessions,6candidate/config plain+ASan; GAME60TUs/link/2090existing warnings SHAab33333237807f245c546bdb53d1735f8cb8836dd226d5bd28771d51072de37a. No CPU/wall A/B or full server speed inference; receipt resource counters account for component processes only. [E0257 / committed exact entity field retirement](evidence/iteration-0255/README.md)

**E0256/0254 — semantic entity archive admission; no performance series.** Before4Sessions/plain; after13Sessions/config plain+ASan and fresh GAME60TUs/link/2090existing warnings SHA8aeee62d2e5dd098ad10ae86069ec6db77c947851b60c124f6a14290c7a79689. This is ownership/domain restoration, not a speed candidate; receipt CPU/wall/peak-memory are process accounting with no A/B or full server extrapolation. No software FPS/game benchmark. [E0256 / owned entity archive identity](evidence/iteration-0254/README.md)

**E0255/0253 — actual native object-owner qualification, no performance series.**2cases/config plain+ASan-host, warning-free compile; CPU/wall/peak-memory fields account for whole component processes only. No timing A/B or full server extrapolation; native code is not ASan-instrumented. Exact-source E0253 GAME reused SHA9523e3ae4772e5271b920d9ee9e7501651b88853be25ddaa30fd10da346e2945. No software FPS/game benchmark. [E0255 / native entity cache and last reference](evidence/iteration-0253/README.md)

**E0254/0252 — ownership qualification, no performance series.**6public Session cases/config plain+ASan PASS, zero new compiler warnings. CPU/wall/peak-memory fields in receipts account for whole authored component processes; no A/B speed claim or full-tick extrapolation. Production unchanged; same-source E0253 GAME60TUs/link reused SHA9523e3ae4772e5271b920d9ee9e7501651b88853be25ddaa30fd10da346e2945. No software FPS or actual game measurement. [E0254 / held entity and native object owners](evidence/iteration-0252/README.md)

**E0253/0251 — typed C-scope ownership, no timing series.** Fresh scoped6/R203 refusal2/grandchild7 Sessions/config plain+ASan PASS. New private Runtime scope/layout and child condition compiled with actual consumers; GAME60TUs/link/2090existing warnings SHA9523e3ae4772e5271b920d9ee9e7501651b88853be25ddaa30fd10da346e2945. Compile/function CPU/wall/memory are accounting only; no speed/full-tick estimate. [E0253 / typed prepared script scope](evidence/iteration-0251/README.md)

**E0252/0250 — new lifetime role acceptance, no timing series.** Fresh7Session/config plain+ASan: depth2/retired map parent/actual slot reuse4/control-selected due ordering/cancel/OOM/reentry PASS. Production/source unchanged; E0251 GAME SHAc0a51d96f13719840c341f832695d73aa97f5edbd99cccf4fe62517962cfb23d/60TUs/link/2090existing warnings reused. Child CPU/wall/memory describe compile/function accounting, not acceleration or full server tick. [E0252 / actual grandchild and retired map parent](evidence/iteration-0250/README.md)

**E0251/0249 — child/parent ownership correctness, no timing series.** Fresh child6 +quiet5 +phase6 6 Sessions/config plain+ASan PASS; exact sequence103,7,20,9,21,10,8, real returns and due ordering preserved. GAME60TUs/link/2090existing warnings SHAc0a51d96f13719840c341f832695d73aa97f5edbd99cccf4fe62517962cfb23d. Compile/function CPU/wall/memory are accounting only; no speed/full-tick estimate. [E0251 / actual R243 child borrow release](evidence/iteration-0249/README.md)

**E0250/0248 — quiet handoff correctness; no timing series.**5initial-stop +6phase6 Sessions/config plain+ASan PASS. Natural initial-stop result8, preserved due100/current-exclusive delivery, cancel/OOM/reentry terminal release; no speed/full-tick estimate. GAME60TUs/link/2090existing warnings SHA70c16d59bbe25cec3ac8dd9d00f1c568e989f61b8d6c5576b4bb3f30bc46487d; child CPU/wall/memory are compile/function accounting only. [E0250 / initial-stop quiet handoff](evidence/iteration-0248/README.md)

**E0249/0247 — released entry ownership, no timing series.** Fresh genuine Session plain+ASan: normal pair8,8, first selected archive already owned before animation provider, four targeted cancel/reentry/OOM/partial-interval cases PASS.6Sessions/config; compile/function CPU/wall/memory are accounting only. GAME60TUs/link/2090existing warnings SHA134ec10a4ca2ced791da039166405dcc3b72f1a8c38933cd4f527c8704083ffa; no speed/full-tick estimate. [E0249 / released owned Actor entry](evidence/iteration-0247/README.md)

**E0248/0246 — ownership correctness comparison; no speed series.** Control/selected genuine Session both report8,8 after fix; selected baseline replacement refused due external refs2. Final Session and capacity plain+ASan PASS; archive/array/queue functional regressions PASS with documented final-delta reuse. Fresh GAME60TUs/link/2090existing warnings, SHAf9c772c378465f98735cb4dedea6b7b18018bcca79ace264cf69c342ef0c1f2d. CPU/wall/memory in child receipts are compile/function accounting, not an A/B or full server-tick measurement. [E0248 / Session MAIN archive ownership](evidence/iteration-0246/README.md)

**E0247/0245 — new root-owner functional acceptance, no timing series.** Fresh actual VM fixture plain+ASan; results7,10/control and selected, root ownership/refusal/lifetime PASS. Production/source unchanged, E0246 GAME SHA6b896273a383629b4f960a4880c25d7d98d6d3f5641583eb4176bdc9b7cf37db/60TUs/link/2090existing warnings reused. Child CPU/wall/memory describe compile/function accounting, not an A/B or server-tick estimate. [evidence/public VM root bootstrap](evidence/iteration-0245/README.md)

**E0246/0244 — architecture/provenance, no performance series.** Six real VM paths return7,91,7; identity refusal and queue regression plain+ASan PASS. GAME60TUs/link,4059648bytes/SHA6b896273a383629b4f960a4880c25d7d98d6d3f5641583eb4176bdc9b7cf37db,2090existing warnings. Direct compact identity validation is an ownership boundary change, without a measured optimization/full-tick claim. Receipt CPU/wall/memory are compile/function accounting. [evidence/function and level archive owners](evidence/iteration-0244/README.md)

**E0245/0243 — architecture/correctness, no timing series.** Selected actual R237 queue parks/resumes against control with equal18,42,17,11,99, two array profiles/plain+ASan; fresh relevant regressions PASS. GAME60TUs/link,4059648bytes/SHA74580f515e6f450e0600743cb0e8482bf82079bd2ecb2316b834c2441acdc54a,2090existing warnings. Receipt CPU/wall/memory describe compile/function execution, not acceleration/full-tick cost. [evidence/queue-owned timed-wait continuation](evidence/iteration-0243/README.md)

**E0244/0242 — architecture/correctness, no performance series.** Independent archive-array roots/COW/remap pass actual VM/entry/scheduler tests in two cookie profiles plain+ASan; core/storage regressions pass. GAME60freshTUs/link,4056064bytes/SHAbcdc05a3d58a33cdaeeef57c4dfa0628fe80b572e3ac9995a9b5f40abef92783,2090existing warnings. Child CPU/wall/memory in receipts are build/function accounting, not an A/B or full server-tick measurement. [evidence/archived array ownership](evidence/iteration-0242/README.md)

**E0243/0241 — architecture/correctness, no performance series.** Owned continuation core passes natural VM wait/replay and storage regressions plain+ASan. GAME60freshTUs/link,4055552bytes/SHAd56c489844b91d7a77578c94927c2ae1aba6a1eb0190563f5e5334a7f0897b76,2090existing warnings. Compile/functional child CPU/wall/memory are accounting only; no server-tick or memory-saving claim. [evidence/owned wait archive core](evidence/iteration-0241/README.md)

**E0242/0240 — functional lifetime result, no timing series.**7focused owner groups/config plain+ASan,12fences and real handle remap. Process CPU/wall/memory in [evidence/native argument lifetime](evidence/iteration-0240/README.md) describe diagnostic compile/run only; no latency, tick or speed inference. Existing native argument and numeric measurements were not repeated.

**E0241/0239 — functional numeric publication, no performance series.** Two diagnostic configurations,297936comparisons each, real production VM/Session/import and complete native364byte closure. Commands/CPU/wall/peak-memory are functional process accounting in [evidence/native numeric publication](evidence/iteration-0239/README.md), not native latency, active server-tick cost or acceleration. Prior E0022 arg cost remains historical; no repeat profiling.

**E0240/0238 — no new performance measurement.** Reused source-qualified E0022 arg expansion101.476..149.479ns/call of sampled exclusive QPC wall in four historical stance stack cells.3complete source blobs match; fresh32/280layout is a diagnostic only. No CPU/tick estimate, updated native-handler weighting, A/B candidate or speed claim. See [evidence/native argument boundary](evidence/iteration-0238/README.md); keep original timing/overhead/memory records in iteration0020 rather than relabelling them current.

**E0239/0237 — Required CRC cost, no acceleration claim.4ABBA blocks/8runs per source at64KiB: CPU medians0.914062/3.601562s, wall0.924877/3.645468s, paired+287.49%; zone peak/count unchanged. Control lacks native stream checks, so this is not an optional optimization gate or full-tick estimate. [Raw comparison](evidence/iteration-0237/benchmark.json). E0238 retained as historical source-qualified16KiB result.** [evidence/native stream CRC restoration](evidence/iteration-0237/README.md)

**E0238/0236 — 16KiB REJECTED.8release runs/variant in4ABBA blocks: CPU medians0.953125/1.125000s, wall0.966897/1.120280s; paired CPU+17.14%. Peak requested zone288432→140976bytes, allocations4632unchanged. Retain64KiB under5% regression gate; no full-engine/tick inference. [Raw metrics/commands/hardware/hashes](evidence/iteration-0236/benchmark.json).** [evidence/native current-open and rejected16KiB](evidence/iteration-0236/README.md)

**E0237/0235 — Contract diagnostic, no speed claim.11native ZIP groups/69B/1branch/plain+ASan/live0 and105VFS. Production/4binary hashes unchanged; E0236 ENGINE build reused. Component CPU/wall/memory recorded, no allocation-pool/whole-reader performance inference.** [evidence/native ZIP reopen owner](evidence/iteration-0235/README.md)

**E0236/0234 — Correctness only, no speed claim.56native cases/35admitted/21rejected/11RNGcalls and100VFS/plain+ASan; control9+1differences→candidate0. ENGINE1TU+61objects/link/3DLLreuse. CPU/wall/memory and binary hashes retained in validation-summary; no path-latency or full server inference.** [evidence/native loose admission](evidence/iteration-0234/README.md)

**E0235/0233 — reader ABI/precedence correctness, no speed claim.** Windows VPS/x86 MSVC14.52:35native groups/6full functions2264B/86branches/plain+ASan,27real opens/23closes/27cookie checks.44production VFS groups, control4prefix differences→candidate0. ENGINE1freshTU+61qualified objects/link/3DLLreuse. [Commands/hashes/CPU/wall/memory](evidence/iteration-0233/validation-summary.json). No full reader branch-coverage, latency A/B or full server inference. [evidence/native reader ABI and prefixes](evidence/iteration-0233/README.md)

**E0234/0232 — path correctness/ownership, no acceleration claim.** Windows VPS/x86 MSVC14.52:100groups/3complete functions435B/13branches/plain+ASan;8control bounds+1ring lifetime differences→candidate0.40actual VFS groups,1freshENGINE TU+61qualified objects/link/3DLLreuse. [Commands/source/binary hashes and CPU/wall/memory](evidence/iteration-0232/validation-summary.json). Compilation/fixture timings are not path latency A/B or full server performance. [evidence/caller-owned OS paths](evidence/iteration-0232/README.md)

**E0233/0231 — ownership/quit-phase parity, no speed claim.** Windows VPS/x86 MSVC14.52:15groups/3complete native functions302B/10branches/plain+ASan;39allocations/39frees per backend,0live.35actual FS groups include real loaded lifetime/retention/repeat cleanup. ENGINE2freshTU+60qualified objects/link/3DLLreuse. [CPU/wall/memory, per-TU headers/dependencies/source/module hashes](evidence/iteration-0231/validation-summary.json). No full shutdown/game/tick or latency A/B inference. [evidence/explicit quit cleanup](evidence/iteration-0231/README.md)

**E0232/0230 — original-contract diagnostic, no performance claim.** Windows VPS/x86 MSVC14.52:13metadata traces,3complete original functions/788bytes including real61Bstack probe,39unchanged branches/plain+ASan;3recorded MSS resource boundaries,0tracked live owners after cleanup. [Commands/CPU/wall/memory and source/module reuse](evidence/iteration-0230/validation-summary.json). No full original audio/lexer/OOM execution or native/port speed inference; unchanged E0231 ENGINE/DLL build reused. [evidence/loaded metadata contract](evidence/iteration-0230/README.md)

**E0231/0229 — lifetime/content parity, no speed claim.** Windows VPS/x86 MSVC14.52:20stateful referenced-owner groups,2complete original functions/412bytes/18unaltered branches, plain+ASan;21allocations/21frees per backend,0live.32actual FS groups observe real zone lifetime deltas/retention. [CPU/wall/peak-memory/commands/build/module hashes](evidence/iteration-0229/validation-summary.json). ENGINE1TU+61qualified objects/link/3DLLreuse. No allocation-cost/latency A/B or full server-tick inference. [evidence/referenced metadata owner](evidence/iteration-0229/README.md)

**E0230/0228 — correctness comparison, no speed claim.** Windows VPS/x86 MSVC14.52:25pure/45id/100compare cases,4complete original functions/796bytes/34unchanged branches, plain+ASan; control2id+40comparison differences→0.28actual FS groups including real collision/metadata provider; ENGINE1TU+61qualified objects/link/3DLLreuse. [CPU/wall/memory, source/build/module hashes and commands](evidence/iteration-0228/validation-summary.json). No latency A/B or full server-tick inference. [evidence/native pak comparison](evidence/iteration-0228/README.md)

**E0229/0227 — semantic reconstruction, no speed claim.** Windows VPS/x86 MSVC14.52:90owner/query groups(75mark/6clear),7complete native functions+187Bregion,78unaltered conditional instructions, plain+ASan;26actual FS/ZIP groups. [CPU/wall/peak-memory/commands/build/module hashes](evidence/iteration-0227/validation-summary.json). ENGINE1freshTU+61qualified objects/link/3DLLreuse. No latency A/B claim is made for this correctness/layout change; resource receipts are not full-tick measurements. [evidence/native pack reference owner](evidence/iteration-0227/README.md)

**E0228/0226 — correctness comparison, no performance claim.** Windows VPS/x86 MSVC14.52; same15inventory/state groups, three complete native query bodies, previous/candidate production bodies; plain+ASan independently agree, control36string differences/candidate0. [Source/native/tool commands, build/module hashes and measured CPU/wall/peak memory](evidence/iteration-0226/validation-summary.json). One changed ENGINE TU+61qualified objects; no comparable A/B latency campaign requested for this semantic membership correction. Timings are resource receipts, not an acceleration or full-tick measurement. [evidence/loaded pack exports](evidence/iteration-0226/README.md)

**E0227/0225 — functional language policy reconstruction only.**7count/6attempt/17gate and17actual VFS/plain+ASan; E0226 corpus/tree control reused unchanged. ENGINE1freshfiles+61objects/link/3DLLreuse. [Commands/source/module/object hashes and CPU/wall/memory](evidence/iteration-0225/validation-summary.json). No paired performance/full-server/FPS claim.

**E0226/0224 — functional catalog reconstruction, no speed claim.**19C/native/57source records and17actual VFS groups/plain+ASan;51effective Steam files/2666entries versus archived57/2667control. ENGINE1freshfiles+61objects/link/3DLLreuse. [Commands/source/binary/object/dependency hashes/process CPU/wall/memory](evidence/iteration-0224/validation-summary.json). No full-server or software-FPS inference.

**E0225/0223 — functional storage/ownership investigation only.**19groups/20native functions/57source records→2667entries/plain+ASan. Host maps/string allocation differ from native STL internals, so timing is not an original/port performance comparison. [Commands/CPU/wall/memory/unchanged modules](evidence/iteration-0223/validation-summary.json). Production E0223 build reused.

**E0224/0222 — functional native/resource investigation only.**9native functions/14grammar+7file groups/57source records/plain+ASan;106value mismatches and fixed trace digest, no speed experiment. [Bounded commands/CPU/wall/memory and unchanged four-module hashes](evidence/iteration-0222/validation-summary.json). Production E0223 build reused; no software FPS/server-tick inference.

**E0223/0221 — functional reconstruction, no speed experiment.**17VFS/real UI gate,7native count comparisons and6native catalog-attempt reference traces, plain+ASan. ENGINE2freshTUs/60qualified objects/link/3DLLreuse. [Exact hardware/environment/commands, source/module hashes, per-process CPU/wall/memory](evidence/iteration-0221/validation-summary.json). No paired performance trials or full-server timing inference.

**E0222/0220 — functional directory reconstruction only.**17actual VFS and11native constructor/wrapper groups/configuration, plain+ASan; no repeated speed trial. Windows enumeration64queries/handle delta0 is a resource-lifetime check, not a timing benchmark. ENGINE1freshfiles/61objects/link/3DLLreuse. [Commands/source/binary/object/resource hashes/process CPU/wall/memory](evidence/iteration-0220/validation-summary.json).

**E0221/0219 — functional reconstruction, no speed claim.**15actual VFS groups and62native comparisons/configuration, plain+ASan; prior foreign-locale control differs as expected, candidate filters/selects correctly. ENGINE1freshfiles/61objects/link/3DLLreuse. [Commands/source/binary/object/resource hashes/process CPU/wall/memory](evidence/iteration-0219/validation-summary.json). No full-server or hardware performance inference.

**E0220/0218 — functional FS/reference evidence only.** Actual files.c14groups and native insertion/eligibility18groups, each plain+ASan; expected native-localization mismatch is recorded. [Commands/source/binary/resource hashes/process CPU/wall/memory](evidence/iteration-0218/validation-summary.json). No repeated timing/engine performance claim; four module hashes reused.

**E0219/0217 — functional comparison only.** Five modes/native+port/plain+ASan=20bounded children;29bindings/canonical archive23→24 match. [Source/binary/resource hashes, commands and process CPU/wall/memory](evidence/iteration-0217/validation-summary.json). No timing repetition or engine performance claim; four modules reused.

**E0218/0216 — functional A/B only, no speed claim.** Old control5differences/new0 across11groups; candidate plain+ASan,289original CFG variables,9native functions/97conditional preservation, ENGINE1fresh/61objects/link/3DLL reuse. [CPU/wall/memory/commands/hashes](evidence/iteration-0216/validation-summary.json). Canonical file mappings match; original/port byte ordering differs.

**E0217/0215 — reconstruction correctness, no speed claim.**70common+194Windows groups/config plain+ASan, ENGINE3freshTUs/59reused/link/3DLL reuse. Timer samples are formula/ownership witnesses only. [Commands/CPU/wall/memory/candidate/module hashes](evidence/iteration-0215/validation-summary.json). Active GAME tick/renderer performance not measured.

**E0216/0214 — hardware/profile correctness reference, no performance claim.**152groups/config plain+ASan/15original functions,45conditional preservation. One real250ms timer sample per accepted mode establishes only the native result bracket; it is not VPS CPU frequency or startup timing evidence. [Commands/CPU/wall/memory/module hashes](evidence/iteration-0214/validation-summary.json). All production modules/archives unchanged and reused.

**E0215/0213 — native CSV/recommendation correctness only.**27groups/config plain+ASan,8synthetic hardware profiles using original resource,19pairs each.90operand/52call/166jump preservation. CPU/wall/memory and reused module pins in [validation](evidence/iteration-0213/validation-summary.json); recorded hardware/CFG/profile leaves and native test frame do not establish startup or GAME tick performance.

**E0214/0212 — recommendation correctness only.**54groups/config plain+ASan/18native conditional instructions; original CSV checksum239067564. Process CPU/wall/memory and reused module hashes in [validation](evidence/iteration-0212/validation-summary.json). Recording leaves/finite native window do not measure whole startup cost; no source rebuild or speed A/B.

**E0213/0211 — Windows/common owner correctness, no speed A/B.**29groups/config plain+ASan/native16branches,2freshENGINE TUs+60objects/link/3DLL reuse. Process CPU/wall/memory and actual source/dependency/object/binary hashes in [validation](evidence/iteration-0211/validation-summary.json); recorded OS leaves do not measure real startup/profile cost. ZeroC4013; pre-existing C4996 retained.

**E0212/0210 — native Windows controller correctness only.**20groups/config plain+ASan/16native conditional instructions; process CPU/wall/memory and module reuse hashes in [validation](evidence/iteration-0210/validation-summary.json). No production source change/rebuild or comparable speed A/B. Recording OS leaves cannot measure full Windows startup/profile cost.

**E0211/0209 — safe policy correctness, no speed A/B.**37groups/config plain+ASan;52original conditional instructions unchanged.1freshENGINE common.c/61qualified objects/link,3DLL hashes reused. Process CPU/wall/memory in [receipts](evidence/iteration-0209/validation-summary.json) describe validation, not full startup cost. Unchanged E0210 writer/FS evidence reused; no software FPS or server-tick claim.

**E0210/0208 — configuration owner correctness, no speed A/B.**35groups/config plain+ASan, native branch preservation4. ENGINE2freshTUs/60active objects and3DLL hashes reused; actual source/dependency/object/binary pins and process CPU/wall/memory in [validation](evidence/iteration-0208/validation-summary.json). FS/key/Cvar recording leaves do not establish profile startup cost or full archive performance.

**E0209/0207 — caller correctness only, no performance claim.**12new save-admission/restart/copy/trap groups/config plain+ASan. E0208 production build, native11028 and queue17/owner22 reused unchanged. [Compile/run CPU/wall/memory and source/module hashes](evidence/iteration-0207/validation-summary.json). Existing100ms restart warm-up is observed source behavior, not normal50ms simulation or throughput acceptance; no full save/game benchmark.

**E0208/0206 — real transport correctness, no speed A/B.**17actual queue/codec/lifecycle +22owner groups/config ASan, E0207 control12 versus corrected PASS. Changed1ENGINE TU/link;61objects+3DLLs reused. Valid2560distinct-row table15361gamestate bytes→40960physical arena bytes, pool struct589872bytes; fixed namespace remains about581KiB. [CPU/wall/process memory, object/source/module hashes](evidence/iteration-0206/validation-summary.json). No startup/tick/full-game performance inference.

**E0207/0205 — connected ownership correctness; no performance A/B.**11028native/C snapshots+22server groups/config plain+ASan. Fresh isolated4module/165dep build with zeroC4013, wall166.156s; wrapper CPU4.688s excludes child compilers and is not total build CPU. Native fixed arena/hash/server IDs add about581KiB; no reduction/speed claim. [Raw compile/run CPU/wall/peak-memory and source/binary hashes](evidence/iteration-0205/validation-summary.json). Active/E0185/OFF sound unchanged.

**E0206/0204 — arena correctness, no speed A/B.**32groups/config plain+hostASan; actual MT dependency replaces authored arena.65535unit capacity and size/reuse/copy facts are not a measured port startup/tick gain. [Commands/raw CPU/wall/peak-memory/source and binary hashes](evidence/iteration-0204/validation-summary.json). Original native code not ASaninstrumented; production unchanged/E0202 build reused.

**E0205/0203 — native ownership correctness, no speed A/B.**18groups/config plain+hostASan; actual native interner/8function/control-flow qualification, authored arena/observer timings. [Commands/raw CPU/wall/peak-memory/source and binary hashes](evidence/iteration-0203/validation-summary.json).2048native retained rows and one shared empty identity are observed architecture facts, not a measured port startup/tick speedup. Production unchanged/E0202 build reused.

**E0204/0202 — bootstrap/layout/lifetime-boundary correctness, no speed A/B.**49groups/config plain+hostASan. Native metadata copy160bytes versus current record7268 is a proven layout/transfer extent, **not a measured full startup/tick speedup**. [Commands/raw CPU/wall/peak-memory/source and binary hashes](evidence/iteration-0202/validation-summary.json). Original code not ASaninstrumented; production unchanged/E0202 build reused.

**E0203/0201 — loader/ABI correctness, no speed A/B.** Plain108groups, hostASan98loader-only groups; mapped entry/UI/dispatch comparisons plain-only. [Commands/raw CPU/wall/peak-memory/source and binary hashes](evidence/iteration-0201/validation-summary.json). Test timings do not measure GAME/server tick or hardware performance. Active source79991b77 and E0202 modules unchanged; no production rebuild.

**E0202/0200 — correctness qualification, no performance A/B.** Active src79991b77caad96c7e8fee48d73e122eca62f3bef; existing helper algorithms retained with exact legacy blob pins. Per mode4,002R49b/8,002R49c plus current/pinned/detached consumers. [Commands/raw CPU/wall/peak-memory receipts/module hashes](evidence/iteration-0200/validation-summary.json). Timings are test execution costs, not server tick or speedup evidence; build-supervisor CPU excludes compiler descendants. No FPS/device measurement.

**E0201/0199:** filename/consumer compatibility, no performance A/B. Active srcbeb8a914cb22ab2341a21bbf5a1c4132e79005bc; native print/flush/async policy unchanged.9I/O groups/config plain+ASan; actual plain child CPU0.03125s/wall0.09457770001608878s/peakworking6279168B, ASan CPU0.109375s/wall0.16260559996590018s/peakworking24608768B. [Commands/raw receipts/module hashes](evidence/iteration-0199/validation-summary.json). Correctness timing only, not game/tick/speed evidence; module build supervisor CPU excludes compiler descendants.

**E0200/0198:** requested-bit/copy correctness diagnostic, no performance A/B. Unchanged accepted sound src7e9f97f1bfc9e7ba647b4f48b64d537ea4aec06f.9coupled/8direct prefix controls,0device calls;1,280copy cases/98,880scalars/config plain+hostASan. Actual plain child CPU0.078125s/wall0.12896300002466887s/peakworking28868608B; ASan CPU0.15625s/wall0.1966805000556633s/peakworking49635328B. [Commands/environment/source/binary hashes](evidence/iteration-0198/validation-summary.json). One correctness execution/config, no load/latency/tick/speed inference; forced8rejection concerns observed request/PCM semantics, not performance.

**E0199/0197:** mono configuration/architecture reconstruction, no speed A/B. Candidate src7e9f97f1bfc9e7ba647b4f48b64d537ea4aec06f; original84mono/48stereo-loop/96stereo-finite cases/config/12CW, real mono AL/BASE pipeline and28config groups plain+ASan. Actual pipeline plain child CPU1.9375s/wall2.0570727000012994s/peakworking25923584B; ASan CPU3.484375s/wall3.555194899905473s/peakworking385404928B. [Commands/raw receipts/modules/environment](evidence/iteration-0197/validation-summary.json). Correctness execution/config, not performance/tick/hardware-load evidence. Build supervisor CPU is not aggregate compiler-child CPU.

**E0198/0196:** original mono correctness diagnostic, no performance A/B. Unchanged accepted src88f52b28ae7076ab69d01162367e58242e0ea757. Five new mono profiles×12CW/config;60cases/158,976dry+copy checks/3,072phases, isolated DSP158,976exact. Rejected stereo-left substitute36cases/61,926Q11 differences. Actual plain child CPU0.1875s/wall0.22715799999423325s/peakworking7892992B; hostASan CPU0.390625s/wall0.4481800999492407s/peakworking35799040B. [Commands/raw receipts/environment/hash pins](evidence/iteration-0196/validation-summary.json). One correctness execution/config, no speed claim; CPU is actual child, not outer supervisor/whole tick/hardware audio load.

**E0197/0195:** configuration/correctness reconstruction, no speed A/B. Candidate src88f52b28ae7076ab69d01162367e58242e0ea757;20actual config groups/config plain+ASan, original bootstrap consumes real native Cvar. Plain CPU0.0625s/wall0.0938678999664262s/peakworking27320320B; ASan CPU0.15625s/wall0.3951953999930993s/peakworking48439296B. [Commands/environment/source/module hashes](evidence/iteration-0195/validation-summary.json). Default rate44 changes selected configuration, not a measured acceleration. Correctness suite timings are not full tick/audio performance; supervisor CPU not aggregate child CPU.

**E0196/0194:** functional architecture/compatibility, no speed A/B. Original36bootstrap+84sizing integer cases, legacy rate control9/36different/candidate0, digest9729987ced4c9baf. Candidate src0fa8a7f5bf4c17cabfd4bc02e1914625d722bba0; native witness CPU0.078125s/wall0.1294429999543354s/peakworking28872704B. [Commands/environment/source/module hashes](evidence/iteration-0194/validation-summary.json). Real device0/6 unavailable, no hardware quantum/latency measurement or FPS claim; authored timing20/21/35/75ms are functional inputs. Correctness suite timings are not performance evidence.

**E0195/0193:** architecture/functional integration, no speed A/B. Candidate srcf74a444b14f5b66dec3098ac09882cd0c4399dfb;15newloop+2softwarepool groups/config and relevant regressions PASS. Plain linked CPU1.625s/wall1.6791364999953657s/peakworking25874432B; hostASan CPU3.0625s/wall3.063533299951814s/peakworking378134528B. [Commands/environment/source and module hashes](evidence/iteration-0193/validation-summary.json). Original E0194 source/DSP evidence reused by hashes; timings are correctness-suite costs, no acceleration/full-tick claim. Supervisor CPU is not aggregate descendant CPU.

**E0194/0192:** architecture/functional loop reconstruction, no speed A/B. Candidate src1ed256c4710dd095aee92b7c811d14aa28665190;48loop original/native and96finite full-phase cases/config,6new connected groups plus relevant regressions PASS. Plain linked process CPU1.5625s/wall1.65505599998869s/peakworking25862144B; hostASan CPU3.1875s/wall7.264224299928173s/peakworking373075968B. [Commands/environment/source and module hashes](evidence/iteration-0192/validation-summary.json). Short1sample profile128blocks includes actual delayed wet return. Correctness suite timings are not speed measurements; supervisor CPU is not aggregate descendant CPU.

**E0193/0191:** architecture/functional integration, no speed A/B. Candidate src08e90da861d2e9f2a3c02b4eaf63f01f91dc4f9b;14new mixed groups/config plus relevant regressions pass. Plain process CPU 1.4375s/wall 1.4598567000357434s/peakworking 25829376B; hostASan CPU 2.859375s/wall 3.549385800026357s/peakworking 371343360B. [Commands/environment/source and module hashes](evidence/iteration-0191/validation-summary.json). Physical dither comparison tolerance512Q8 is functional, not a performance threshold. New software cost/full tick cost unmeasured; supervisor CPU is not aggregate descendant CPU.

**E0192/0190:** semantic ready-service correction, no speed A/B. Candidate src2f45300e643746b73e5e051b9ca9318ab4457112; control source394494d differs72/96cases. Candidate per config734208Q11/3072phase exact, PCM83f4d740da76be79. Plain process CPU 0.109375s/wall 0.13408059999346733s/peakworking 7741440B; hostASan CPU 0.296875s/wall 0.3783115999540314s/peakworking 34361344B. [Commands/environment/source and module hashes](evidence/iteration-0190/validation-summary.json). No whole sound/server/actor or acceleration inference; supervisor CPU is not aggregate descendant CPU.

**E0191/0189:** architecture/semantic restoration, no A/B speed claim. Candidate src394494d7cb656c0215581163dfcca9d8dc9b2bb0; full4modules rebuilt. Native/original6240cases/12CW/config, PCM digestf06f40bccf60eb81, source/dry26,142,720 +DSP81,469,440 comparisons/config exact. Plain process CPU 33.515625s/wall 39.01200470002368s/peakworking 29278208B; hostASan CPU 57.703125s/wall 71.24239229992963s/peakworking 410673152B. [Commands/environment/module hashes/limits](evidence/iteration-0189/validation-summary.json). These measure correctness suites; supervisor CPU is not aggregate descendant CPU and no whole server/actor/audio acceleration is inferred.

**E0190/0188:** connected original lifetime diagnostic, no speed A/B.192protocol cases/12CW both hashes39bdfbdcd8324257. Plain processCPU 0.171875s/wall 0.25056620000395924s/peakworking 29044736B; hostASan CPU 0.234375s/wall 0.285721099935472s/peakworking 49696768B. [Exact inputs/commands/limits/reused module hashes](evidence/iteration-0188/validation-summary.json). Original DLL/ASM not ASan-instrumented; these timings are not whole sound/server/actor cost or acceleration. Production unchanged.

**E0189/0187:** original dry/source reconstruction, no speed A/B. Original weighted11520cases/8312832Q11 values/46080phase states exact; processCPU 2.109375s/wall 2.228956799954176s/peakworking 7745536B.61512stored-level cases CPU 0.078125s/wall 0.12717420002445579s; connected two-source/bounds/retained plain+ASan pass. [Inputs/module hashes/commands/metrics](evidence/iteration-0187/validation-summary.json). Correctness grid is not performance repetitions. Full build157.857s; supervisor CPU is not aggregate compiler CPU or whole server cost.

**E0188/0186:** algorithm/representation correction, no speed A/B. Original comparison1440cases/12CW/1039104scalar/5760phase checks exact; processCPU 0.265625s/wall 0.32425679999869317s/peakworking 7671808B.1200bounds + connected canonical PCM/retained plain+ASan pass. [Inputs/module hashes/commands/metrics](evidence/iteration-0186/validation-summary.json). One suite execution per config is correctness evidence, not performance repetitions. No full sound/actor/server cost inferred. Full build138.930s; supervisor CPU is not aggregate compiler CPU.

**E0187/0185:** content/ownership prerequisite, no speed A/B. Windows VPS/MSVC14.52x86;107canonical groups/config and actual reset/retained pipeline plain+ASan PASS. Canonical plain processCPU 0.015625s/wall 0.07668779999949038s/peakworking 6164480B; ASan processCPU 0.140625s/wall 0.17921890004072338s/peakworking 24948736B. [Exact inputs/build hashes/commands/metrics](evidence/iteration-0185/validation-summary.json). One suite execution per config is correctness evidence, not comparable performance repetitions. Original payload adds bytes/copy; full sound-cache/actor/server cost not measured. Full build 136.052s; supervisor CPU is not aggregate compiler CPU.

**E0186/0184:** semantic source/content comparison, no speed A/B. Original sample/merge/DSP/copy290cases/12CW;147456scalar values compared,104064differences,192unit control blocks exact; distinct original PCM with identical current cache established. Windows x86 MSVC14.52/Common KVM VPS. Final original observer processCPU 1.296875s/wall 1.3423626000294462s/peakworking 7671808B. [Commands/hashes and cache-ASan metrics](evidence/iteration-0184/validation-summary.json). Not full-server/actor cost or acceleration; repeated vectors establish semantics, not performance repetitions.

**E0185/0183:** functional provider/phase correction, no comparable speed control or A/B.139new/38named/43untagged/193SETANIM cases/config plain+ASan; GAME compile/link65.490s PASS. [Exact CPU/wall/memory/commands/hashes](evidence/iteration-0183/validation-summary.json). Python supervisor metrics are not aggregate compiler/game/server CPU. No acceleration or hardware FPS claim.

**E0184/0182:** original component semantic diagnostic, no performance control/candidate. Windows x86 MSVC14.52.37025/Common KVM4logical VPS. Original integrated MSS software bus qualified: sample/master/room/stream parameter laws, stored gamma/pan, Q11 sends, shared comb/allpass/damping, wrap and tail. 288DSP cases twice/distinct allocations across12CW plus setter/gain/volume tests PASS. No production/proposal change; full mixer/resampler/stream/device/campaign PCM remains unqualified. [Evidence/limits](evidence/iteration-0182/README.md). One final observer run: process CPU 2.031250s, wall 2.109622s, peak working set 7909376B. [Exact commands/hashes/compile metrics](evidence/iteration-0182/validation-summary.json). Repeated distinct allocations verify determinism, not independent speed trials. Not full engine/server/actor/device cost; no A/B acceleration claim.

**E0183/0181:** Functional restoration, no equivalent speed control/A-B. Windows x86 MSVC14.52 on unchanged VPS. [Receipts](evidence/iteration-0181/validation-summary.json) retain source/module/compiler/backend hashes, exact commands, repeated plain/ASan functional outcomes and per-command process CPU/wall/memory.15new pipeline groups/config plus retained suites, original-backed1968/3605/9504/77760 comparisons PASS.81unique TUs+2ENGINE refinements,165deps and ABI PASS. These process metrics are not a process-tree/server tick or hardware FPS measurement. New live-source queries/EAX reads have unmeasured runtime/scaling cost; no acceleration claim.

**E0182/0180:** Original parameter semantic diagnostic only:1968finite wet/12CW+6public gates+240room/HRESULT/interface cases PASS;4nonfinite observations are outside accepted input policy. [Receipts](evidence/iteration-0180/validation-summary.json) preserve exact compiler/source/provider/build hashes, commands, CPU/wall/memory and one execution per configuration. No control/candidate speed comparison, server/actor tick claim or software FPS. Production modules unchanged and reused by hashes.

**E0181/0179:** Original semantic diagnostic, no performance candidate/A-B.3605ENGINEwet cases+80lookup checks and4752CG214projections/12CW PASS; exact range/input/executable/compiler/process CPU/wall/memory in [receipts](evidence/iteration-0179/validation-summary.json). Not server/game/provider PCM cost. Unchanged E0180 production builds/numeric/source components reused; no software FPS or acceleration claim.

**E0180/0178:** Functional architecture repair, no speed A/B.77760numeric comparisons/12CW exact;14pipeline+12GAME groups/config plain+ASan and retained components PASS. Build/process CPU/wall/peak-memory and exact hashes in [receipts](evidence/iteration-0178/validation-summary.json). New source proof adds actual GAME queries at command/operation/output boundaries; its full-game/scaling cost is unmeasured. No component-to-server-tick or software FPS claim.

**E0180/0178:** Functional architecture repair, no speed A/B.77760numeric comparisons/12CW exact;13pipeline+12GAME groups/config plain+ASan and retained components PASS. Build/process CPU/wall/peak-memory and exact hashes in [receipts](evidence/iteration-0178/validation-summary.json). New source proof adds actual GAME queries at command/operation/output boundaries; its full-game/scaling cost is unmeasured. No component-to-server-tick or software FPS claim.

**E0179/0177:** No performance candidate or A/B.12source-lifetime diagnostic groups/config plain+ASan PASS; compiler/run/wrapper CPU, wall and peak memory in [receipts](evidence/iteration-0177/validation-summary.json). They describe a tiny authored-leaf component, not a server tick or game improvement. Existing production/proposal/module hashes and numerical suites reused unchanged; no software FPS or whole-game claim.

**0176/E0178:** architecture/constructor acceptance, no speed/A-B claim.720production projections/6assets/12CW digest a27c46f2a276dae2;12new+retained/config ASan. CGcache5440B+generation8B; no separate decoder heap, existing FS temporary allocation. Initial/final build wrapper wall83.064s/13.531s and CPU5.062s/4.719s, not process-tree/runtime totals. [Source/binary hashes/commands](evidence/iteration-0176/validation-summary.json). Accepted text<=64KB is not a bound on provider allocation before rejection.

**0175/E0177:** architectural/numerical route correction, no speed/A-B claim.120original mapped cases/12CW;6body+19class+retained pipelines/config plain+ASan.5affected TUs/165deps rebuilt or reused appropriately, all hashes in [validation](evidence/iteration-0175/validation-summary.json). Wrapper wall75.383s/CPU5.609s/peakRSS31506432B, not process-tree/runtime metrics. Persistent row608/table46816/pending608/class120+16B/noheap unchanged; body5now spatial by original routing.

**0174/E0176:** numerical/architectural diagnostic only, no A/B or speed claim. Actual original CG worker138240vectors/12CW ten targets/duration0 bit-identical, digest56b297c120ce1ba3; constructor110checks,264958other audio calls merely observed. Wrapper wall1.728s/CPU0.422s/peakRSS24522752B, not total process-tree/runtime cost. [Commands/environment/hashes](evidence/iteration-0174/validation-summary.json). Production/proposal/layout/allocation/binary hashes unchanged; reuse173builds/ABI/components.

**0173/E0175:** architectural/numerical component acceptance, no A/B or fullSV speed claim.11520original vectors vs new production helper:11091finite matches429nonfinite unqualified/12CW/12init;19new+retained groups/config plain+ASan. Class state120B+instance/revision16B/noheap; native row608/table46816/pending608 unchanged. ENGINE wrapper wall13.320s/CPU3.656s/peakRSS28123136B; CG wrapper wall29.214s/CPU3.172s/peakRSS27111424B. [Source/binary hashes, environment and commands](evidence/iteration-0173/validation-summary.json). Wrapper metrics are not total build/runtime costs, API equivalence not provider PCM parity.

**0172/E0174:** original architecture/numerical diagnostic, no performance claim.11520ten-class vectors/12CW:11091finite matches429nonfinite unqualified,12init checks; not production class tests. Observer supervisor wall2.712s/CPU0.797s/peakRSS45432832B. [Commands/source/hashes/results](evidence/iteration-0172/validation-summary.json). Production/candidate hashes unchanged, previous build/components reused; noA/B/fullSV inference.

**0171/E0173:** architecture/numerical correctness, no speed/A/B claim.9072original cases:8400finite matches672nonfinite holds/12CW;6new2D+retained pipeline/config plain+ASan PASS. Native persistent layouts/allocations unchanged. ENGINE1TU wrapper wall16.713s/CPU3.844s/peakRSS28045312B; SHA`f8c5516dfd3057835dbb0940573e2d6be7f5f2c253c5dcee0471fd6fd5621e46`. [Commands/source/hashes/results](evidence/iteration-0171/validation-summary.json). Wrapper metrics not process-tree/SV totals, API gain equality not PCM/full-game performance.

**0170/E0172:** architecture/numerical correctness, no speed/A/B claim. Original2304cases/2043finite bit matches261nonfinite held,10position+retained groups/config and22native/36loaded physical/config plain+ASan PASS. Native row608B/table46816B/pending608B/no new allocation unchanged; position24Bstack. ENGINE7TUs wrapper wall30.565s/CPU3.875s/peakRSS27942912B; SHA`3550f7f2e8be5436bbc828917b27b4afc6ec45e5668c7be9bc09fa4a9448de31`. [Commands/source/hashes/results](evidence/iteration-0170/validation-summary.json). Wrapper metrics not process-tree/SV totals, parameter bit equality not full-game performance.

**0169/E0171:** architecture/correctness, no performance claim or A/B. Original128bridge cases and10acoustic+retained groups/config plain+ASan PASS. Native row608B/table46816B/pending608B/no new allocation unchanged. ENGINE1TU wrapper wall15.815s/CPU3.922s/peakRSS28381184B; module SHA`0f1aa5418aa70f3581291f83906caf44c76a5edf3372958ad43799733d5d057a`. [Commands/source/hashes/results](evidence/iteration-0169/validation-summary.json). Wrapper metrics are not process-tree/SV totals, real EAL component result not full-game performance.

**E0170/0168 — functional scalar/API equivalence, no speed A/B.**4365finite original bit matches+255nonfinite held/12CW; actual AL source parameter verified. Qualified native3D path no RTCW panner/127normalization, but no measured speed claim. Native row608B/table46816B/pending608B/no new allocation unchanged. ENGINE1TU wall15.430s/CPU4.172s; final1TU wall14.873s/CPU3.719s/peakRSS28192768B. [Commands/source/hashes/results](evidence/iteration-0168/validation-summary.json). Wrapper metrics not process-tree/SV totals; component equivalence not full tick performance.

**E0169/0167 — functional map bootstrap, no speed A/B.** One synchronous FS/EAL bootstrap per qualified map/context/native namespace; stable aliases/frames reuse it. Native C row608B/table46816B/pending608B unchanged; transient FS file normally/scoped-abort/error-reset released. ENGINE4TUs wall15.711s/CPU3.469s; final1TU wall14.887s/CPU3.703s/peakRSS28315648B. [Commands/source/hashes/results](evidence/iteration-0167/validation-summary.json). Wrapper metrics are not process-tree/SV totals; additional current query/cache/bootstrap cost unprofiled before activation.

**E0168/0166 — functional handoff, no speed A/B.** Native C row608B/table46816B/pending608B unchanged; transition616B cursor+77B mask staging, no heap PCM upload or extra Fresh. Context parked for DMA clock, native sources exactly released. ENGINE9TUs wall26.365s/CPU3.625s; final2TUs wall20.315s/CPU3.266s/peakRSS27971584B. [Commands/source/hashes/results](evidence/iteration-0166/validation-summary.json). Wrapper metrics are not process-tree/SV totals; control transition/currentness/mixer costs unprofiled before activation.

**E0167/0165 — functional base PCM, no speed A/B.** Row608B/table46816B/pending608B versus592B/45584B/592B, for backend kind/source double cursor. Active base candidate32768B plus616B staged positions, no heap PCM upload. ENGINE4TUs wall19.649s/CPU4.234s; final1TU wall14.503s/CPU3.828s/peakRSS28303360B. [Source/hashes/test metrics](evidence/iteration-0165/validation-summary.json). Wrapper metrics are not process-tree/SV totals. Actual base samples/cursor verified; current-query/copy/mixer cost remains unprofiled before activation.

**E0166/0164 — functional loop lifetime, no speed A/B.** Refresh takes0Fresh calls/no new PCM upload/restart; new loop takes Fresh2. Actual source/buffer/serial/cursor retained; sampled record592B/table45584B/pending592B unchanged (stamp fits padding). NativeClear uses existing raw timestamp, no extra timer. ENGINE9TUs wall20.383s/CPU3.594s; final9wall21.341s/CPU3.297s/peakRSS28311552B. [Commands/hashes/test metrics](evidence/iteration-0164/validation-summary.json). Wrapper metrics are not process-tree/SV totals; current query/copy/AL/base cost remains unprofiled before activation.

**E0165/0163 — functional finite playback, no speed A/B.** New idle VM queries/current-state copies and32KB stack PCM candidate/copy per active native block unprofiled; legacy no-native branch has no native query/copy. Full4module wrapper wall156.127s/CPU3.828s/peakRSS21983232B; final3TU then1TU build metrics and actual test step CPU/wall/RSS in [summary](evidence/iteration-0163/validation-summary.json). These are not process-tree/SV totals or native actor cost.20pipeline/21root/22physical plus retained suites overlap historical coverage, not unique campaign cases. Original wet/spatial/game performance unaccepted.

**E0164/0162 — functional native finite PCM backend, no speed A/B.**64real native OpenAL sources tested in77table, stream gap rejected;22native+36retained/config overlap historical coverage. ENGINE7affectedTUs wrapper wall19.523s/CPU3.438s, final1C++TU wall20.206s/CPU4.406s/peakRSS28246016B. These are wrapper observations, not process-tree totals/SV tick. [Exact inputs/modules/commands/test metrics](evidence/iteration-0162/validation-summary.json). Backend PCM allocation/ownership/mix overhead unprofiled; no CNO full-output/frame/campaign acceptance.

**E0163/0161 — functional native finite ownership, no speed A/B.**77records45584B plus pending592B, actual separate32x3D/32x2D pools with stream gap.16finite+17CNO/80binding/13choice;2retirement+160source groups/config overlap historical coverage, not unique campaign cases. Full4module wrapper wall149.154s/CPU3.953s/peakRSS22282240B, not process-tree/SV totals. [Exact compiler/commands/hashes/metrics](evidence/iteration-0161/validation-summary.json). Row/cache/frame overhead not profiled; actual backend output remains pending.

Continuation correction within iteration160: review found that the first0xAC caller incorrectly used selection status to abort the remaining ring. The original handler is void; binding/selection refusal with unchanged current source must still attempt later entries. The caller now always attempts the operation and retains the existing complete live-source/writer check as its only continuation gate. A new two-entry case refuses the first selection and accepts the second in the same call. Final9CG groups/config plus12apply and101legacy pass plain/ASan. CGAME alone rebuilt (25.276s wrapper wall/3.359s CPU), all33deps/actual inputs/exports verified; final DLL75e7fdf82464661f2f92722105fb69955b8e3e54698c7b1f7cf3201e8c163475. ENGINE/GAME/UI/operation17+80+13 results reused unchanged. The existing ABI probe executable was rerun against the final DLL: seven gates PASS. This correction adds no cadence iteration or playback claim.

**E0162/0160 — functional caller integration, no speed A/B.**17operation plus retained80binding/13choice;9CG operation+12apply/101legacy groups/config overlap earlier coverage, not unique campaign cases. Full4module wrapper wall171.871s/CPU4.781s/peakRSS22700032B, not process-tree/SV totals. [Commands/compiler/module hashes/metrics](evidence/iteration-0160/validation-summary.json). Original RNG/math/counter evidence reused. New per-loop source/binding query/choice cost unprofiled before activation.

**E0161/0159 — functional original architecture, no A/B speed claim.**96native common producer and19cooldown groups/config; retained162factory/85entity/16loop overlap earlier coverage, not unique campaign cases. Changed GAME wrapper wall72.365s/CPU3.438s/peakRSS31510528B, not process-tree/SV totals. [Exact commands/compiler/hashes/metrics](evidence/iteration-0159/validation-summary.json). Original96case proof reused, no unchanged GUI/codec/math/selection run. Full tick/actor/audio cost still unprofiled.

**E0160/0158 — functional architecture, no A/B speed claim.** Complete two-buffer bank+historical owner identities186592B (153824+32768), at most32native rows/buffer.12apply/32checks/config;160source/80binding/101legacy suites overlap retained coverage. Changed CGAME wrapper wall24.736s/CPU3.078s/peakRSS27611136B, not process-tree/server tick totals. [Exact compiler/commands/hashes/metrics](evidence/iteration-0158/validation-summary.json). GPU/input unused; wall time may include VPS scheduling. Full runtime source-query/copy/compare cost unprofiled.

**E0159/0157 — functional intake, no speed A/B.** Prepared bank153712B, at most32native raw/full pairs/buffer. Source160groups and CG13reader/76native/101legacy cases/config; overlapping retained suites not summed as unique coverage. Full build146.374s wall plus finalCG26.072s wrapper including later metadata-audit failure; actual compile/link independently verified PASS. [Commands/module hashes/wrapper CPU/wall/RSS](evidence/iteration-0157/validation-summary.json). Collection adds queries/storage; whole actor/client/SV cost not profiled.

**E0158/0156 — functional native/legacy split, no speed A/B.**76native/457checks and101legacy/530checks per plain/ASan; native digest1f0c11dd5eaed471, stable legacy4ee2d16aa76cad10. CGAME build20.725s wall, `40478ff0fa3a287091fe53d49bc4a38c2fffca2e118146b060d171a4b13791a7`/1226240B. [Commands/wrapper CPU/wall/RSS](evidence/iteration-0156/validation-summary.json). Native fresh CNC validation adds queries before/after callback boundaries; final actor/client cost not yet profiled or accepted. No component→whole-SV inference.

**E0157/0155 — functional source-context/ABI change; no speed A/B.**149context groups and80retained binding groups/config plain/ASan (overlapping suites, not unique global case count). Full4module139.106s supervisor wall. [Module hashes/commands/wall/wrapper CPU/RSS](evidence/iteration-0155/validation-summary.json). Native typed current query adds no cache/serial and performs a fresh actual owner VM query per operation; ordinary CG cost not yet profiled. CPU/RSS not compiler-process totals or SV cost.

**E0156/0154 — correctness diagnostic only.**64pairs/config,24contract differences/18bounded over-dispatch witnesses, digest4ca023fb40bfe99d. Reported8effects is a lower bound stopped before ninth; no natural completion/timeout/game hang or CPU gain measured. [Exact inputs/module hashes/supervisor wall/CPU/RSS](evidence/iteration-0154/validation-summary.json). Python-wrapper metrics are not child-process totals or SV costs; unchanged full modules reused.

**E0155/0153 — functional source/ABI reconstruction; no speed A/B.**123groups/config plain/ASan,8full32counter cases. Full4module128.451s supervisor wall; [hashes/flags/repetitions/wall/wrapper CPU/RSS](evidence/iteration-0153/validation-summary.json). CPU/RSS are Python-wrapper observations, not compiler-process totals or GAME tick load. Full native source copy1128+receipt40 and context checks are not yet profiled in ordinary CG; no whole-game efficiency claim.

**E0154/0152 — original SP architecture qualification, no performance A/B.**35native groups/digestb950d3c21a59b27f; full ID/snapshot/state buffers checked. Probe compile warning-free; wrapper wall1.730936s. [Commands/wrapper CPU/wall/RSS/source hashes](evidence/iteration-0152/validation-summary.json). CPU/RSS are not summed child-process usage or SV tick cost. All unchanged module/ASan builds reused; neither original direct pointer path nor current legacy serialization has a whole-game performance claim here.

**E0153/0151 — correctness, no speed A/B.**101cases/530checks per plain/ASan; callback control4→2/abort3→2 effect counts are duplicate-removal witnesses, not production frequency or CPU gain. Stable digest4ee2d16aa76cad10 unchanged. CGAME build22.161s wall, `e1923effcd5f2493492348a8119014fa3202c4a5bea8e572e5f27ebd9f0755ae`/1223680B. [Commands/wrapper CPU/wall/RSS](evidence/iteration-0151/validation-summary.json). CPU/RSS are not summed child-process usage or SV measurements; fixed local revision table and checks are not yet profiled before activation.

**E0152/0150 — functional dispatch equivalence, no performance A/B.**89common production-CG cases share digest4ee2d16aa76cad10;106trap/97return packet differences in control→0/0 candidate. These counts describe the fixture's boundaries, not runtime event frequency or byte-copy/CPU improvement. Candidate92cases plain/ASan; actual changed CGAME1223168B/SHA dd707effedf5268e6307ce08082188409cdc0d3a5903aeabdda46e3c9dcb3586 compiled/linked. [Exact compiler/flags/commands, per-run CPU/wall/RSS](evidence/iteration-0150/validation-summary.json). Wall time includes fixture compile/link/run; CPU/RSS belong to the supervised Python wrapper, not summed child compiler/linker/CG process usage. These are not SV tick/device/whole-game measurements.

**E0151/0149 — functional original event probe, no A/B.**96producer+146cursor native cases, digestbef4d4614e21ccf2; full buffers/parameter restoration/call order checked. [Exact compiler/commands/input hashes/CPU/wall/RSS](evidence/iteration-0149/validation-summary.json). Original emitter/cursor execute with authored effect/position leaves; metrics describe diagnostic only, not GAME tick, audio device or production event cost. Builds unchanged reused.

**E0150/0148 — loop semantics, no speed A/B.** Actual public loop/timer projection has no new pose/trace call or extra logical tick.16new+247retained component cases/config ASan PASS. GAME build56.487s wall, `12d023d7b098ed72d2eca545da02a6739871dd1952d792ac221ddeedf6ebd96e`/4080128B, one source snapshot/60deps/noC4013. [CPU/wall/RSS/commands/hashes](evidence/iteration-0148/validation-summary.json). New per-row mirror/alias validation unprofiled before activation; wrapper metrics not complete compiler/SV/device cost.

**E0149/0147 — semantic reconstruction, no speed A/B.** Registration once stores sequence-order/weights; Choose has no heap allocation/sort/CSV parse and preserves original per-call RNG/history workload.7200native comparisons/12CW and13+80groups/config ASan PASS.4module build134.533s wall; ENGINE`6b7876b6774ed3e354b9ab007740c39d2c496723bd3209d94fa5d707f7e2fa81`/2044928B,3DLL timestamp/date-only differences. [CPU/wall/RSS/commands/hashes](evidence/iteration-0147/validation-summary.json). Wrapper CPU/RSS not aggregate compiler or fullSV/audio cost; no performance/device/game acceptance.

**E0148/0146 — functional original selection, no A/B speed claim.**7200 selector/RNG/history comparisons/12CW +2threshold cases; digest14a6b277f63093b3. [Qualified x86 compiler, exact command, CPU/wall/RSS](evidence/iteration-0146/validation-summary.json). Original choice/CRT execute with authored bank lookup/TLS provider; measured diagnostic process is not GAME, server tick, audio device or production selector cost. Unchanged active/private module builds reused.

**E0147/0145 — functional resource dependency binding, no speed A/B.** Candidate`28f6ebce470bb556bdf9c4b197d07036b5e3918b`; full4module build185.051s wall, ENGINE`183bda34989c81597e5a796181987dab55c5e16f875d6af016303f5bb0bc216f`/2044928B, CGAME`679c8af96f776cafe6ab7e943c3b87a726cf0637728c8017a2bc9cd467e253d4`/1222656B. Cached binding no file parse/load/RNG; resident-row allocations counted zero after tested error cleanup. [CPU/wall/RSS/commands](evidence/iteration-0145/validation-summary.json). No fullSV/FPS claim; binding cost unprofiled before activation, wrapper CPU/RSS not aggregate compiler cost.

**E0146/0144 — functional context transport, no speed A/B.** Candidate`abf7423a0a1aae4fc8dd540202494d2adba643d8`; full4module build184.789s wall, ENGINE`1d07cea6f2c188409f502f53c1ad094740564bb28a86549cec7ba3aec1136fc1`/2042880B, CGAME`e60b5136d1ff60ef54ed8895af53f3cf8c2c4320d404b1214d4b40b3b508198a`/1222656B.20+68groups/config ASan PASS. [CPU/wall/RSS/commands](evidence/iteration-0144/validation-summary.json). Context query cost unprofiled before activation; wrapper CPU/RSS not aggregate build/SV/FPS, no performance claim.

**E0145/0143 — functional currentness boundary, no speed A/B.** Candidate`283069527d94176da0c8c7b0ebeb520ee3d89fb5`; full4module build166.266s wall, ENGINE`14c97e714f08c4c36a925172ec0e568a9ca70b5c79c165c295d484922bbb7347`/2039296B, GAME`37b7ec9f94e6f0ee413bcfe296e8709ff9766c02e0f6fe20e96dee3918d76b0f`/4079616B. [Component/build CPU/wall/RSS/commands](evidence/iteration-0143/validation-summary.json). Live query cost unprofiled before activation; wrapper CPU/RSS not aggregate build or SV cost, no FPS/performance claim.

**E0144/0142 — functional owner transport, no speed A/B.** Candidate`fe69c12c8367b9d7a8573e9258886c6468722a76`; full4module build176.650s wall, ENGINE`a9bf04d26be5107d95a6e0cd0fbc6c96fc32d1c3f408a0f6cf3f2ea14688a988`/2039296B, GAME`f673607d856878acf27404abc8d4230f9b608afcfa2a2c8951bcff2df6da5e0b`/4078080B.32native rows + per-slot uint64 replay floors; no audio parse/draw/backend in publication. [Component/build CPU/wall/RSS](evidence/iteration-0142/validation-summary.json). Wrapper CPU/RSS not aggregate compiler/SV cost; no performance/FPS claim.

**E0143/0141 — functional lifetime repair, no speed A/B.** Candidate`3b6160971777d400d24885d2c5e4a2ed68f1b52a`, ENGINE`e54c84d915c5ede00f95011fba8ec1d8724d6b3138c8d87ab93a35ed5349d9ca`/2038272B;1TU/link summed waits1.777s/61objects reused.16+22groups/config plain/ASan PASS; fixed shadow32848B and local retirement copy. [CPU/wall/RSS/commands](evidence/iteration-0141/validation-summary.json). No fullSV/FPS/throughput claim; unchanged numeric/backend witnesses reused.

**E0142/0140 — functional restoration, no speed A/B.** Candidate`6c60bb55af38eb1fef3723f19e4094937266b10a`, ENGINE`dad79c71bc5f17381e695fcf15bdb139ff5d329e76a7960f4327ee6548c98950`/2036224B;2TU/link summed waits2.960s,60objects reused.15+60groups/config ASan +168original comparisons PASS. [CPU/wall/RSS/commands](evidence/iteration-0140/validation-summary.json). No fullSV/FPS/performance claim.

**E0141/0139 — functional clock producer, no speed A/B.** Candidate`510d6b7d18342e0536bdd16c69f95b3b1b1b73ec`, ENGINE`b6cbe79e1932c787fe1bfe141909a65e0b090fbfad6a2d2dd0df3bf3a2e15d32`/2036224B;1actual TU/link summed measured waits2.391s,61unchanged ENGINE objects reused, whole module notASan.30groups/config plain/ASan PASS. [CPU/wall/RSS/commands/deps](evidence/iteration-0139/validation-summary.json). Process/compile receipts are not server cost or hardware/software FPS; no throughput claim.

**E0140/0138 — original functional provenance, no speed benchmark.**8original pause/resume+60original scale+144actual MSS PCM cases/12x87CW PASS,92DATAoperands/16IAT matches. [Native driver CPU/wall/RSS/results](evidence/iteration-0138/validation-summary.json). Native oracle timing includes process/DLL setup, not sound workload/fullSV/hardware FPS; no A/B or speed claim. Production unchanged; E0139 full4module/final62ENGINE/noC4013 and affected ASan receipts reused.

**E0139/0137 — функциональная source-provenance реконструкция, не speed A/B.** Candidate`e1bc82dab902bbe8dbcc240b376545ae8fbf1f97`, ENGINE`34b3948fc6e4eca62e33ae5c03c18defa44439668b9813fe5b89a846715c6f94`/2034688B. Full4module169.871s, final62ENGINE TUs/link summed waits29.714s; wrapper CPU/RSS не aggregate compiler/fullSV cost.21+26+34+36groups/config plain/ASan PASS. Layout arithmetic:224KiB extra SFX+generation source snapshots,28B/wavinfo,1792B/native row64variants, sparse rows; process RSS delta не измерялся. [Receipts/CPU/wall/RSS/hashes/limits](evidence/iteration-0137/validation-summary.json). Hardware/software FPS, server2ms и ускорение не заявляются.

**E0138/0136 — функциональная коррекция, ускорение не заявляется.** Source`652b902962de91e04bc0b65fa6fd93f6fdd7b1de`, GAME SHA`c6fdb9c13f62c4fe8698455698d962597b9c495d8296e04ae7f9a8498bfeb4eb`/4055552B. Standard GAME wall64.638s, outer driver CPU3.891s (не суммарное время всех compiler descendants), peak22245376B. Контроль12expected refusals, candidate38named+43untagged+201regression/config plain/ASan PASS. [Все команды/CPU/wall/RSS/ограничения](evidence/iteration-0136/validation-summary.json). Нет производительного A/B, стоимости серверного тика или FPS-интерпретации.

**0135/E0137:** no performance experiment/production change.3original clock-prefix groups,12actual MSS authored WAV-info cases,84original3Dduration cases across12CW pass; process receipts are bookkeeping only. Counterexample .25ms→native0 vs ceil1; .5ms at CW007f→0 vs027f→1. Do not infer server timing/FPS/latency from these numeric witnesses or user QPC active-call wall logs. [Results](evidence/iteration-0135/validation-summary.json).

**0134/E0136 — функциональная приёмка, не performance experiment.** Full standard MSVC x864module build wall177.017s,34owner+18resource groups/config plain/ASan и actual CGAME ABI-only probe PASS. Sparse per-alias registration cache, copied gameState/plan and two strict kind scans occur at registration/configstring update, not logical ticks; startup/memory cost still unprofiled before activation. Wrapper CPU/RSS receipts are process bookkeeping, not aggregate compiler/SV cost or FPS. [Receipts/product hashes](evidence/iteration-0134/validation-summary.json). Existing ABBA history unchanged.

**0133/E0135 — функциональная проверка, без performance A/B.** Standard x86 full four-module build wall164.768s;16plain+16ASan publisher/service groups и actual two-GAME-DLL ABI probe PASS. Wrapper CPU/memory receipts — bookkeeping самого дочернего процесса, не суммарная стоимость компиляторов, server tick, audio latency или FPS. Новая регистрация копирует exact256×128B bank, только registration path; стоимость перед activation ещё измерить. [Receipts/hashes](evidence/iteration-0133/validation-summary.json). User CPU/hypervisor extrapolation отсутствует; прежние ABBA/rejected E0120 результаты сохранены.

**0132/E0134 — semantic resource metadata, no speedup claim.** Sound`5b287dc9d35a86315ad576b17bc0d923c7acabb8`/src`e2f644b55b3e4461281fa3fda56c1d657f8bb229`, same VPS/x86 MSVC/OpenAL environment. [Functional CPU/wall/RSS/commands/hashes](evidence/iteration-0132/validation-summary.json):34owner+36bridge/config plain/ASan,4original CSV HOLD cases/config.4module build/link157.544s, ENGINE`881d3062d1d48df62f0c9ec2f0e6fad357aaa322b4c0f33ed0fe3e283f9b42b6`,3DLL exports verified. Shared internal plan adds original channel word at registration; no measured full tick/copy/lookup speedup. Concurrent functional runs are not repeated A/B measurements; no software FPS/hardware inference.36backend/404kernel history unchanged reused; imported DLL/whole modules notASan.

**0131/E0133 — semantic loaded owner reconstruction, no performance claim.** Sound`d2daa9dd57070e6f845c187254bbb746e799dabf`/src`eae3e16f1b1f8235128e6a19824efb8d198a7eeb`, same VPS/x86 MSVC/native local OpenAL Soft. [Commands/hashes/CPU/wall/RSS](evidence/iteration-0131/validation-summary.json):36bridge+32owner groups/config plain/ASan, real PCM/EOF/restore/native rank/currentness. Full ENGINE62TUs+final1C TU/link, SHA`be086056428e9f173caab3c72cd81eb4c060fc11c13012b6c46d5efa706f72ca`;3DLLs and36backend/404kernel history unchanged reused. Concurrent functional runs are not repeated A/B measurements; no full SV tick/hardware FPS/speedup inference. Imported DLL/whole modules notASan, no game benchmark.

**0130/E0132 — functional finite backend, no speedup claim.** Sound`689153cdd96efa58bffa04593421db9bbe6ea501`/src`a3a254e3e9fb5a14838318e3cba08b0be92f6d8e`; same VPS/x86 MSVC/OpenAL environment. [Receipts/commands](evidence/iteration-0130/validation-summary.json):36backend+17bridge groups/config plain/ASan, real nonzero PCM/natural EOF/status/leases; imported DLL/whole modules notASan. Full ENGINE62TUs+final1C++TU/link, SHA`8a9428b9e39262beec3bc4a612a6443719b1d3af4273244a57a44a071868833b`;3DLL/build/exports unchanged E0131 reused. CPU/wall and peak process RSS in bounded compile/run receipts, concurrent functional jobs not A/B performance data; no full SV tick/hardware FPS/campaign timing inference. No comparison repetitions/control-candidate workload added for this semantic architecture change.30owner/404kernel history unchanged reused.

**E0131 /0129:** functional C-owner/OpenAL composition, no A/B/speed claim.17bridge+30owner+22backend groups/config plain/ASan; whole production adapter and real loopback PCM/phase/fallback clock executed.4module build and final owner TU PASS; resource pin/key copy/loop output costs remain unprofiled before activation. Process receipts not full SV/aggregate compiler usage, no hardware/software FPS extrapolation. [Hashes/config/limits](evidence/iteration-0129/validation-summary.json).

**E0130 /0128:** functional actual OpenAL loaded backend, no A/B/speed claim.22groups/config plain/ASan use real loopback PCM/fractional cursor and native DLL; no audio device/software FPS metric. Final1TU ENGINE and4module build PASS; receipts are component/supervisor CPU/RSS, not full SV/aggregate compiler cost. No campaign performance extrapolation. [Build/DLL/source hashes/limits](evidence/iteration-0128/validation-summary.json).

**E0129 /0127:** functional persistent loaded-loop ownership/numeric mixing, no A/B or speed claim.30groups/config plain/ASan and final changed ENGINE compile/link PASS; unchanged E0128 kernel reused. Bank/history/cache-pin/combined master predicate costs unprofiled before activation. Process receipts are component/supervisor CPU/RSS, not full SV/aggregate compiler cost. [Build hashes/config/limits](evidence/iteration-0127/validation-summary.json).

**E0128 /0126:** functional loaded PCM loop restoration, no performance claim/A-B.404actual-source cases/config plain/ASan PASS; standard4module build/link161.041s. Live legacy unit-pitch path calls unchanged integer painter, numerical output differential PASS. Process CPU/RSS in receipts cover supervising/test processes, not the aggregate compiler tree/full SV/audio device. Native ownership/mix before activation still requires a representative cost comparison. [Hashes/config/limits](evidence/iteration-0126/validation-summary.json).

**E0127 /0125:** native audio path qualification and actual parser refusal reproduction, no performance experiment.4actual CSV cases/config plain/ASan PASS; compilation only for this small component. No production/proposal input change, GAME4710/E0126 and unchanged module builds reused. No new fullSV/tick/PCM/playback/A-B/2ms/FPS result; native loop math and E0120 rejection unchanged. [Pins/receipts](evidence/iteration-0125/validation-summary.json).

**E0126 /0124:** functional namespace initialization, no A/B/fullSV claim. Proposed source`dd37e254b690a354aa2ec49d6d08dffdd01ebcb9`, GAME`4710e808c0d15c077af8a56b30dbb83c9659fe6333a085081041de59fafb69a5`/4076544B; compile wall59.204s with independent component compiles, not runtime benchmark.19namespace cases/config plain/ASan +162factory plain PASS; old state/quiet/pair/entry proofs reused because runtime files unchanged. No per-tick alias parse/copy introduced; startup full-bank initialization/reset is not a 2ms tick measurement. Whole pool/VM/event/geometry profile still required before activation. [Receipts](evidence/iteration-0124/validation-summary.json).

**E0125 /0123:** functional state-notification reconstruction, no performance A/B/fullSV claim. Proposed source`faeb8e8b93c70f87168d4773eddba525f66a7fca`, GAME`f69cb76f01e06836ed6513e8f9ae54bbb1cc483735780adda663c74acef0410b`/4076032B, compile wall68.410s during independent component compiles, not runtime benchmark.46state cases/config across2executors plain/ASan +162factory/27quiet plain PASS; prior paired/entry/ASan proof reused. Full snapshots/pool/new event fence/VM/eager geometry cost remains unprofiled before activation. E0120 rejected/eager geometry unchanged. [Receipts](evidence/iteration-0123/validation-summary.json).

**E0124 /0122 — no performance measurement.** Functional quiet modeled handler restored from prior refusal, no comparable speedup claim. Proposed GAME wall56.242s/60deps/1snapshot/1hostTU/exports PASS, SHA`bc750b7e7a3a70a2697b5f333e95d43b334033b456f1fd632691f7e2f781df42`.27steady+162factory+15pair perroute/config plain/ASan PASS,55entry reused. [Operational receipts](evidence/iteration-0122/validation-summary.json) are not server CPU benchmarks; original C1TU/eager geometry unchanged. Quiet step correctly makes no pose query; full snapshots/pool/VM/geometry and overall tick cost still need representative profiling before activation. E0120 rejected unchanged.

**E0123 /0121 — functional reconstruction, no performance claim.** Proposed GAME wall52.745s/60deps/4snapshots/3TUs/exports PASS, SHA`d25cbbbf2e520068e2f2766e174f92b7848d856e981fc15e9cadb85280b6db91`; operational CPU/wall/memory/owned receipts in [validation](evidence/iteration-0121/validation-summary.json), not server benchmark.162factory+55entry+15pair perroute/config plain/ASan PASS.4int stamp fields add16B/row (32capacity); full Session snapshots/full-pool FrameFence per entity/fixed pool lookup and VM cost unprofiled before activation. E0120 rejection retained, eager geometry unchanged, no A/B/2ms/fullGAME transfer.

**E0121 /0119 — no performance measurement.** Functional factory Frame integration, not comparable optimization of prior refusal. Proposed GAME build wall53.272s/60deps/1changed TU/exports PASS, SHA`3af7461fd775e67df7e522408e91a1052f1ee40351ee024decc4acd5a15808d1`; operational CPU/wall/memory/owned cleanup [receipts](evidence/iteration-0119/validation-summary.json) are not server benchmarks.162factory +15paired cases per plain/ASan PASS; real world backend/resources/fullGAME unmeasured. Original eager geometry, owner/snapshot/VM cost and 2ms target remain open; E0120 rejection unchanged.

**E0120 /0118 — geometry A/B candidate REJECTED.** Windows-2025Server-10.0.26100-SP0, Common KVM processor/4vCPUs; same executable/control/candidate kernel/checksum,4ABBArounds/8runs pervariant/workload/48total. CPU GetProcessTimes, wall QPC, peak memory/raw min/max in [data](evidence/iteration-0118/benchmark.json). [Protocol/source/decision](evidence/iteration-0118/README.md).

| Rays | Iterations/run | Control CPU µs/op | Candidate CPU µs/op | CPU change | Wall control/candidate µs/op |
|---|---|---|---|---|---|
| 1 | 400000 | 5.566 | 0.625 | -88.8% | 5.708 / 0.660 |
| 8 | 200000 | 5.625 | 2.617 | -53.5% | 5.707 / 2.648 |
| 31 | 200000 | 5.820 | 8.867 | +52.3% | 5.941 / 9.093 |

162plain/ASan cases and2976numeric checks pass; geometry state100B vs508B, process peaks approximately5.95–5.97MB.31ray CPU regression+52.3% rejects candidate; distribution/fullfirstthink/actor/SV effects unknown. Not a full game/original hardware/FPS/2ms claim. Accepted E0119/prod/build/user artifact unchanged; no aggregate speedup inferred.

**E0119 /0117 — correctness, no speed A/B.** [Receipts](evidence/iteration-0117/validation-summary.json), source`71b903b097b768a31780f14d174265ad5494815f`:162cases/config plain/ASan,149pose/547point authored traps; GAMEcompilePASS. Ordered actual trace calls stop early; current geometry still eagerly computes31endpoints versus original per-ray work. Restore lazy arithmetic/profile alongside existing snapshots/alias/VM costs before integration; no fullSV/2ms/FPS claim. Build/test CPU/wall/memory overlap is bookkeeping.

**E0118 /0116 — correctness, no speed A/B.** [Receipts](evidence/iteration-0116/validation-summary.json), source`ed27fd380ca756c7f8ff080065303cec8b9a7320`:105cases/config plain/ASan,41authoredpose traps; GAMEcompilePASS. New frame serial/private tag lease and existing full-pool snapshots unprofiled. Pure12byte clock avoids full Session diagnostics/census; this is architectural source evidence, no measured speed claim. Build/test CPU/wall/memory overlap and do not estimate fullSV/2ms.

**E0117 /0115 — functional owner/query acceptance, no speed A/B.** [Receipts](evidence/iteration-0115/validation-summary.json), source`cd173a2f5e5c2cf8d1d4dbe71aacbade9ced8f4d`:35groups/config plain/ASan,37queries/23VMentries/59balanced allocations;4modules compile/link. CPU/wall/peak-memory bookkeeping overlaps, no fullSV/2ms/FPS claim. New protected-storage scans, generic VM metadata and23568B snapshot/admission must be profiled before integration.

**E0116 /0114 — correctness prerequisite, no speed A/B.** [Receipts](evidence/iteration-0114/validation-summary.json), source`83acc3eb54b0cb2be4719c1b532b6dad8680e397`:29groups/config plain/ASan,42actual VM entries,11balanced authored allocations;4modules compile/link. Build/test CPU/wall/peak-memory recorded with concurrent jobs, not a performance result. Added normal Leave branch/generic VM metadata frequency and23568B snapshot/admission require profiling before integration.

**E0115 /0113 — correctness, no speed A/B.** [Receipts](evidence/iteration-0113/validation-summary.json) for source`ff32ad4d9607b7c542d3350e72629177d77a170d`:17groups/config,20VMcalls/3retire callbacks, pairedcompilePASS. Generic VM metadata copies and invalidation now need frequency/CPU/wall profiling before integration, alongside23568B snapshots/admission. Compile/component CPU/wall/peak-memory are bookkeeping, some overlapped; no throughput/fullSV/2ms/FPS claim.

**E0114 /0112 — correctness, no speed A/B.** [Receipts](evidence/iteration-0112/validation-summary.json) for source`1fa059f4f1e738b0533ebf6d74c37ac1fa10702b`: sourceQ adds1024bytes/skeleton; cache visits dependency rows without dense intermediate copies but retains128bone capacity. Actual CPU/wall/peak-memory are compile/probe bookkeeping with some overlapping builds. No cache throughput/fullSV/server2ms/hardwareFPS claim.23568B snapshot/admission still unprofiled.

**E0113 /0111 — functional original probe, no A/B.** [Receipt](evidence/iteration-0111/validation-summary.json):10cases/20ENGINE calls; compile wall0.847859s, native wall0.097394s/CPU0.046875s/peakWS6000640B. Probe`05c6a8d6cc2260327064f9992f2a90952955054b35dce6a09643ba0d9952d735`; original/probe notASan. These timings include process/mapping/checks, not pose cost/server tick/hardwareFPS. Active/proposal/user binaries unchanged;23568B logical snapshot/admission remains unprofiled.

**E0112 /0110 — static architecture research, no measurement.** Active sourcec4a6/proposale11d/userGAMEa605 unchanged. No new CPU/wall/memory performance samples or A/B; previous compile/component results reused.23568B logical snapshot and admission cost remain unprofiled. [Contract/limits](evidence/iteration-0110/README.md).

**E0111 /0109 — correctness, no speed A/B.** Source`e11d1a9fee8bd8a6e25e2c4ac348afe1584f133f`, GAME`f59ab8c2b02d899c67129a3ec6b67e15fc699454cf1a3234265267dce50d55df`, build wall57.124s. [Functional CPU/wall/memory/commands](evidence/iteration-0109/validation-summary.json):126candidate cases +control1; supervisor CPU excludes compiler descendants. New actual admission cost/frequency and unchanged logical23568B thread snapshot still unprofiled. No fullSV/server2ms/hardwareFPS claim.

**E0110 /0108 — correctness; copying cost not measured.** Source`11fc34d909665a4d7c13705a00e2d079adf1f765`, GAME`dad4dfeb8b06904568de56e03d9b27d2a87948e07ac5d8a3d01a23f936295977`, build wall63.735s. Logical Current snapshots row20064/entity3128/journal360/reference16 =23568B, not measured bus traffic. [Functional CPU/wall/memory/commands](evidence/iteration-0108/validation-summary.json):520candidate cases +control1; supervisor CPU excludes compiler descendants. No A/B/fullSV/2ms/hardwareFPS claim. Profile snapshot cost/frequency before production integration.

**E0109 /0107 — functional owner reconstruction, no performance A/B.** Prototype source`0c37e02aa71257cf5a72f422cac0a114ff7eb1cc`, GAME`3ca6200f3c0bf4036836421fc564017f4ff40e477e01219cc02d3c89bb1d15a9`, build wall58.633s. [Per-process CPU/wall/memory/commands](evidence/iteration-0107/validation-summary.json).102candidate cases +oldcontrol1; records describe compile/component function, not fullSV/server2ms/hardwareFPS. Supervisor CPU excludes compiler descendants. No new game or numerical acceleration claim.

**E0108 /0106 — correctness, no speed A/B.** Prototype source`52f880233a54000544c9f153b5a842f2ea3d30c5`, GAME`6ad549a8fe5529ffa2a6fe6e77a6e0e1669a1ad9d8b0d8aec1f03f68753e12a3`; whole GAME build wall63.787s. [Per-process CPU/wall/memory and commands](evidence/iteration-0106/validation-summary.json). Candidate460case functional matrix plain/ASan; control1 reproduces changed-owner defect. Records are compile/test bookkeeping; supervisor CPU excludes descendant compiler work, no inference to fullSV or2ms/hardwareFPS. No game run; unchanged original math/map adapter/legacy receipts reused.

**E0107 /0105 — functional legacy compatibility, no performance A/B.** Candidate7b/source`d8d4e651304a3b86b9d1bc6967b3d4c854a54485`, unchanged source/components/build reused. Actual process wall162.747s/CPU302.062s/peakWS575574016B include software loading/rendering. [Raw groups/process/commands](evidence/iteration-0105/game-compatibility.json). QPC is active-call wall time, includes possible VPS preemption; no per-stageCPU/fullSV/hardwareFPS/server2ms/delta claim.15completed frames/lane are compatibility evidence, not independent map coverage.

**E0106 /0104 — functional map adapter, no A/B.**61plain+61ASan=122cases, one authored CW row/actual dynamic projection/static health/placed enumeration. Final GAME wall65.367s SHA`7b212140244b678036235286ff4b04a3b55d53f98ab5d87755274eeb534f5636`. [CPU/wall/peak-memory/commands](evidence/iteration-0104/validation-summary.json). Fixture/compile bookkeeping and supervisor CPU exclude compiler descendants; no fullSV/hardwareFPS/~2ms/speed inference. Real bootstrap acceptance pending; unchanged original/component maths reused.

**E0105 /0103 — ownership correctness prototype, no performance A/B.**38cases/config plain+ASan,76executions; actual initializer/static health publisher and reader admission/Scope. Final GAME wall59.269s SHA`762ee320afc22550ba2dfe1aa8097b52364e5b63c2fbe42d0c603c2653629158`,60deps/11snapshots/48TUs. [Raw CPU/wall/peak-memory/commands](evidence/iteration-0103/validation-summary.json). Supervisor CPU excludes compiler descendants; resource/map/CAR leaves are authored. Extra lifetime/currentness checks not benchmarked; no fullSV/server2ms/hardwareFPS or speed claim. Active build unchanged; prototype source/algorithm equivalence and correctness are the accepted result.

**E0104 /0102 — functional admission diagnosis, not performance.**9cases/config plain+ASan,18executions; actual public reader refuses before projection/callback/public output under the diagnosed owner mismatch. [Commands/raw CPU/wall/peak-memory](evidence/iteration-0102/validation-summary.json). These are small fixture/compiler processes, not controlled A/B, full GAME/SV or speed evidence. Active/proposal sources and previous GAME builds unchanged; no repeated original13resolver or E0103scope suite.

**E0103 /0101 — functional isolated scope, A/B not performed.**195cases/config plain+ASan; original resolver13 reused. Final GAME wall64.500s, SHA`660a1547b7d7f7076ad9a91c0057d4fb9eebafbd694880bafe8649e48bef597f`,60deps/9snapshots/48affectedTUs. [Raw compile/link/run CPU/wall/peak-memory and commands](evidence/iteration-0101/validation-summary.json). Supervisor CPU/memory exclude compiler descendants and are not whole-build cost; component children include fixture setup/checks. Compact registry version capture follows immutable private lifetime, with no measured improvement claim. No wholeSV/server2ms/hardwareFPS/game performance inference; active source and delivered build unchanged.

**E0102 /0100 — functional native-frame receipt, not a performance A/B.** Same src`c4a6dffb4b87f22659a52ca016ed6f7a8421a1ef`/GAMEa605a4, prior build/components reused. Observer records3groups×5completed native/current/exclusive frames1000..1700, no paused/failed. [Raw groups, process CPU/wall/memory/commands](evidence/iteration-0100/game-acceptance.json). Per-stage QPC is active-call wall time including possible preemption, not CPU; full software-client wall178.687s/CPU367.734s includes load/render. No hardwareFPS/fullSV/~2ms/equivalent control claim or new optimization candidate.

**E0101 /0099 — functional architecture, no controlled speed comparison.** Source`c4a6dffb4b87f22659a52ca016ed6f7a8421a1ef`, GAME`a605a425648bd41515293f7bb44386b6cf4e8d88348a9f21f5a3bb9a8806b713`4055552B; standard compile wall61.118s.43targeted+193SETANIM/5profile/3detail cases/config plain/ASan PASS. Whole software client wall300.216s/CPU757.688s until owned deadline/reap; not SV/FPS/A-B. [Commands/hashes/CPU/wall/memory/limits](evidence/iteration-0099/game-acceptance.json). Current sparse branch preserved; new prephase deep staging cost unmeasured, functional baseline must be qualified before optimization.

**E0100 /0098 — contract/control, no performance candidate.** Source1be7/GAMEf032 unchanged; E0099 standard GAME compile/hash reused. Two component builds/runs PASS (12cases each; same8unique original calls repeated), ASan applies reconstructed component only. [Commands/CPU/wall/memory/inputs](evidence/iteration-0098/validation-summary.json). Test startup/resource preparation/original ABI leaves are not comparable A/B or a full server tick. No GAME/renderer FPS measurement, production rebuild or game replay justified by this diagnostic-only change.

**E0099 /0097 — функциональная реконструкция, без speed claim.** Source`1be7cecb53f49da367c857f1b2cf69059cf7867e`, GAME`f0320b3f92f18fc27f523ab3b725855c45459bacd5b814978b990e9bc85c79f8`4054016B; standard compile wall78.113s.45tag+875cold/cache cases/config plain/ASan PASS. Whole software client wall172.174s/CPU351.672s, loading/rendering included; не SV/FPS/controlled A/B. [Команды/хеши/CPU/wall/память](evidence/iteration-0097/game-acceptance.json). Original geometry/phase validators reused; ускорение не измерялось.

**E0098 /0096 — functional phase restoration, no speed benchmark.** Source`c120b1bec4112b1e40a14f722ccbeb148edddbf1`, GAMEd139546;27validator/26resource/875regression cases per plain/ASan and GAME wall61.993s PASS. Actual full software client wall300.190s CPU736.000s until owned deadline/reap. [CPU/wall/memory/module/source commands](evidence/iteration-0096/game-acceptance.json). Includes loading/rendering; no controlled A/B/SV/fulltick/FPS or hardware claim. Repeated phase/snapshot verification cost is unmeasured; any optimization needs its own comparable measurement after functionality. Old head/cache/tag geometry receipts retain their declared scopes.

**E0097 /0095 — semantic restoration, no speed claim.** Source`a42968fc7275a622209bda81e95341123f2a3e4b`, GAME`6f76db6cab2fa50204b480d989adc68fc1b8f0fa6f3b989cab9e09e119f1b8ba`; standard GAME wall66.756s, unchanged other3modules reused.834cold+41cache and17resource cases per plain/ASan PASS. [Commands/source/binary/dependency/CPU/wall/memory](evidence/iteration-0095/validation-summary.json). These are completion receipts; compiler supervisor CPU excludes descendants and some component runs overlap compile. No controlled A/B, SV tick, hardware FPS or correspondence to a full-game gain. Old TAG_EYE77 geometry timings are not head-getter benchmarks.

**E0096 /0094 — contract investigation, no performance candidate.**18actual-source preparation cases plain+18ASan,4unique original cache cases replayed twice, both builds/runs PASS. [Commands/source/binary/dependency/CPU/wall/memory receipts](evidence/iteration-0094/validation-summary.json). Test timings measure component/compiler processes, not SV/Game tick speed; no comparable A/B or hardware FPS. Active source1783170/GAMEb0d905 unchanged, E0094 standard GAME/paired modules reused; no new module build/game trial.

**E0095 /0093 — functional software-GL trials, no benchmark.** Active source`1783170e2969885e211c66f39498d31b60d8fc98` unchanged, exact E0094 GAME loaded. Full client startup/control wall176.282s CPU367.453s; diagnostic wall180.207s CPU379.234s. These include rendering/loading and VPS/driver threads; not active SV cost, speed A/B or hardware FPS. Peak memory/commands/pins in [summary](evidence/iteration-0093/validation-summary.json). Private diagnostic GAME compile61.277s; production compile/component receipts reused.

**E0094 /0092 — functional correction, no performance claim.** Source`1783170e2969885e211c66f39498d31b60d8fc98`, GAME`b0d905826462deeb0629789257f1ffee58293e1c58ece6f13ee02b8a68df8af4`.28control/56candidate/8unique original helper cases PASS; changed GAME wall62.098s; unchanged paired modules reused. Completion CPU/wall/peak in [summary](evidence/iteration-0092/validation-summary.json), supervisor CPU excludes compiler descendants/parallel VPS contention. No speed/full tick/FPS or comparable performance A/B.

**E0093 /0091 — correctness, no A/B.** Active source`12b5419d4e10b6f8eb05fbe5ddccda78e2bb8222` unchanged; proposal`b65648909c9dde8d31479da89ca8a2be2f1054d7`.13original resolver +280proposal cases PASS; changed GAME wall63.375s, unchanged paired ENGINE/CGAME/UI reused after dependency exclusion. Native CPU/wall/peak/commands in [summary](evidence/iteration-0091/validation-summary.json); supervisor CPU excludes compiler descendants. No full tick/actor/FPS gain claimed; no performance A/B or unchanged game launch. Real resource/current-pose cost unmeasured.

**E0092 /0090 — correctness reconstruction, no A/B.** Active source`12b5419d4e10b6f8eb05fbe5ddccda78e2bb8222` unchanged; proposal`2d5c6a45d5195ee8c6b2b0b3dacdac57afdb54a1`.6original-method call cases +240proposal cases PASS; proposed final GAME rebuild wall57.340s (unchanged paired modules reused). Native child CPU/wall/peak/commands in [summary](evidence/iteration-0090/validation-summary.json), not full GAME tick. Supervisor CPU excludes compiler children; parallel compiler/ASan/VPS noise present. No unchanged game/GUI or active rebuild; model-resource/current-pose cost unmeasured, no speed claim.

**E0091 /0089 — isolated correctness prototype, not performance.** Active source`12b5419d4e10b6f8eb05fbe5ddccda78e2bb8222` unchanged; proposal`a046465d9a45a4bd14c81e697688238fbb7c889d`.312component checks plain/ASan, proposed4module wall172.167s. Native CPU/wall/peak/commands in [summary](evidence/iteration-0089/validation-summary.json); supervisor CPU excludes compiler descendants, parallel compiler/ASan/VPS noise present. No A/B, full tick/actor/FPS claim, active source rebuild or unchanged game launch. Real DObj/resource load cost and replacement/pose remain unaccepted.

**E0090 /0088 — functional model registration, no performance claim.** Source`12b5419d4e10b6f8eb05fbe5ddccda78e2bb8222`, GAME`227dedf49018600fa6b15e67e932e26c15fe44cdf5978b142c7752b04f14b455`.182component checks plain/ASan PASS; native CPU/wall/peak and compiler commands in [summary](evidence/iteration-0088/validation-summary.json).4module wall144.386s, supervisor CPU excludes compiler descendants; parallel ASan/compiler and VPS noise make these noncomparative completion measures. No A/B, full tick/actor/FPS result or unchanged game run. Resource-bank/configstring/copy overhead unmeasured; genuine model/pose pending.

**E0089 /0087 — no production/performance candidate.** Source`0192428a4f65313ca782f6cb0e3e920429d09fcb`/GAME E0088 unchanged and rehashed.64diagnostic checks PASS plain/ASan; native process CPU/wall/peak in [summary](evidence/iteration-0087/validation-summary.json) establish completion only. No A/B, full module rebuild, unchanged startup/Training or hardware FPS measurement. VPS/environment same; no active GAME tick/actor speed claim.

**E0088 /0086 — root-pose correctness, no A/B.** Source`0192428a4f65313ca782f6cb0e3e920429d09fcb`, GAME`b554e0cb61461761a4b549e85bb137184b5f6a31e57569fcd24ee5b08091abe9`;168cases PASS. Genuine early probe CPU6.328125s/wall6.538424s/reaped/no timeout with changed frontier spawnTurret4, not a speed result.4module wall168.060s, supervisor CPU excludes compiler children. Native CPU/wall/peak in [summary](evidence/iteration-0086/validation-summary.json). VPS/preemption/concurrent compiler noise unchanged. Full per-query XAnim decode/copy unmeasured; no full tick/actor/FPS claim.

**E0087 /0085 — функциональное подключение, без performance A/B.** Source`ec32f3d8acfa97b7b9cabd81bfca51695cb7fca8`, GAME`174ddebc06e32337756cfc9ace2900add4e428006aee336fc729a216f576f436`;88component cases PASS. Genuine dedicated early probe CPU6.296875s/wall6.775603s/reaped/no timeout, новый getstartOrigin671 frontier — не ускорение GAME.4module wall141.290s, CPU supervisor-only без compiler children; actual native-process CPU/wall/peak в [summary](evidence/iteration-0085/validation-summary.json). VPS/шум прежние, whole GAME не ASan. Existing full CW view/copies/stability checks пока не измерены; полного SV tick/актора/FPS утверждения нет.

**E0086 /0084 — функциональная реконструкция, A/B не выполнялись.** Source`bbb01ca21c6ff1505560475e3e078ffec2f41ee3`, GAME`7c9e40462a1828e7604aa882c02c91a8e5a59d87108cbe0db528e31c809f99e9`. Genuine early dedicated observation CPU5.703125s/wall5.950749s, reaped/no timeout; новый graph frontier исключает трактовку startup как ускорения. [Полные process/peak/build commands](evidence/iteration-0084/validation-summary.json).4module wall139.674s, CPU supervisor-only без compiler descendants. VPS unchanged; concurrency/hypervisor noise возможны.112new cases/11legacy PASS; не полный SV тик/стоимость актора/FPS, real item gameplay pending. [Границы](evidence/iteration-0084/README.md).

**E0085 /0083 — performance candidate отсутствует.** Production`83281dcb6b1d46048904c764264c9c29d256c3ff` unchanged, GAME E0084 hash перепроверен.11-case link-only diagnostic compiled/ran/reaped; CPU/wall/peak owned processes в [summary](evidence/iteration-0083/validation-summary.json) служат контролю завершения, не измеряют GAME тик/актора/ускорение. A/B, software FPS и повторная полная сборка не выполнялись; E0084 четырёхмодульная приёмка переиспользована. Hardware/environment unchanged. [Результат](evidence/iteration-0083/README.md).

**E0084 /0082 — correctness, A/B NR.** Common KVM4vCPU/Windows MSVC14.52 x86; source`83281dcb6b1d46048904c764264c9c29d256c3ff`, GAME`caa3854a1df23dd562a05d841121aae9bba6f738668af21d771fe750791f97ab`.4160original native oracle calls and372component cases plain/ASan PASS; commands/CPU/wall/peak/pins in [summary](evidence/iteration-0082/validation-summary.json) and [contract](evidence/iteration-0082/original-range-contract.json). Genuine dedicated early1repeat:CPU5.703125s/wall5.8805867s, immutable16PK3, next spawn1382; changed graph frontier prevents interpreting startup time as speed gain. Whole build CPU supervisor-only, not aggregate compiler load. No full SV tick/hardware FPS claim.

**E0083 /0081 — correctness, performance A/B NR.** Common KVM4vCPU/Windows MSVC14.52 x86; source`068cb50eaeaf6fc1c1305339f7c61eddc973228c`, GAME`bbf614bce4044843eb3e6089ce177651770fccdfbbae5d7dff569a139815b3d9`.180accepted cases plain/ASan, exact resource/CPU/wall/peak/binary pins in [summary](evidence/iteration-0081/validation-summary.json). Genuine dedicated early1repeat:CPU5.78125s/wall6.2438076s, immutable16PK3, next randomFloatRange67. Not a comparable tick gain against earlier changed graph frontiers. Build CPU supervisor-only, not aggregate compile load.

**E0082 /0080 — correctness, no speed A/B.** Common KVM4vCPU/Windows MSVC14.52 x86; source`a30fe45d1e3478330844109c8ed02437e8136fa8`, GAME`a968757e807418464af106d45cd2391f1dcf413203da9597b29ffc908ecaee74`.300accepted component groups, actual native CPU/wall/peak and reproduction in [summary](evidence/iteration-0080/validation-summary.json). Genuine dedicated early1repeat:CPU5.828125s/wall6.1674598s, immutable16PK3, next getWeaponModel:560. Not comparable tick/performance gain against E0081 because the graph frontier changed. New duration adapter reads/decodes/releases per query; remaining cost unmeasured, not original loaded-resource performance parity. Build CPU is supervisor-only, not aggregate compiler load.

**E0081 /0079 — correctness, A/B не проводился.** Common KVM4vCPU/Windows x86 MSVC14.52; source`f0e27f7e04a1c5e4d28dd34f01169ed2a4130ab7`, GAME`10e63f080aaf7931932fb847732a6aba384066e9e957ac0218435144951c3df8`.12864numeric original-helper matches и232VM/Session cases plain/ASan PASS; process CPU/wall/peak memory, команды и binary/source pins в [summary](evidence/iteration-0079/validation-summary.json). Genuine dedicated early probe1repeat:CPU6.890625s/wall7.6009052s, новый getanimlength:24; original16PK3 unchanged. Это стоимость функционального startup/prepass процесса, не active GAME tick. Whole-module build130.673s wall; CPU3.4375s относится только Python supervisor и исключает compiler children, не общая compile load. Контроль/кандидат speed test NR, ускорение не заявляется.

**E0080 /0078 — original data capture, не A/B.** Один original startup process: CPU200.125s, wall71.304s, peak working set234127360B; captured ENGINE/API at8.820s, subsequent natural exit1/reaped. Это whole startup/Mesa/GUI/CGAME workload, не dedicated/headless/SV tick proof и не hardware FPS. Port не запускался, production unchanged, no speed claim. [Данные/границы](evidence/iteration-0078/original-world-object-contract.json).

**E0079 /0077 — architecture/correctness, без performance A/B.**4accepted native runs (source26+26cases и native GAME adapter plain/ASan). CPU/wall/peak-memory — whole-child functional diagnostics, stdout plain/ASan equal; полного GAME/SV или speed claim нет. Повторный module build связан с изменённой queue dependency; прежние source runs не final acceptance. [Команды/данные](evidence/iteration-0077/validation-summary.json).

**E0078 /0076 — correctness reconstruction, без performance A/B.**10native component processes plain/ASan; CPU/wall/peak memory и Common KVM4vCPU environment сохранены в summary, это не real hit cost/full SV. Выводы plain/ASan functional cases равны; прежние fixture timing outputs не используются как speed proof. GAME4025344B; no acceleration claim. [Данные/команды](evidence/iteration-0076/validation-summary.json).

**E0077 /0075 — functional boundary diagnostic, не A/B.** Два native processes plain/ASan,16 authored VM cases; CPU/wall/memory — whole-child diagnostics в summary. Native host counter не измерение damage/стоимости и не реальная игровая операция. Production/GAME unchanged, ускорение/full SV не заявляются. [Данные](evidence/iteration-0075/validation-summary.json).

**E0076 /0074 — архитектурное изменение; A/B не проводилось.** Queue/adapter components plain/ASan и real VM обоих исполнителей прошли; CPU/wall/memory whole-child diagnostics сохранены в validation-summary. Native compare runner также печатает прежние fixture timings: они не используются для оценки ускорения. GAME/полный SV/software FPS не измерялись, hardware performance не заявляется. [Данные/команды](evidence/iteration-0074/validation-summary.json).

**E0075 /0073 — original static lifecycle, без performance-измерения.** Source1f24/бинарники unchanged; compile/components/game/A-B/CPU/wall/memory NR. Queue capacity256 и record12B — layout, не замер стоимости; ускорение/full SV не заявляются. [Результат](evidence/iteration-0073/README.md).

**E0074 /0072 — static architecture result, без benchmark.** Production1f24 и бинарные модули неизменны; новых сборок, игровых запусков, A/B, CPU/wall/memory измерений нет. Две CRT-выборки endpoint — статический call-contract вывод, не замер стоимости. Ускорение/полный SV тик не заявляются. [Доказательства](evidence/iteration-0072/README.md).

**E0073 /0071 — real-resource functional diagnostics, не ускорение.** Current source1f24 unchanged, Windows VPS/KVM4vCPU/MSVC x86. Plain108+ASan108 DATA groups, один child/config; concurrent builds, CPU/wall/peak/binary/commands в [build-summary](evidence/iteration-0071/build-summary.json). Нет повторных A/B/B-A, softwareGL не использовался, короткие process metrics не измеряют GAME handler/full SV tick/FPS. [Exact functional outcomes](evidence/iteration-0071/component-summary.json).

**E0072 /0070 — функциональные диагностики, не performance experiment.** Windows VPS/KVM4vCPU; MSVC x86 стандартный recipe. По одному plain/ASan component child,44groups каждый; hashes/commands/CPU/wall/peak в [components](evidence/iteration-0070/components.json). Один genuine dedicated ENGINE early-prepass: CPU6.25s, wall6.8574702s, no timeout/reap; VFS postlink0 и known preflight refusal, не active SV cost. [ENGINE metadata](evidence/iteration-0070/engine-summary.json) · [4module hashes/config](evidence/iteration-0070/build-summary.json). Контроля/повторов/A-B нет, скорость/FPS/fulltick не заявлены.

**E0071 /0069 — menu-only process bookkeeping, не A/B.** Windows VPS/KVM4vCPU/noGPU, Mesa26.3.1/llvmpipe GL4.6/year2005. Current GAME b0fc/src9de и approved ENGINEe406; первый процесс с новой CGAME/UI, один control с прежней принятой парой. Wall753.5668354/248.3615395s, CPU1998.421875/627.3125s, peakWS157937664/160780288B, peakPF429682688/430305280B. Разные длительности/действия, по одному запуску, GAME не наблюдался загруженным; нельзя вычислять ускорение, стоимость SV, аппаратный FPS или даже сравнимую CPU-нагрузку двух путей. Оба остановлены намеренно/reaped. [Точные hashes/settings/process metrics](evidence/iteration-0069/result.json).

**E0070 /0068 — architecture feature; no speed candidate.** Source parent `a470bcc8f6d363a28b1ed7c6b01de5f57449eb53`, control src0fe→candidate `9de55ebd944ecd6087e931dac8e3ba4a5518515b`.192 namespace groups and4GSC suites PASS; per-child CPU/wall/memory/compiled hashes in [build-summary](evidence/iteration-0068/build-summary.json). Test/backend runs are functional diagnostics, not paired old/new A/B; no full SV tick/FPS or acceleration conclusion. New provider cost is not projected onto whole GAME.

**E0069 /0067 — single-run component diagnostics, не ускорение.** Windows VPS/KVM4vCPU; parent `952d16e7def019551422bad62e86ae0882c01d46`, src0fe unchanged. Plain24+ASan24 groups PASS; per-child CPU/wall/memory и binary/config/input hashes в [build-summary](evidence/iteration-0067/build-summary.json). По одному native process/config, builds concurrent; control/repeats/A-B нет, GAME/whole-tick/FPS claims нет. Namespace ordering — source finding, не benchmark.

**E0068 /0066 — component execution diagnostics, не A/B.** Windows VPS x64/KVM4vCPU, MSVC x86; parent `af7ab6ed93c556b453069de592baf6191fa05d18`, production0fe unchanged. По одному native process plain и ASan; builds выполнялись параллельно, softwareGL не использовался. CPU/user/kernel, wall, peak working set/pagefile и binary/config hashes сохранены в [build-summary](evidence/iteration-0066/build-summary.json).144 functional groups PASS; control/candidate repeats и speed/full SV tick выводов нет. ASan/обычный процесс нельзя сравнивать как performance-кандидаты.

**E0067 /0065 — source-only, без performance-измерения.** Parent `7e0712b11e14fa5d986287a627d8708891582074`, production src-tree `0fe962e5eb7495f8727f177ddc42b0a228895658` неизменен.42 conditional integer combinations — математический bound, не CPU benchmark/VM replay; A/B, CPU/wall/memory новых сборок не измерялись. Скорость/стоимость GAME не заявляются. [Доказательства](evidence/iteration-0065/README.md).

**E0066 /0064 — partial actuator trials; не A/B**

Same VPS Windows Server2025 / KVM4vCPU / около8GiB / no GPU, Mesa26.3.1 llvmpipe/GL4.6/year2005. Старые CoD binaries/source0fe, новые только test CFG/launchers. По одному разному workload; original-v2 и port первый пересекались, были capture timeouts. Ни пары контроля/кандидата, ни comparable repeat, ни GAME-only scope нет.

| Полный собственный процесс | Wall, s | CPU, s (user / kernel) | Peak working set, B | Peak pagefile, B |
|---|---:|---:|---:|---:|
| Original prototype, own supervisor stop | 440.8887385 | 889.0 (746.8125 / 142.1875) | 247762944 | 287014912 |
| Original v2, owned480s deadline | 480.6088545 | 916.890625 (768.515625 / 148.375) | 230567936 | 264052736 |
| Port concurrent, own supervisor stop | 249.5476931 | 329.96875 (277.328125 / 52.640625) | 159154176 | 430182400 |
| Port standalone v2, owned360s deadline | 360.3950158 | 654.171875 (557.09375 / 97.078125) | 671465472 | 917270528 |

Все reaped/allpins PASS. Это loading/menu/diary/stance/operator-wait/renderer полные процессы; числа не дают ускорения, hardware FPS или стоимости тика. Retail crouch/prone camera deltas приняты в bounded scope; corrected cycle/jump/trace TESTING. [Case receipts](evidence/iteration-0064/runtime-cases.json).

**E0065 / 0063 — gameplay progression, не benchmark**

Same VPS Windows Server 2025 / KVM4vCPU / около8GiB / no GPU, Mesa26.3.1 llvmpipe LLVM23.1.6 / GL4.6 compatibility / extensionyear2005. Прежние source0fe/test ENGINEe406/3DLL, fixed controls CFG72026b3f…d6ab. Один functional port workload: menu/loading/diary, пять табличек, случайная цель, подход к воротам, camera/viewpos/objectives. Original control/A–B/B–A/repeats отсутствуют.

| Полный собственный процесс | Повторов | Wall, s | CPU, s (user / kernel) | Peak working set, B | Peak pagefile, B |
|---|---:|---:|---:|---:|---:|
| Port test ENGINE, own supervisor stop | 1 | 1044.1865337 | 1408.34375 (1212.40625 / 195.9375) | 891928576 | 1139924992 |

Три цели DONE / четвёртая CURRENT, own stop/reap/all pins PASS. Числа включают startup, renderer, GAME, UI и operator waits; это не GAME CPU/tick, ускорение или hardware FPS. Manual wheel latch и интервалы между tool calls не являются physical hold/точным timed replay. [Receipts](evidence/iteration-0063/runtime-result.json).

**E0064 / 0062 — functional actuator trials, не A/B**

Same VPS: Windows Server 2025 / KVM 4 vCPU / около 8 GiB / no GPU, Mesa 26.3.1 llvmpipe LLVM 23.1.6 / GL4.6 compatibility / extension year2005. CoD source0fe и прежние четыре modules unchanged; port использует отдельный test ENGINE e406fbfc. По одному разному полному workload: private staging, menu/Regular/diary, движение, viewpos, camera turn, objectives overlay. Нет одинаковых временных границ, A/B–B/A, повторов или GAME-only scope.

| Полный собственный процесс | Повторов | Wall, s | CPU, s (user / kernel) | Peak working set, B | Peak pagefile, B |
|---|---:|---:|---:|---:|---:|
| Original, own supervisor stop | 1 | 289.6576478 | 589.984375 (497.578125 / 92.40625) | 247083008 | 286793728 |
| Port test ENGINE, own supervisor stop | 1 | 450.2458096 | 657.234375 (561.671875 / 95.5625) | 714133504 | 961794048 |

Оба movement/OFF/stable-camera и objectives-toggle функциональных результата приняты; reaped/all immutable pins PASS, включая655B test CFG SHA72026b3f…d6ab. Нельзя вывести выигрыш GAME, стоимость тика, hardware FPS или numerical parity. [Ordered numeric receipts и hashes](evidence/iteration-0062/controls-receipts.json).

**E0063 / 0061 — функциональная первая задача, без A/B**

Windows Server 2025 / KVM 4 vCPU / около 8 GiB / no GPU; Mesa 26.3.1 llvmpipe LLVM 23.1.6, OpenGL 4.6 compatibility, extension year 2005. Прежние DLL + изолированный ENGINE `e406fbfc…8b7f7`, production source `0fe962e5…`. Один полный port workload: menu/loading/diary/intro/five signs; исходного парного original/control workload в этой итерации нет. Числа включают клиент, UI, renderer и GAME, не стоимость тика.

| Полный собственный процесс | Повторов | Wall, s | CPU, s (user / kernel) | Peak working set, B | Peak pagefile, B |
|---|---:|---:|---:|---:|---:|
| Port test ENGINE, own supervisor stop | 1 | 801.6722701 | 1265.953125 (1087.703125 / 178.25) | 788299776 | 1037283328 |

Objective 1 DONE / objective 2 CURRENT, own stop/reap/all pins PASS. CPU и wall записаны отдельно; прирост, FPS или 2 мс/tick не выводятся. RDP 1500 s self-exit wall 1500.7613407 s / exit 0 / no outer timeout / job closed / reaped. OSK fixture wall 301000 ms, dropped 0, W events 0; это scope failure ввода, не performance benchmark. [Хеши и параметры](evidence/iteration-0061/runtime-result.json).

**E0062 /0060 — реальные Training startup workloads, не A/B benchmark**

Same VPS/Mesa26.3.1/year2005, но разные последовательности loading/menu/diary/gestures/asset work; original view pitch изменён. Port сохраняет accepted3DLL и использует отдельный E0060 testEXEe406fbfc…8b7f7. Эти полные процессы включают startup, GAME, renderer и UI; из чисел нельзя вывести выигрыш GAME/тика или visual parity.

| Полный own process | Wall, s | CPU, s (user / kernel) | Peak working set, B | Peak pagefile, B |
|---|---:|---:|---:|---:|
| Original, deadline600s, остановлен своим supervisor | 516.8783846 | 1032.625 (872.09375 /160.53125) | 247566336 | 286662656 |
| Port test candidate, остановлен своим supervisor | 522.1488498 | 964.140625 (822.390625 /141.75) | 684015616 | 933584896 |

Оба reaped/allpins PASS. Native RDP1500 selfexit0/wall1501.0530711s/no outer timeout/jobclose/reap, fixtureexit0/no logoff. W receiptgap26340µs — интервал доставки down/up в owned fixture, не physical hold/input latency benchmark. Menu observer160samples/WinError299 закончил допустимый scope при UI unload; fresh diary172samples complete. Загрузка/init приняты в bounded scope, objectives/save-load/transition и speed comparison открыты. [Receipts и checkpoint hashes](evidence/iteration-0060/README.md).

**E0061 /0059 — функциональный срок сеанса, не benchmark**

Same WindowsServer2025/KVM4vCPU/8GiB/noGPU. FreeRDP3.34.1 Sample/Release/x64, private OpenSSL3.6.4/Zlib1.3.2 and softwareGDI1280×720/serveraudio unchanged. New helper3637760B SHA1a8c62c3…6d185 vs retained3637248B65f7…d904. One actual240s trial: wall241.3195867s/exit0, outer285s notused. Query processage227.1865644s/WTSActive and actualSkycounter210 at225.688s; fixture owndeadline220s/exit0. CPU/memory notcollected, no candidate/control CPU comparison, no CoD/simulation/FPS claim. Historical180s sessions are functional control evidence only. [Receipt](evidence/iteration-0059/validation.json).

**E0060 /0058 — временный input test, без speed claim**

Same KVM4vCPU/8GiB/noGPU/Mesa26.3.1/year2005. Derivative ENGINE e406fbfc… vs base385d5d34…, accepted3DLL unchanged; journal off. Capture/menu run: wall120.4407493s, CPU284.78125s (243.0625user/41.71875kernel), peakWS158158848B/pagefile429907968B. Focus run: wall151.5461179s, CPU330.8125s (281.203125user/49.609375kernel), peakWS159313920B/pagefile430149632B. Different deadlines/window focus/UI workloads, no AB/BA/tick/hardware-performance comparison.738non-atomic snapshots, nativeAPI witness1562ms,2RDP180.4809056/180.3884632s; functional durations only. [Receipts](evidence/iteration-0058/runtime-result.json).

**E0059 /0057 — функциональная UI диагностика, без кандидата ускорения**

Same KVM4vCPU/8GiB/noGPU/Mesa26.3.1/year2005/src0fe. Journal1 changes I/O and disables local smoothing. Port1 wall180.2384028s/CPU509.859375s, peakWS153800704B/pagefile428138496B; port2 wall120.1710712s/CPU288.703125s, peakWS157671424B/pagefile429604864B. Different deadlines/input/session states, no AB/BA/tick extrapolation. UI418 snapshots/60.0641695s, configured100ms interval, observed scheduling gaps included; not an input latency benchmark. LocalRDP181.218833s/exit0. [Receipts](evidence/iteration-0057/runtime-result.json).

**E0058 /0056 — input/event diagnostics, no speed experiment**

Same WindowsServer2025/KVM4vCPU/~8GiB/noGPU/src0fe. One own-window click: WM receipt separation48.831ms; one F8:14.808ms withscan0. QPC-relative WindowProc times include dispatch/scheduling, not physical input latency or minimum game hold. No repeated distribution/AB/BA claim.

Two same-source port menu runs, different deadlines:90.4205814s wall/210.734375s CPU (177.21875user/33.515625kernel), peakWS161173504B/pagefile430530560B;180.2034014s wall/418.28125s CPU (356.140625user/62.140625kernel), peakWS160948224B/pagefile430198784B. All own deadline/reap/pins PASS. The first center action was missed by deadline; second no transition. These are whole software-rendered menu workloads, not comparable performance candidates/GAME tick metrics. [Receipt](evidence/iteration-0056/runtime-result.json).

**E0057 /0055 — functional local RDP, no speed comparison**

WindowsServer2025/x64/KVM4vCPU/~8GiB/noGPU. FreeRDP3.34.1 x64/MD, candidate2 SHA65f7f6ee00fd7bd2586d62ebef76c58a068512e705b10859a939269a68a8d904, OpenSSL3.6.4, serveraudio/1280x720/32bpp/softwareGDI; genuine source decoding retained, RDP GFX/RFX/NSC off for lossless neutral markers (no CoD GL change). One failed pre-network candidate1 and one successful181.6395836s localRDP connection; not AB/BA or comparable workloads.

Actual original menu run: CPU111.578125s (user90.671875/kernel20.90625), wall60.359062s, peakWS115486720B/pagefile227385344B; owneddeadline/reap. Same original/Steam/Mesa/year2005 profile, now genuine CABLE/localRDP; actual menu/Miles PASS, single quickclick no transition. Whole software-rendered client time is not GAME tick cost or hardware FPS. Src0fe unchanged; no speed claim. [Receipt](evidence/iteration-0055/runtime-result.json).

**E0056 /0054 — audio/session functional trial, no performance comparison**

Windows Server2025/x64/KVM4vCPU/~8GiB, production src0fe unchanged; one unchanged retail+Steam+Mesa26.3.1 llvmpipe/year2005 menu run. Real Remote Audio endpoint was present at startup; parent RDP disconnected later. Whole child CPU592.171875s (user547.4375/kernel44.734375), wall240.3582853s, peak working set116649984B, peakpagefile228175872B. Owned deadline/reap, all original/runtime/Steam/Mesa pins PASS. Main menu and Miles init accepted only during active RDP; no Training/input/performance claim. This is not comparable to E0055 audio-fatal or component GAME timing and not an A/B sample. [Receipt](evidence/iteration-0054/runtime-result.json).

**E0055 /0053 — exception/compatibility diagnostics, no speed comparison**

Windows/KVM4vCPU/~8ГиБ; src0fe unchanged, exactE0050fourmodules reused. SameprivateSteam/Mesa26.3.1/llvmpipe4.6 inputs, two different diagnosticmodes/endpoints,1runeach. Native capture/OS dump writer pauses target; notAB/BA and notmatchingworkloads.

| Case | CPU, с | Wall, с | Peakworking set, байт | Peakpagefile, байт | Outcome |
|---|---:|---:|---:|---:|---|
| Uncapped original/debug | 4.296875 | 22.1051250 | 326230016 | 201158656 | NaturalC0000005, fullprivate326291294Bdump, reap |
| Explicit2005 original/nondebug | 3.484375 | 237.0796881 | 71573504 | 207351808 | R_Initfinished, audiofatal dialog, ownedstop/reap |

CPU=directchild GetProcessTimes user+kernel, excludes Python/debugger/dumpwriterCPU. Wall supervisedlifecycle includes debuggerpauses/dump interval/dialogwait untilwait; excludes privatecopy preparation/finalhashgate. PeakWS may include dumprelatedpaging. Differentendpoints, debugpresence anddriveradvertisement forbidperformanceinference. SoftwareFPS/GAMEtick/hardwareperformance не измерялись. [Exactreceipts](evidence/iteration-0053/runtime-result.json).

**E0054 /0052 — CPU WGL functional outcomes, no performance claim**

Windows/KVM4vCPU/~8ГиБ. Actualx86Mesa26.3.1/LLVM23.1.6/llvmpipe256bits, OpenGL4.6compat; exact2DLLhashes/package/source/modulepins вreceipts. Sourceparent1790fe6/src0fe unchanged; port4E0050modules. По1последовательному запуску, разные работы/endpoints; не AB/BA и не component/game/hardwarebenchmark.

| Case | CPU, с | Wall, с | Peakworking set, байт | Peakpagefile, байт | Итог |
|---|---:|---:|---:|---:|---|
| Original privateMesa+Steam | 3.40625 | 13.0689758 | 82616320 | 203509760 | GLfeature check passed, naturalE06D7363/reaped |
| Port privateMesa menu | 384.90625 | 170.5571446 | 157618176 | 429486080 | Mainmenu observed, input notaccepted, ownstop/reap |

CPU=GetProcessTimes user+kernel прямогоchild, может быть большеwall при несколькихCPUthreads. Wall supervisedlifecycle доwait, не resourcecopy/hashgate. Startup/CPUrenderer/UI/diagnostics входят вчисла. GDI/Mesa, original/port и component/fullGAME costs не сравниваются как ускорение. SoftwareFPS не измерялся; hardwareperformance/GAMEtick/~2мс не подтверждаются. [Actualreceipts](evidence/iteration-0052/runtime-result.json).

**E0053 /0051 — functional Steam/display diagnostics, без speed candidate**

То же Windows/KVM VPS4vCPU/~8ГиБ, src0fe unchanged, portE0050exactmodules. Original systemGDI1.1 feature refusal после childSteamPATH; port Training capture/input blocked by WTSDisconnected. По1последовательному запуску, разная работа/stop point, не AB/BA.

| Case | CPU, с | Wall, с | Peak working set, байт | Peak pagefile, байт | Итог |
|---|---:|---:|---:|---:|---|
| Original private+SteamPATH | 2.75 | 97.1591418 | 33681408 | 166326272 | Actual Steam.dll, GLfeature refusal, owned stop/reap |
| Port Training | 140.671875 | 144.5872053 | 427823104 | 678256640 | Actual3modules/GL; no screenshot/input acceptance; owned stop/reap |

CPU=GetProcessTimes user+kernel прямогоchild; wall — supervised process доwait, не подготовка/копирование/hashgate. Dialog wait/loading/CPUrenderer входят в числа; нельзя сравнивать строки как ускорение, GAMEtick/FPS или эквивалентность. Exact+set/source/driver/process pins в [receipts](evidence/iteration-0051/runtime-result.json). Новых component/production compile/performance прогонов не было.

**E0052 /0050 — baseline и functional process accounting**

VPS прежний Windows/KVM,4vCPU/~8ГиБ, без GPU. Source parent `ac040d6976a21f0e5a161455aca7eb6d6a22317c`, src-tree `0fe962e5eb7495f8727f177ddc42b0a228895658` unchanged; порт использует точные4 E0050 module hashes. Новых production compile/performance кандидатов нет. Последовательные original V1/port V2 выполняют разные диагностические сценарии, по1запуску; это не A/B.

| Case | CPU, с | Wall, с | Peak working set, байт | Peak pagefile, байт | Результат |
|---|---:|---:|---:|---:|---|
| Private retail menu V1 | 1.59375 | 103.8054853 | 31698944 | 27607040 | Failed to find Steam доGL; exit0xFFFFFFFF, natural observed exit/reap |
| Private port menu V2 | 2.390625 | 90.1023665 | 56524800 | 302444544 | GDI Generic1.1 initialized; screenshot not accepted; own90s deadline/reap |

CPU=GetProcessTimes user+kernel прямогоchild; wall от начала supervised process lifecycle до wait, не время подготовки/копирования1.24ГБ private resources и не весь финальный hashgate. Мemory — peak process counters. Retail dialog wait/port startup idle и различная длительность исключают сравнение строк. Это не loading benchmark, GAME tick cost, softwareFPS/hardware performance или новое ускорение. Вытеснение гипервизора отдельно не измерено. [Exact settings/modules/receipts](evidence/iteration-0050/runtime-result.json).

**E0051 /0049 — учёт ресурсов software GL smoke, без A/B**

То же Windows/KVM VPS без GPU,4 vCPU/8ГиБ; actual CPU renderer Microsoft GDI Generic/OpenGL1.1,640×480. Сборка E0050, source parent `08343d4acf5a83c37edcd74615cfeed7cc98ca49`, src-tree `0fe962e5eb7495f8727f177ddc42b0a228895658`; точные4 binary hashes/config в [build-summary](evidence/iteration-0049/build-summary.json). Контроль/кандидат отсутствуют: два разных диагностических сценария, по одному запуску, не AB/BA.

| Сценарий | Повторы | CPU, с | Wall, с | Peak working set, байт | Peak pagefile, байт | Функциональный результат |
|---|---:|---:|---:|---:|---:|---|
| Меню → загрузка через UI, deadline240с | 1 | 181.625 | 240.5124725 | 424030208 | 669044736 | Меню/диалог видимы; map loading прерван нашим deadline |
| Прямой `+spmap training`, bound600с | 1 | 374.953125 | 398.1606315 | 640393216 | 876916736 | Реальная3D и изменяющийся output; остановлен нами после проверки |

CPU — GetProcessTimes user+kernel прямого game process. Wall — весь owned процесс до wait; память — его peak counters. Все числа включают startup/loading, GAME и CPU renderer, поэтому не являются CPU-временем GAME, стоимостью актёра, FPS benchmark или приростом производительности. Ручная помощь и различная длительность дополнительно исключают сравнение строк. Вытеснение гипервизором не измерено. Изменение производительности не установлено. [Отчёты и команды](evidence/iteration-0049/README.md).

## Итерация 0001 — исходная компонентная серия

Дата 2 декабря 2026 года. VPS Windows Server 2025, KVM, 4 логических CPU, 8 ГиБ RAM. Гостевая модель процессора сообщает Common KVM processor. Host CPU, частота и вытеснение гипервизором не определены. Python 3.15.2 x64 управляет MSVC 14.52.37025 x86, Windows SDK 10.0.26100.0.

Производственные исходники соответствуют `be32540c857f6b099eade25f843065263eb19c6b`. Изменения `src` отсутствуют. Исходный SHA, SHA256 driver, tracked diff, непосредственных C-исходников и бинарников записаны в отчёте. Для будущего кандидата новые untracked production headers должны войти в фиксируемый snapshot или получить отдельный хеш до начала серии.

GSC control и stack — два существующих исполнителя одной исходной версии. Кандидат новой оптимизации в этой итерации не вводился. Порядок четырёх пар — control/stack, stack/control, control/stack, stack/control. Остальные компоненты повторены по четыре раза. Всего 28 выполнений после завершения всех компиляций. Во время серии собственные тяжёлые сборки не выполнялись.

| Компонент | Повторы | Медиана CPU, мс | Медиана wall, мс | Максимальный peak working set, МиБ |
|---|---:|---:|---:|---:|
| gsc-compare / control | 4 | 179.688 | 191.956 | 7.113 |
| gsc-compare / stack | 4 | 54.688 | 59.793 | 5.555 |
| gsc-value | 4 | 23.438 | 35.567 | 5.594 |
| gsc-storage | 4 | 15.625 | 28.868 | 5.297 |
| gsc-frame | 4 | 23.438 | 34.830 | 8.426 |
| xanim-clock | 4 | 78.125 | 90.553 | 5.633 |
| xanim-pose | 4 | 54.688 | 58.450 | 5.473 |

CPU — сумма user и kernel из GetProcessTimes прямого тестового процесса. Wall — интервал от создания процесса до wait. Включены инициализация теста и все его проверки. Peak working set относится к тому же процессу. Короткие CPU-выборки квантуются, поэтому для сравнения небольшого изменения нагрузку потребуется укрупнить. Compile CPU в JSON относится только к cl.exe и исключает его дочерние compiler/linker процессы. Полная CPU-стоимость сборки не измерена.

Все 28 выполнений завершились с кодом 0. Это исходная серия для стенда. Её значения не устанавливают ускорение новой ревизии, стоимость полного GAME тика или численное соответствие оригиналу.

## Воспроизведение

Из корня рабочей копии в MSVC x86 developer environment выполнить следующую команду с новым каталогом и новым именем отчёта.

```powershell
python tools/tests/run_native_game_runtime.py --build-dir build/native-game-runtime/iteration-0001-repeat --output build/native-game-runtime/iteration-0001-repeat/report.json --rounds 4
```

При запуске из обычного PowerShell можно использовать существующий импорт окружения сборщика.

```powershell
. ./tools/build_windows.ps1
Initialize-MsvcEnvironment
python tools/tests/run_native_game_runtime.py --build-dir build/native-game-runtime/iteration-0001-repeat --rounds 4
```

Метаданные Git читаются с восстановлением пустых injected config values в локальной копии env subprocess. Это компенсирует их потерю при импорте vcvars через PowerShell.

## Артефакты и границы

- [Выборки, команды, параметры компиляции и хеши компонентов](evidence/iteration-0001/components.json)
- [Архив stdout и stderr каждого шага](evidence/iteration-0001/component-logs.json)
- [Сборка четырёх модулей, SHA256 и конфигурация](evidence/iteration-0001/build-manifest.json)
- [Взаимное исключение и восстановление mutex](evidence/iteration-0001/lock-check.json)

Пути stdout/stderr в исходном отчёте отражают рабочую копию VPS. Публичный архив текстов сохраняется в component-logs.json. Поля с encoding=base64 сохраняют исходные байты вывода компилятора, когда UTF-8 неприменим.

Для полной baseline-сборки выполнялась команда `powershell.exe -NoProfile -ExecutionPolicy Bypass -File tools/build_windows.ps1 -Output build/native-game-runtime/iteration-0001/windows-x86`. Успешно собраны WolfSP.exe, qagamex86.dll, cgamex86.dll и uix86.dll. Сборка находится в локальном build-каталоге. Производственных изменений, требующих промежуточного релиза, в итерации нет. Коммерческие ресурсы не публиковались. Игровое прохождение и полный dedicated campaign не выполнялись.


## Итерация 0002 — float query и отклонённое обнуление snapshot

Производственный контроль соответствует `8c2ea859ea9e81c3e2bc09ca3ba0355c13fcd454`. Окружение VPS и MSVC x86 соответствует итерации 0001. Replay использует действительные layouts, float query, census, lease/entity helpers и VectorLengthSquared. VM/Session identity, завершённые player receipts, map/spawner services и course ownership задаются host fixtures. Состояния синтетические и воспроизводимые. Компонентный workload охватывает горячие запросы к неизменному валидному состоянию.

Контроль полностью обнуляет frame 30 864 байта. Кандидат пропускает 7 520 байт трёх массивов и обнуляет остальные 23 344 байта, сохраняя размер allocation и защитные проверки. Выполнены 8 чередующихся пар A/B и B/A для каждого количества записей, 20 000 запросов на child, всего 48 процессов и 960 000 запросов. Все компиляции завершены до временной серии. В timing-бинарниках выключены счётчики наблюдения и poison. Функциональные проверки отдельно используют poison 0xA5.

| Активные sentient | Медиана CPU контроля, с | Медиана CPU кандидата, с | Медиана попарного изменения CPU | Медиана wall контроля, с | Медиана wall кандидата, с |
|---|---:|---:|---:|---:|---:|
| 1 | 0.671875 | 0.695312 | +3.544% | 0.704654 | 0.717383 |
| 32 | 1.179688 | 1.203125 | +1.361% | 1.229471 | 1.219350 |
| 36 | 1.250000 | 1.234375 | -0.617% | 1.290739 | 1.305151 |

В каждой строке по восемь пар. Отдельные медианы control/candidate и медиана попарных процентов вычислены по своим выборкам. CPU и wall охватывают весь дочерний процесс, включая однократную подготовку fixture и цикл. Медианный peak working set одинаков и составляет 9 003 008 байт. Уменьшение обнулённых байтов frame составляет 24,365%. Устойчивого общего улучшения CPU по трём нагрузкам нет. Кандидат E0003 отклонён, производственный файл возвращён к принятому контролю. [Выборки и попарные изменения](evidence/iteration-0002/paired.json) · [Сохранённый патч](evidence/iteration-0002/candidate.patch)

На каждой стороне выполнены четыре функциональных прогона по 357 случаев, quiet-бинарники также прошли полный набор. Кандидат прошёл тот же набор под MSVC AddressSanitizer x86. Проверены float bits, порядок callback, реентерабельность, отказы выделения и capture, deletion/reuse/map changes, HOLD для противника без observation owner и активного противника в физическом слоте 35. Dormant slot 35 сохраняет прежний успешный результат. Оба исторических теста ownership clock и GAME frame work прошли. UBSan в этом окружении не запускался. [Контроль](evidence/iteration-0002/components-control-verified.json) · [Кандидат](evidence/iteration-0002/components-candidate.json) · [ASan](evidence/iteration-0002/asan.json) · [Исторические регрессии](evidence/iteration-0002/historical-regressions.json)

В отдельной count-серии один ENEMY query выполняет 1 allocation, 1 free, три явных memcpy на 7 520 байт и 6 Game fences. Struct assignments actor/entity добавляют 16 504 байта snapshot. В счётчики memcpy/memset входят явные операции float-query include. Внутренние операции census и другие callees в эти счётчики памяти не входят. Exact requested bytes обозначают длины запрошенных сравнений. Отказы могут прекращать сравнение раньше. [Счётчики трёх методов](evidence/iteration-0002/query-counts.json)

До принятого STATE сохранены hashes исходных файлов, generated includes и фактических compiler dependencies внутри рабочей копии. Внешние SDK headers идентифицируются версией SDK из конфигурации. Первоначальные source manifests различают контроль и опытный файл. После отклонения текущий production source соответствует контролю, generated candidate fragment и его hash сохранены в локальном build. [Входы компиляции и бинарные хеши](evidence/iteration-0002/input-manifest.json) · [Полные журналы](evidence/iteration-0002/component-logs.json)

Для воспроизведения в MSVC x86 environment собрать контроль и кандидат в разные новые каталоги. Для кандидата применить сохранённый патч к контролю только в собственной экспериментальной рабочей копии.

```powershell
python tools/tests/run_actor_float_query_test.py --build-dir build/float-control
python tools/tests/run_actor_float_query_test.py --build-dir build/float-control-time --timing
git apply docs/optimization/native-game-runtime/evidence/iteration-0002/candidate.patch
python tools/tests/run_actor_float_query_test.py --build-dir build/float-candidate
python tools/tests/run_actor_float_query_test.py --build-dir build/float-candidate-time --timing
git apply --reverse docs/optimization/native-game-runtime/evidence/iteration-0002/candidate.patch
python tools/tests/benchmark_actor_float_query.py --control build/float-control-time/actor-float-query.exe --candidate build/float-candidate-time/actor-float-query.exe --iterations 20000 --rounds 8 --output-dir build/float-paired
```

Регрессионный driver принимает `--suite actor-float-query`. Его существующие наборы и входные аргументы сохранены. Полная сборка production модулей из итерации 0001 соответствует текущим исходникам `src`, которые после опыта совпадают с принятой базой. Полное исполнение GAME тика и прохождение кампании в итерации 0002 не выполнялись.


## Итерация 0003 — GETEYE и чтение translation из Matrix

Контроль соответствует production из `ca9622eb034d59bb01b851d7ce15d2bf01ce92e8`. Кандидат изменяет только GAME `g_cod1_actor_look_host.inc`. GETEYE вызывает существующий Matrix provider и читает translation, сохраняя прежнюю проверку диапазона всех 16 элементов через integer bits и caller FP state. Standalone replay использует реальные Goal/Look/Eye функции, World adapters, MatrixAngles и DObj matrix math. Matrix services над двухкостной позой, ресурсы ENGINE, выбор часов и внешние authorities заданы fixtures.

После всех компиляций выполнены 8 чередующихся пар A/B и B/A на каждом из трёх маршрутов. На процесс приходится 40 000 запросов, всего 48 процессов и 1 920 000 запросов. Инициализация fixture выполняется один раз перед горячим циклом. В timing выключены observation counters, tracing и malloc poison. Окружение VPS и MSVC x86 соответствует предыдущим сериям.

| Route | Медиана CPU контроля, с | Медиана CPU кандидата, с | Медиана попарного изменения CPU | Медиана wall контроля, с | Медиана wall кандидата, с | CPU лучше/равно/хуже |
|---|---:|---:|---:|---:|---:|---:|
| face | 0.710938 | 0.640625 | -11.249% | 0.746976 | 0.658499 | 6/0/2 |
| turret | 0.632812 | 0.593750 | -5.000% | 0.646006 | 0.605559 | 6/1/1 |
| unmounted | 0.679688 | 0.617188 | -9.015% | 0.693452 | 0.633682 | 6/1/1 |

CPU и wall относятся ко всему тестовому процессу с инициализацией и проверкой. Во всех трёх нагрузках медиана CPU снизилась. Из 24 пар получены 18 улучшений, 2 равенства и 4 ухудшения, вариация VPS сохраняется. Кандидат E0005 принят по компонентным критериям и устранению ненужного вычисления углов. Полная ресурсная цепочка, реальные provider ownership internals, полный GETEYE в живой сцене и полный SV тик этой серией не измеряются. [Выборки](evidence/iteration-0003/paired.json) · [Принятый патч](evidence/iteration-0003/candidate.patch)

Каждый вариант прошёл четыре функциональных раунда по 834 случая, тихие бинарники отдельно прошли тот же набор. Кандидат прошёл 834 случая под MSVC AddressSanitizer x86. Проверены точный callback order, owner/deletion/reuse/reentry, отказы и сохранность output, all16 matrix cells с NaN/Inf/sNaN и границей ±1e6, signed zero, subnormal, zero/sheared basis. Девять FP-cases на трёх маршрутах сохранили CW, MXCSR и exception flags при очищенном invalid sticky bit. [Контроль](evidence/iteration-0003/components-control.json) · [Кандидат](evidence/iteration-0003/components-candidate.json) · [ASan](evidence/iteration-0003/asan.json)

Count-серия сохранила одну allocation 16 504 байта и один free на запрос. Число callback и fences сохранилось — 6/5/6 для face/turret/unmounted. Преобразование углов изменилось с одного на ноль, buffer checks с 27/21/23 на 19/17/19. Это удалённые World adapter проверки owned stack arrays. Защита caller buffers, provider guards и EyeSnapshots остаётся в production path.

Счётчик явных memcpy в Eye include вырос с 16 504 до 16 580 байт, поскольку 16 alias-safe integer reads и копирование translation наблюдаются отдельно, а World/provider copies находятся вне этой группы. По этому счётчику нельзя определить полный физический трафик памяти. Размер allocation сохраняется, небольшие различия process peak working set включают страницы кода и окружение. [Счётчики](evidence/iteration-0003/query-counts.json)

Все четыре production модуля собраны штатным Windows x86 builder. Source subtree, production blob и SHA256, patch hash, конфигурация и бинарные хеши зафиксированы отдельно. Проверка исходного subtree позволяет сопоставить сборку с опубликованным коммитом. [Манифест сборки](evidence/iteration-0003/build-manifest.json) · [Входы компиляции](evidence/iteration-0003/input-manifest.json) · [Полные журналы](evidence/iteration-0003/component-logs.json)

Воспроизводить серию следует в MSVC x86 environment на контрольной production версии и с теми же replay files. Для кандидата применить сохранённый патч в отдельной экспериментальной рабочей копии.

```powershell
git apply --reverse docs/optimization/native-game-runtime/evidence/iteration-0003/candidate.patch
python tools/tests/run_actor_eye_query_test.py --build-dir build/eye-control
python tools/tests/run_actor_eye_query_test.py --build-dir build/eye-control-time --timing
git apply docs/optimization/native-game-runtime/evidence/iteration-0003/candidate.patch
python tools/tests/run_actor_eye_query_test.py --build-dir build/eye-candidate
python tools/tests/run_actor_eye_query_test.py --build-dir build/eye-candidate-time --timing
python tools/tests/benchmark_actor_eye_query.py --control build/eye-control-time/actor-eye-query.exe --candidate build/eye-candidate-time/actor-eye-query.exe --iterations 40000 --rounds 8 --output-dir build/eye-paired
```

При проверке опубликованного кандидата контроль получают обратным применением patch только к его production файлу. Полный Game startup, исходные ресурсы, визуальные маршруты, save/load и переход кампании остаются интеграционными проверками.

## Итерация 0004 — GAME bone provider/cache baseline

Статус PASS по ограниченной компонентной приёмке E0006. Исходная production версия — `32f213b0045bd21b65224c41e13ba5073b856975`, `src` неизменён. Replay исполняет реальные GAME lease/layout structs, `ActorServerBonesFor`, `ActorGroupTagBank/QueryBones`, production bank/nodes/sample/sparse build/world math, синтетические DObj на 55 костей и 84 typed clips. Внешние resource FS, clock selection, provider fences и reentry лежат за границей компонента. Stale lease проверяется actual ActorLeaseValid перед helper. [Границы](evidence/iteration-0004/provider-boundaries.md)

Существующая regression прошла девять suites по четыре раунда, включая `dobj-bone-query`, всего 40 процессов с учётом обоих режимов GSC compare. Суммарный CPU составил 3,859375 с, wall 4,4636698997 с, максимальный peak working set 9981952 байта. Новый компонент добавил четыре прогона по 225 cases, всего десять suites и 44 функциональных процесса. Quiet-сборка и debug MSVC x86 ASan отдельно прошли 225 cases с retained allocations 0. [Existing components](evidence/iteration-0004/existing-components.json) · [Новый компонент](evidence/iteration-0004/provider-components.json) · [ASan](evidence/iteration-0004/asan.json)

Финальный baseline использует один timing-бинарник принятой production версии. Для unmounted, dismount и mounted выполнены warm, cold и dense workload с восемью повторами каждой ячейки. Порядок providers и modes обращается через раунд. Warm содержит 500000 queries на процесс, cold/dense по 8000, всего 72 процесса и 12384000 queries. Observation counters, tracing и poison в timing выключены. [Полные выборки и команды](evidence/iteration-0004/baseline.json)

| Provider | Mode | Медиана CPU процесса, с | Медиана wall процесса, с | CPU мкс/query | Медиана peak working set, байт |
|---|---|---|---|---|---|
| unmounted | warm | 0,9296875 | 0,957386 | 1,859375 | 16637952 |
| unmounted | cold | 0,3046875 | 0,315499 | 38,0859375 | 16637952 |
| unmounted | dense | 0,546875 | 0,561008 | 68,359375 | 16646144 |
| dismount | warm | 0,9765625 | 1,005958 | 1,953125 | 16637952 |
| dismount | cold | 0,5 | 0,515611 | 62,5 | 16637952 |
| dismount | dense | 0,8515625 | 0,886122 | 106,4453125 | 16656384 |
| mounted | warm | 0,921875 | 1,005195 | 1,84375 | 16637952 |
| mounted | cold | 0,5 | 0,514177 | 62,5 | 16637952 |
| mounted | dense | 0,84375 | 0,856720 | 105,46875 | 16658432 |

CPU — user и kernel прямого дочернего процесса, wall включает вытеснение VPS. Инициализация fixture и завершающая проверка входят в оба интервала. Деление на query count сохраняет стоимость инициализации в нормализованном результате. Peak pagefile медианы лежат в пределах 12460032–12480512 байт. Это исходная серия разных workload одной ревизии, приёмка нового production ускорения не выполнялась.

Девять observation-процессов по десять queries используют отдельный counted-бинарник. Warm даёт plans 10, reset/sample/build 1, шесть sampled/built rows и 560 байт group input copies. Cold даёт по десять reset/sample/build, 60 rows и 5600 байт copies. Один binding allocation и live 0 сохраняются. Dense counters group path равны нулю по области инструмента, реальный dense путь выполняет `C1AST14_Sample` и `C1AD14_Build` 55 костей на query. [Счётчики](evidence/iteration-0004/query-counts.json)

Cold mounted/dismount чередует phase[8] group 0, у соответствующих синтетических clips intervals 0. Cache инвалидируется и заново семплирует/строит шесть строк, хотя матрица может остаться численно прежней. Unmounted cold использует animated clip 0 с 25 intervals. Поэтому cold измеряет input-revision invalidation этого набора, оригинальные MG assets и их нагрузка требуют своего replay.

Manifest сохраняет десять записей suite binaries, шесть compiler dependency reports, generated source manifests и retained timing binary hashes. 137 raw logs сохранены отдельно. Производственный src-tree остаётся `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4`, полная сборка и архив итерации 0003 соответствуют этим исходникам. [Manifest](evidence/iteration-0004/input-manifest.json) · [Журналы](evidence/iteration-0004/component-logs.json)

В MSVC x86 environment для воспроизведения использовать новые каталоги.

```powershell
python tools/tests/run_actor_bone_provider_test.py --build-dir build/bone-provider-repeat
python tools/tests/run_actor_bone_provider_test.py --build-dir build/bone-provider-time-repeat --timing
python tools/tests/benchmark_actor_bone_provider.py --binary build/bone-provider-time-repeat/actor-bone-provider.exe --output-dir build/bone-provider-baseline-repeat --warm-iterations 500000 --cold-iterations 8000 --dense-iterations 8000 --rounds 8
```

Следующий опыт E0007 отдельно проверяет warm ready-target обход локального zero-plan через A/B и B/A при прежних input/key/World guards. Полные resource/provider ownership, игровой маршрут и SV тик сохраняют отдельные критерии.

## Итерация 0005 — warm ready-target plan

E0007 REJECTED. Контроль соответствует `de60127dcb7c1b229ff76b33a89dcdac0678175c`, кандидат group query обходил локальный zero-plan для готовой кости после прежних input/key checks через `C1DObjBoneReady` и существующий `C1DObjWorldTag`. Cold path сохранялся. Контроль и кандидат собраны отдельно с production hashes времени компиляции. [Патч](evidence/iteration-0005/candidate.patch) · [Manifest](evidence/iteration-0005/input-manifest.json)

До измерений объявлены критерии приёмки. Все функциональные/ASan/numeric/guard проверки проходят, совокупная медиана CPU изменения 24 warm-пар не выше −2%, минимум 16 warm-пар улучшаются. Медиана отдельного warm provider допускается до +2%, cold provider до +3%. При невыполнении критериев кандидат отклоняется с сохранением patch/evidence и восстановлением собственного production изменения. [Критерии опыта](EXPERIMENTS.md)

Серия завершила восемь чередующихся пар для трёх providers и двух modes, warm по 1000000 queries на процесс, cold по 8000, всего 96 процессов и 48384000 queries. `compare_actor_bone_provider.py` проверяет receipts каждой пары по iterations/provider/mode и translation checksum. Dense path использован функционально. Компиляторы завершены до временной серии. [Все выборки](evidence/iteration-0005/paired.json)

До временной серии контроль прошёл четыре раунда нового fixture по 384 cases, кандидат — все десять suites по четыре раунда, суммарно 48 центральных функциональных процессов. Отдельно quiet control/candidate и candidate ASan прошли 384 cases с retained allocations 0. FP assertions охватывают CW/MXCSR и exception flags. Полный 55-bone numeric oracle применяется функционально, временные пары проверяют workload receipts и translation checksum. Performance-процессы выполняются после завершения тяжёлых компиляций.

| Provider/mode | CPU control, медиана с | CPU candidate, медиана с | Медиана попарного CPU изменения | Wall control, медиана с | Wall candidate, медиана с |
|---|---|---|---|---|---|
| unmounted/warm | 1,8203125 | 1,78125 | −2,6011994% | 1,856506 | 1,797956 |
| unmounted/cold | 0,28125 | 0,2890625 | +5,55555556% | 0,298590 | 0,300782 |
| dismount/warm | 1,8203125 | 1,7890625 | −0,8510168% | 1,849039 | 1,826714 |
| dismount/cold | 0,4609375 | 0,453125 | −0,111234705% | 0,487373 | 0,478767 |
| mounted/warm | 1,796875 | 1,7578125 | −3,4785239% | 1,847834 | 1,784866 |
| mounted/cold | 0,4609375 | 0,453125 | 0% | 0,478921 | 0,465049 |

Медианы process peak working set лежат в пределах 16631808–16633856 байт, peak pagefile 12455936–12464128 байт. CPU и wall включают инициализацию и проверку процесса. Проценты вычислены попарно, поэтому их медианы отличаются от отношения абсолютных медиан. Полный x87 stack oracle не выполнялся, FP assertions охватывают указанные выше control/status области.

Совокупная warm-медиана −2,621336996% проходит порог −2%, однако победы/равенства/проигрыши 14/2/8 не достигают объявленных 16 побед. Unmounted cold даёт +5,55555556% при попарном delta 15,625 мс, одном кванте CPU counter на процессе около 0,28 с. Подтверждённая регрессия этим результатом не установлена, требуемые доказательства приёмки отсутствуют. Кандидат REJECTED, выборочная повторная серия для поиска более удобного результата не проводилась.

Численные и guard проверки, расширенный fixture и gated comparison tool приняты. Count-серии control/candidate сохранены отдельно. Область synthetic clips и внешних authorities соответствует E0006, полный GETEYE и SV тик этим опытом не измеряются. [Контроль](evidence/iteration-0005/components-control.json) · [Кандидат](evidence/iteration-0005/components-candidate.json) · [Quiet/ASan](evidence/iteration-0005/standalone-checks.json) · [Count control](evidence/iteration-0005/counts-control.json) · [Count candidate](evidence/iteration-0005/counts-candidate.json) · [Raw logs](evidence/iteration-0005/component-logs.json)

Машинное решение сохраняет предварительные критерии и фактические gates. Production hunk восстановлен, полная сборка итерации 0003 соответствует принятому src-tree. Manifest связывает контроль и кандидат с compile-time production hashes, восемью dependency records, 11 suite binary entries и timing binary hashes. 179 raw logs сохранены. [Решение](evidence/iteration-0005/decision.json) · [Manifest](evidence/iteration-0005/input-manifest.json)

Хеш изменённого group include в compiler dependencies взят из source manifest соответствующей compile generation отдельно для control и candidate. Восстановленный текущий файл не подменяет исходную версию кандидата. Остальные frozen dependencies и сохранённые generated files идентифицированы своими хешами, точный способ записан в `hashing_method` manifest.

18 count-процессов подтвердили warm plans 10/1 для control/candidate, остальные work/copy/allocation counters совпали. Восстановление проверено пустым production diff и совпадением девяти контрольных source hashes с текущими файлами. [Restored state](evidence/iteration-0005/restored-state.json)

Для воспроизведения использовать принятое состояние production и сохранённый отклонённый patch в отдельной экспериментальной копии, с текущим расширенным fixture.

```powershell
python tools/tests/run_actor_bone_provider_test.py --build-dir build/bone-control-time --timing
git apply docs/optimization/native-game-runtime/evidence/iteration-0005/candidate.patch
python tools/tests/run_actor_bone_provider_test.py --build-dir build/bone-candidate-time --timing
git apply --reverse docs/optimization/native-game-runtime/evidence/iteration-0005/candidate.patch
python tools/tests/compare_actor_bone_provider.py --control build/bone-control-time/actor-bone-provider.exe --candidate build/bone-candidate-time/actor-bone-provider.exe --output-dir build/bone-plan-paired --warm-iterations 1000000 --cold-iterations 8000 --rounds 8
```

## Итерация 0006 — FACE Current/Fence ownership baseline

E0008 PASS по ограниченной baseline-приёмке на production версии `f8bd0f5dad02f1305eebc2e66f09c96a1e8b653e`. Конечный fixture исполняет фактические Current/Fence/ActorGenericReadOwnerCurrent, GoalBuffers/Lease и реальные GAME types. Readiness, clock selector и external current services контролируются preconditions. Полная FS/resource, GSC VM и matrix-provider цепочка остаётся отдельной границей. [Карта](evidence/iteration-0006/face-owner-boundaries.md)

Четыре канонических раунда по 168 cases, quiet и MSVC x86 ASan прошли 168 cases с retained allocations 0. 34 post-callback mutations выполнены после первого успешного Current и подтвердили Fence 0 при одном callback. С существующей regression получены 11 suites и 48 центральных функциональных процессов. [Компонент](evidence/iteration-0006/face-components.json) · [Quiet/ASan](evidence/iteration-0006/standalone-checks.json)

Существующие десять suites завершили 44 функциональных процесса PASS. Driver `benchmark_actor_face_owner.py` проверяет receipts по N, mode, actors, accepted и checksum. Отрицательная protocol-проверка подала настоящий x86 бинарник с exit 0 без FACE receipt, driver вернул exit 1 и сохранил failed report, как требовалось. [Existing components](evidence/iteration-0006/existing-components.json) · [Protocol check](evidence/iteration-0006/protocol-failure-check.json)

Timing preconditions задают `scripted=1`, `generic.used=1`, `sourcePose=0`, `jumper=0`. Производственный ActorFaceTagPrivate включён через узкий ENGINE storage leaf, остальные ENGINE private subtrees остаются fixtures. При 1/32 actors контексты выбираются последовательно, вызов проходит через volatile function pointer. CPU включает dispatch, выбор контекста и инициализацию. Счётчик requested comparison spans описывает длины запрошенных сравнений, чтение обоих буферов и ранний отказ имеют собственную фактическую стоимость, суммарный физический трафик либо копирование этим счётчиком не определяется.

Baseline завершил восемь повторов каждого current/fence workload при 1/32 actors, по 500000 queries на процесс. Всего 32 процесса и 16000000 queries. Mode и порядок actor working sets обращаются через раунд. Общее число queries одинаково при 1 и 32 actors, меняется working set последовательных контекстов. Все receipts подтвердили accepted N и стабильный checksum. [Полные выборки](evidence/iteration-0006/baseline.json)

| Actors | Mode | Медиана CPU процесса, с | Медиана wall процесса, с | CPU мкс/query | Медиана peak working set, байт |
|---|---|---|---|---|---|
| 1 | current | 0,5546875 | 0,573507 | 1,109375 | 9158656 |
| 1 | fence | 1,1171875 | 1,133937 | 2,234375 | 9158656 |
| 32 | current | 0,84375 | 0,864651 | 1,6875 | 13627392 |
| 32 | fence | 1,40625 | 1,430666 | 2,8125 | 13631488 |

CPU — user и kernel прямого дочернего процесса, wall включает scheduling VPS. Инициализация, выбор контекста, indirect dispatch и завершающая проверка входят в интервал и нормализацию на query. Медианы peak pagefile лежат в пределах 10387456–10391552 байт. Это исходная серия одной реализации с отмеченными preconditions. Оригинальная GAME и полный активный тик не сопоставлялись.

Размеры x86 fixture — actor 13376, entity 3128, generic 184, call 19736, resource 64344, notify 58208 байт, AVX2 flag 1. Четыре counted-процесса по десять queries прошли invariants. На Current приходятся два GoalBuffers, один Lease, один generic-header comparison span 184, actor span 13376 и entity span 3128 байт. Шесть storage-service calls содержат четыре zero-size, фактически ActorFaceTagPrivate выполняет два обхода. Fence удваивает Current и spans, добавляя один external current. Нормальные traces `VG` и `FVGCVG`. [Счётчики](evidence/iteration-0006/counts.json)

Статическая и runtime приёмка ограничены указанными функциями. Реальные broad storage scans, XAnim Acquire/reimport/ClosureView, полные FS/resources/GSC VM и matrix-provider chain сохраняют отдельные границы. Следующий finite scope — actual `G_Cod1EntityStorageProtected` wrapper и `ActorControllerPrivate` с полной fixed-capacity/NamesPrivate обработкой, при контролируемых остальных nested leaves.

Manifest сохраняет семь dependency records, 11 suite binary entries и timing binary hashes. 100 raw logs сохранены отдельно. Production diff пустой, src-tree `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4` соответствует прежней полной сборке и архиву итерации 0003. [Manifest](evidence/iteration-0006/input-manifest.json) · [Raw logs](evidence/iteration-0006/component-logs.json)

В MSVC x86 environment для воспроизведения использовать новые каталоги.

```powershell
python tools/tests/run_actor_face_owner_test.py --build-dir build/face-owner-repeat
python tools/tests/run_actor_face_owner_test.py --build-dir build/face-owner-time-repeat --timing
python tools/tests/benchmark_actor_face_owner.py --binary build/face-owner-time-repeat/actor-face-owner.exe --output-dir build/face-owner-baseline-repeat --iterations 500000 --rounds 8 --actors 1 --actors 32
```

## Итерация 0007 — StorageProtected/ControllerPrivate baseline

E0009 PASS по ограниченной baseline-приёмке на версии `7e5fa254e92968ddcc2039cd4b213be454cddb7d`. Исполняются фактический StorageProtected wrapper, ControllerPrivate и GenericNamesPrivate с full capacity 2078 и реальными types. Остальные nested leaves, включая AnimationPrivate, контролируются. Полные storage/resource chain и GAME лежат за текущим scope. [Карта](evidence/iteration-0007/controller-storage-boundaries.md)

Канонические четыре раунда по 195 cases, quiet и MSVC x86 ASan прошли. С прежней regression получены 12 suites и 52 центральных функциональных процесса. Actual scripted_resources prefix включён до FaceFrame. Размеры operation/expected/faceFrame/generic/nodes/names/notify составляют 68384/84720/66304/184/66496/141304/58208 байт. [Компонент](evidence/iteration-0007/storage-components.json) · [Quiet/ASan](evidence/iteration-0007/standalone-checks.json)

Финальная серия использует 32000000 запросов классификации адреса на процесс и восемь повторов каждого empty/occupied × wrapper/controller workload. Всего 32 процесса и 1024000000 queries. Количество запросов увеличено перед финальной серией для уменьшения относительного влияния CPU quantization. Timing counters/poison выключены, компиляции завершены до замера. [Выборки и команды](evidence/iteration-0007/baseline.json)

| State | Mode | Медиана CPU процесса, с | Медиана wall процесса, с | CPU нс/query | Медиана peak working set, байт |
|---|---|---|---|---|---|
| empty | wrapper | 2,546875 | 2,6326584 | 79,58984375 | 5054464 |
| empty | controller | 0,796875 | 0,82515845 | 24,90234375 | 5056512 |
| occupied | wrapper | 2,8125 | 2,94153485 | 87,890625 | 5435392 |
| occupied | controller | 1,2265625 | 1,270173 | 38,330078125 | 5431296 |

CPU и wall относятся ко всему процессу, включая инициализацию и проверку. Wall включает scheduling VPS, CPU counter имеет конечный шаг. Нормализация на query сохраняет эти составляющие. Медианы peak pagefile лежат в пределах 5316608–5320704 байт. Это исходная серия одной реализации, ns/query не определяет ускорение GAME либо стоимость полного тика.

Четыре counted-процесса по десять queries прошли invariants. Included production overlap calls на direct query — 12/15 для empty/occupied, wrapper добавляет десять и даёт 22/25. Direct Animation leaf вызывается один раз, wrapper использует 22 controlled leaf calls. NamesPrivate — 0/1, full capacity 2078, включая tail при nameCount 0, защищена. Full-production source counts 13/16 включают дополнительный animation overlap, заменённый leaf. [Счётчики](evidence/iteration-0007/counts.json)

Эти counters учитывают address-range predicates. Logical range-extent sum 449804 описывает длины адресных диапазонов, физическое чтение payload и копирование этим числом не устанавливаются. Expected может заимствовать опубликованное дерево, stage/payload изменяемы. Predicate не вызывает callbacks, Scope/Current authority и lifetimes сохраняют отдельные обязанности.

Финальный driver прошёл отрицательный protocol check с ожидаемым отказом и сохранённым failed report. CLI и child согласованы по реальному максимуму 100000000 queries. Manifest содержит восемь dependency records, 12 binary entries и timing linkage, сохранены 105 raw logs. Production diff пустой, src-tree соответствует сборке и архиву итерации 0003. [Protocol](evidence/iteration-0007/protocol-failure-check.json) · [Manifest](evidence/iteration-0007/input-manifest.json) · [Logs](evidence/iteration-0007/component-logs.json)

В MSVC x86 environment для воспроизведения использовать новые каталоги.

```powershell
python tools/tests/run_actor_controller_storage_test.py --build-dir build/controller-storage-repeat
python tools/tests/run_actor_controller_storage_test.py --build-dir build/controller-storage-time-repeat --timing
python tools/tests/benchmark_actor_controller_storage.py --binary build/controller-storage-time-repeat/actor-controller-storage.exe --output-dir build/controller-storage-baseline-repeat --iterations 32000000 --rounds 8
```

Следующий scope — actual TurretStoragePrivate→GenericPrivate→clip/resource ranges, packed/split banks и empty/occupied owners. Прочие leaves остаются явно контролируемыми, полная private chain требует отдельного подтверждения.

## Итерация 0008 — Turret/Generic/clip/bank range baseline

E0010 PASS по ограниченной baseline-приёмке на версии `e10b5ddadec62f9032147d2c0c6bf6a39eec1bc9`. Включены actual Turret/Generic/XAnim/Names/Clip predicates, реальные layouts, DecodePair/packing, выбранный reset и sealed Create test. Fixture содержит 42 Generic и 44 Turret pairs синтетических one-bone clips, actor capacity 32, clone pool 2, вручную подготовленные sparse arrays capacity 3. Остальные Init/partial body leaves контролируются. [Карта](evidence/iteration-0008/resource-storage-boundaries.md)

Четыре канонических раунда по 1595 cases, quiet и MSVC x86 ASan прошли. С существующей regression выполнены 13 suites и 56 центральных функциональных процессов. Все три финальных варианта пересобраны после последней коррекции комментария split reset. Preliminary diagnostics остаются локальными либо явно отмеченной диагностикой измерителя. [Компонент](evidence/iteration-0008/resource-components.json) · [Quiet/ASan](evidence/iteration-0008/standalone-checks.json)

Первоначальный строгий driver остановил замер при allocator-dependent смене Turret extent membership Generic-hole probe. Его driver/report сохранены как диагностика. Финальный driver группирует результаты по actors/scenario/generic_extent_contains_input/turret_extent_contains_input, проверяет остальные receipt invariants и не объединяет geometry strata. Это коррекция benchmark по наблюдённой геометрии, новая production гипотеза не вводилась. [Остановленный замер](evidence/iteration-0008/geometry-drift-report.json) · [Его driver](evidence/iteration-0008/geometry-drift-driver.py)

Финальные 80 процессов выполнили по 500000 queries, всего 40000000 запросов классификации. Timing flags native_anim_enabled 1, clone_pool_entries 2, sealed false, input_bytes 1. Packed timing использует individual packed allocations. Sealed whole-bank Create/reset проверен функционально. В этой серии десять итоговых strata имели по восемь samples, g0-t0 для outside/empty и g1-t0 для holes. Наблюдавшийся в остановленной серии g1-t1 в эти медианы не включён. [Все strata и команды](evidence/iteration-0008/baseline.json)

| Actors | Scenario | Geometry | n | CPU мкс/query | Wall мкс/query | Медиана peak working set, байт |
|---|---|---|---|---|---|---|
| 1 | empty | g0-t0 | 8 | 0,9375 | 0,959257 | 5376000 |
| 1 | packed-outside | g0-t0 | 8 | 0,359375 | 0,370052 | 17049600 |
| 1 | packed-hole | g1-t0 | 8 | 0,796875 | 0,845827 | 17047552 |
| 1 | split-outside | g0-t0 | 8 | 0,375 | 0,377990 | 17031168 |
| 1 | split-hole | g1-t0 | 8 | 1,46875 | 1,486786 | 17031168 |
| 32 | empty | g0-t0 | 8 | 1,34375 | 1,364813 | 10735616 |
| 32 | packed-outside | g0-t0 | 8 | 0,671875 | 0,729252 | 22409216 |
| 32 | packed-hole | g1-t0 | 8 | 1 | 1,046033 | 22411264 |
| 32 | split-outside | g0-t0 | 8 | 0,6875 | 0,705693 | 22370304 |
| 32 | split-hole | g1-t0 | 8 | 1,84375 | 1,926784 | 22370304 |

CPU user/kernel и wall охватывают весь процесс с инициализацией и проверкой. Нормализация на query сохраняет эти составляющие. Working set отражает конфигурацию fixture. Это разные workloads одной реализации, ускорение новой GAME ревизии и полный SV тик здесь не измерялись.

Counted 80 процессов N 10 валидированы по receipts и geometry strata. На query приходятся 32 XAnim и 32 Names checks. Source formulas для empty описывают только roots 42/44, packed clips используют два ranges на pair, split — шесть на pair для one-bone fixture. Эти counters характеризуют guards и range extents, физические payload reads либо copies ими не устанавливаются. [Счётчики](evidence/iteration-0008/counts.json)

### Оригинальные ресурсы

В `C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main` доступны 16 PK3. Existing original-resource Training witness на tick 25000, owners 199/228, TAG_EYE 77 подтвердил 9 cold rows, 0 repeat rows, 104/104 model rows и recorded world matrix побитово. Три GAME group providers проверили 8 poses × 104 bones на 84 stock clips, quaternions/matrices/world tags совпали побитово. Fire-only phase изменил 103 матрицы при прежних generic weights, фазы сохраняют самостоятельную наблюдаемость. Дополнительный original-group MSVC x86 ASan PASS. Две original functional проверки и original ASan учтены отдельно от 56 центральных процессов. [Команды, имена, результаты и хеши](evidence/iteration-0008/original-resources.json)

Извлечённые коммерческие `.model/.parts/.clip` файлы остаются только в ignored build. Публикуются метаданные и результаты. Original-resource validation не исполняет полный campaign startup/player lifecycle, GSC VM либо полный GAME тик.

Witness receipt содержит восемь model/xmodelparts записей, фактически извлечённых и проверенных SHA этим тестом. 84 group clips имеют отдельные текущие archive/hash metadata и decode validation.

Manifest содержит 12 dependency records, 13 suite binary entries и три original-test binaries. 276 raw logs сохранены. Production diff пустой, существующая полная сборка и архив итерации 0003 соответствуют src-tree. [Manifest](evidence/iteration-0008/input-manifest.json) · [Logs](evidence/iteration-0008/component-logs.json)

В MSVC x86 environment для синтетической серии использовать новые каталоги, точные original-resource команды сохранены в `original-resources.json`.

```powershell
python tools/tests/run_actor_resource_storage_test.py --build-dir build/resource-storage-repeat
python tools/tests/run_actor_resource_storage_test.py --build-dir build/resource-storage-time-repeat --timing
python tools/tests/benchmark_actor_resource_storage.py --binary build/resource-storage-time-repeat/actor-resource-storage.exe --output-dir build/resource-storage-baseline-repeat --iterations 500000 --rounds 8
```

Следующий приоритет — существующие real-resource GAME probes P0/NGR-0004. Asset dependency разрешена, campaign startup/player lifecycle сохраняет отдельную приёмку.

## Итерация 0009 — Existing real-resource GRAPH invocation

E0011 PASS_BOUNDED_GRAPH на версии `0d9776522aef0bc9b3c65344792e0e3ed02aef1c`. Исполнены настоящие ENGINE/GAME из принятой MSVC x86 сборки src-tree `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4`, isolated runtime profile и оригинальные Steam Main ресурсы. Production diff пустой, control/candidate и измерение ускорения отсутствуют. [Graph receipt](evidence/iteration-0009/graph-probe.json) · [Manifest](evidence/iteration-0009/input-manifest.json)

Окончательный `graph-accepted` имеет receipt 1, nodes 199, links 2234, BeginRefs 20 и pre-continue target_status 2. Continue отказал в maps/_load на строке 51, Session не started, post-continue check отсутствует, frame-smoothing receipt `opened=0`. ENGINE startup штатно включает 3+1 settling GAME_RUN_FRAME, отсутствие любых frame calls этим receipt не устанавливается. Exit 0 и explicit completion marker подтверждают завершённость console command stream, успешный campaign start ими не устанавливается. [Logs](evidence/iteration-0009/engine-logs.json)

| Окончательный процесс | CPU с | Wall с | Peak working set байт | Peak pagefile байт | Исход |
|---|---|---|---|---|---|
| graph-accepted | 76,46875 | 78,2119586 | 434081792 | 593272832 | exit 0, GRAPH_PUBLISHED_CONTINUATION_REFUSED |
| watchdog, timeout 1 с | 0,96875 | 1,0295424 | 66396160 | 305188864 | child kill/reap, exit 1, WATCHDOG_TERMINATED |

GetProcessTimes разделяет user/kernel CPU, accepted graph содержит 75/1,46875 с. Эти суммы включают resource loading, early program, constructors, graph preparation, failed continuation и shutdown. Они не определяют активный GAME тик, per-actor стоимость, FPS или performance-выигрыш. `graph-first` и `graph-final` сохранены как exploratory процессы с другими версиями runner, их времена с окончательным запуском не объединяются.

Семь protocol cases PASS проверяют receipt classification при exit0-only, gate refusal, незавершённых командах, nonzero process, watchdog, точном continuation refusal и неподтверждённом continuation. Реальный watchdog отдельно подтвердил termination/reap собственного child. Приёмка E0011 ограничена ранним graph publication, full campaign и полный tick остаются BLOCKED отдельной lifecycle границей, pose route — отсутствующим r236 script. [Protocol](evidence/iteration-0009/protocol-checks.json) · [Статическая карта](evidence/iteration-0009/headless-probe-boundaries.md)

Точные команды, profile/config text, binary/config/runner hashes и 16 PK3 SHA-256 с четырьмя selected-entry hashes сохранены в manifest и receipt. Коммерческие resource bytes не публикуются. Следующий шаг P6/NGR-0604 подключает уже принятые original-resource witness/group suites к central driver через явный `--main`, с изолированными outputs, exact hashes/logs и полным report либо явным missing-assets refusal. После автоматизации существующих проверок продолжить NGR-0104 outer native owner/provider chain.

## Итерация 0010 — Original-resource suites в central driver

E0012 ACCEPTED_INTEGRATION на версии `ad2b52c11b9af227a3e5efd0517ae11d27f92065`, принятая production src-tree `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4`. NGR-0604 включил existing witness/group suites через явный `--main`, с private temporary data, retained commands/EXE/dependency/resource hashes и logs. Schema 2 различает default 13 и resource 15 suites. Новый performance-кандидат отсутствует. [Принятая граница](evidence/iteration-0010/resource-regression-boundaries.md)

Измеряемая область — прямой функциональный child после extraction/compile, отдельные CPU user/kernel, wall, peak working set/pagefile. Setup внутри C входит в child. Extraction/compile и стоимость временной подготовки в эту область не входят. Короткие functional runs не задают полный активный SV тик, performance baseline кандидата или сравнение ревизий.

| Проверка | Suites | Раунды | Positive native runs | Результат |
|---|---|---|---|---|
| Central с Main | 15 | 4 | 64 | PASS |
| Прежний default без assets | 13 | 1 | 14 | PASS |
| Resource suites под Python -O | 2 | 1 | 2 | PASS |

Итого 80 positive native runs, два preparation `--names` отдельно. Exact witness/provider markers и прежние bitwise/phase checks прошли. Восемь negative checks PASS включают actual synthetic-only exit0 без witness marker, corrupt-resource SHA refusal под `-O` и отсутствующий compiler dependency manifest. Шесть private directories фактически удалены, retained logs и metadata сохранены. [CPU/wall/memory каждого resource child и итог](evidence/iteration-0010/validation-summary.json) · [Protocol](evidence/iteration-0010/protocol-checks.json)

Provenance содержит 32 compiled binary records, 20 emitted dependency manifests, шесть resource, 26 generator manifests и 126 raw log pairs. Обязательный read-only verifier проверяет compiler provenance отдельно от functional status. Шесть resource builds прошли strict Source/Includes/hash linkage. Missing-dependency negative подтверждает, что central passed не заменяет publication gate. [Dependency checks](evidence/iteration-0010/resource-dependency-checks.json) · [Manifest](evidence/iteration-0010/input-manifest.json) · [Логи](evidence/iteration-0010/component-logs.json)

Повтор интеграционной проверки и отдельного provenance gate выполняется следующими командами из корня репозитория. Подлинные resource bytes остаются во временном private cwd.

```powershell
python tools/tests/run_native_game_runtime.py --main "C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main" --rounds 4 --build-dir build/native-game-runtime/resource-repeat --output build/native-game-runtime/resource-repeat/report.json
python tools/tests/verify_native_game_resource_manifest.py build/native-game-runtime/resource-repeat/report.json
```

Production diff пустой, полная GAME сборка src-tree 71dd23 переиспользована. Новый ASan не запускали, original ASan E0010 остаётся отдельным результатом. Следующий P1 scope — actual ActorFaceTagRead/Resource под Current/Fence с original Foley inputs и FS mutation/unwind, затем отдельный counted/quiet baseline. [Следующий план](evidence/iteration-0010/next-face-resource-replay.md)

## Итерация 0011 — FACE resource-entry replay

E0013 ACCEPTED_BASELINE на версии `0398466138b0784ed67fa76796e18c5729fd821a`, принятая production src-tree `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4`. Конечный scope — actual ActorFaceTagRead/Resource, Current/Fence и C1AD14_Create/cache/staging/free на original Foley composition. FS callbacks контролируются, actual resource bytes и retained hashes сохраняют принятый вход. Readiness/clock/Session и прочие невыполненные leaves явно fixtures. [Граница](evidence/iteration-0011/face-resource-boundaries.md)

468 cases прошли в четырёх canonical процессах, одном quiet и одном x86 ASan с пустым stderr. Canonical/ASan accounting даёт 4989 allocations/frees, final live 0. Прежние 15 central suites дали 16 functional runs. [Компонент](evidence/iteration-0011/resource-components.json) · [Central](evidence/iteration-0011/existing-components.json)

Финальная quiet серия содержит 32 процесса, восемь повторов четырёх cells, warm N 200000 и cold N 400, всего 3206400 queries. Минимальный process CPU 1,4375 с. Отдельно сохранены четыре calibration процесса с warm 200000/cold 2000 и четыре counted процесса N 10. Измерения относятся к 2 декабря UTC, итоговое состояние — к 3 декабря местного времени. [Baseline](evidence/iteration-0011/baseline.json) · [Calibration](evidence/iteration-0011/calibration.json)

| Режим | Owners | CPU мкс/operation | Wall мкс/operation | Peak working set байт |
|---|---|---|---|---|
| warm | 1 | 9,1015625 | 9,37870625 | 9666560 |
| warm | 32 | 7,734375 | 7,7782495 | 14139392 |
| cold | 1 | 3847,65625 | 3926,58012497 | 9736192 |
| cold | 32 | 3945,3125 | 4010,27 | 14209024 |

CPU/wall охватывают fixture full-call template copy, stdio FS, actual resource/reset/fences, warm prefill и final cache Reset в whole-child measurement. Все owners используют одну composition/cache. Это не full Matrix/sampler/tick, не evidence linear scaling и не control/candidate performance-опыт. Quiet hot loop не включает observation writes и poison, counted процессы с final baseline не смешиваются.

При N 10 warm даёт allocations/frees 10/10, 197360 allocated bytes, FS/Create 0, current callbacks 20. Cold даёт allocations/frees 160/153, 6208170 allocated bytes, по 80 open/read/close, Create 10 и current callbacks 270. Последний cache удерживает семь allocations до final Reset вне observation window. Benchmark allocation tracking выключен, tracked_live 0 из этого receipt не заменяет canonical/ASan leak proof. Layout actual call 19736, cache entry 64344, models 4, bones 104, tag 77. [Counts](evidence/iteration-0011/counts.json)

Driver отказал actual wrong x86 EXE с exit0 без benchmark receipt, сохранил partial failed report и cleanup. Все девять private directories удалены. Strict Source/Includes/hash collector и existing resource verifier двух builds прошли. Сохранены 18 binary records, 12 dependency manifests, 25 generator manifests и 83 raw log pairs. [Protocol](evidence/iteration-0011/protocol-checks.json) · [Manifest](evidence/iteration-0011/input-manifest.json) · [Logs](evidence/iteration-0011/component-logs.json)

Production diff пустой, полная GAME сборка переиспользована. E0014 ещё не выполнялся. Следующий отдельный кандидат удаляет только duplicate private 2052-byte composition и читает actorBefore snapshot, сохраняя owned cache key и fences. Control/candidate sizeof/allocation, 468 cases/quiet/ASan, owner/central regressions, полная сборка и paired A/B B/A нужны до решения. Изменение размера call меняет и synthetic template-copy стоимость, поэтому будущий вывод останется ограничен этой component seam. [Команды воспроизведения](evidence/iteration-0011/REPRODUCE.md) · [План E0014](evidence/iteration-0011/next-candidate.md)

## Итерация 0012 — Duplicate private FACE composition

E0014 ARCHITECTURAL_ONLY, parent `a772b2a9b52cb12f7312ecbed4e232227e6d510a`. Control использует pinned canonical/quiet/ASan E0013. Candidate удаляет только private duplicate composition, читая immutable actorBefore snapshot, cache key и guards сохранены. Выполнены восемь paired A/B B/A на каждую warm/cold × 1/32 owners cell, одинаковые toolchain/CLI/iterations и gated binding/accepted/checksum/resource receipts. CPU, wall и peak memory сохраняются отдельно. Изменяемая synthetic call-template copy входит в измерение, полный Matrix/tick не подтверждается. [Control pin](evidence/iteration-0012/control-pin.json)

До кода и результатов зафиксированы semantic/build PASS, call/allocation bytes reduction ≥2048, прежние physical binding/receipts/Fence/allocation counts и median CPU regression ≤+3% в каждой из четырёх cells. Speed gate дополнительно требует aggregate warm median ≤−2%, wins ≥12/16 и ≥6/8 для каждой warm cell. При провале speed gate и выполненных остальных gates допустим только ARCHITECTURAL_ONLY без утверждения ускорения по пользовательскому §8, иначе REJECT/restore. [Неизменные критерии](EXPERIMENTS.md)

Semantic/full-build и footprint/no-regression gates PASS, speed gate FAIL из-за warm1 wins 5/8 при требуемых 6/8. Aggregate warm median −5,9114735%, wins 12/16 этого ограничения не отменяют. Принят ARCHITECTURAL_ONLY, доказанное ускорение не заявляется. [Решение](evidence/iteration-0012/decision.json)

| Режим | Owners | Пар | Median CPU delta % | Median wall delta % | Wins/ties/losses |
|---|---|---|---|---|---|
| warm | 1 | 8 | −5,81002893 | −7,23388013 | 5/1/2 |
| warm | 32 | 8 | −6,77982084 | −7,24872487 | 7/1/0 |
| cold | 1 | 8 | −1,43816351 | −2,73719464 | 5/0/3 |
| cold | 32 | 8 | −1,01010101 | −0,05019436 | 4/1/3 |

64 quiet процесса выполнили 6412800 operations, warm N 200000 и cold N 400. Whole-child включает actual Read/Resource/reset/cleanup/fences, fixture template copy и stdio FS, warm prefill/final Reset. Все owners используют одну composition/cache. Peak working set/pagefile каждого child сохранены в paired report, process-memory шум не заменяет доказательство точного layout footprint. Четыре counted процесса отдельно, их времена с paired серией не смешиваются. [CPU/wall/memory и raw runs](evidence/iteration-0012/paired.json) · [Counts](evidence/iteration-0012/counts.json)

Call 19736→17688, reduction 2048 байт при duplicate member 2052 из-за alignment. Cache entry 64344 и allocation count 4989 сохранены. Canonical requested bytes 162414045→161422813, разница 991232 равна 484 calls ×2048. Candidate прошёл 468 cases в четырёх canonical процессах, quiet и x86 ASan с пустым stderr, central 15 suites/16 runs. [Компонент](evidence/iteration-0012/resource-components.json)

Полная сборка четырёх MSVC x86 модулей PASS, src-tree `5c53f3c6a396a7021f6cc498f72c7ba1f54f3ce1`, copied GAME include SHA совпал. Новый runtime bounded graph smoke сохранил receipt 1/199/2234/20 и target_status 2, original maps/_load line 51 продолжение отказало. Parent HEAD metadata в graph report отделена от runtime candidate build manifest. Полный campaign/tick не подтверждён. [Build](evidence/iteration-0012/build-manifest.json) · [Graph smoke](evidence/iteration-0012/graph-smoke.json)

Strict provenance PASS, 18 candidate binary records, 12 dependency manifests, 25 generator manifests, 112 raw log records и семь удалённых private input dirs. Архив E0014 создан с SOURCE_SHA `ae34de431fe5a97acd1528042918002853d530dd`, SHA-256 `3ac9698a747e0d30b03173eee2ef9db41c45968e7864522f29735800cabca7e6`, без original resources/OpenAL. Следующий finite baseline — SETANIM Invoke/Core direct sparse и dense compatibility с branch/cost receipts, без повторного внедрения существующего sparse/journal. [Итог](evidence/iteration-0012/validation-summary.json) · [Manifest](evidence/iteration-0012/input-manifest.json) · [Следующий план](evidence/iteration-0012/next-setanim.md)

## Итерация 0013 — SETANIM transaction replay и baseline

E0015 ACCEPTED_COMPONENT_BASELINE, parent `ae34de431fe5a97acd1528042918002853d530dd`, accepted production src-tree `5c53f3c6a396a7021f6cc498f72c7ba1f54f3ce1`. Actual typed Invoke→Transaction→Core, parser/GenericBuild и whole XAnim/Clone выполняются на real GAME layouts и original ATR2078/five clips. Controller/current/clock/resource/frame admission, TurretAnimationBanks и source broker functions fixtures, actual SourceEnter/positive controller authority и VM/Session/mounted/detached/full tick вне scope. Native sparse/journal уже реализованы, production-кандидата нет. [Граница](evidence/iteration-0013/setanim-transaction-boundaries.md)

Final193 cases canonical×4, quiet/ASan с пустым stderr и central15/16 PASS. Финальные 36 quiet процессов, шесть повторов на каждую из шести cells, выполнили 5040000 operations. N ordinary/specialized200000, dense20000, minimum process CPU2,25 с. Шесть calibration и шесть counted процессов отдельно, их timing с final baseline не смешивается. [Итог](evidence/iteration-0013/validation-summary.json) · [Baseline](evidence/iteration-0013/baseline.json)

Ранние timing reports superseded из-за fixture defect в size0 storage guard. Без production `if(!size)return0` NULL0 вызывал лишние private traversals. Fixture-only строка исправлена, старый owned benchmark child остановлен с failed report/cleanup. Старые времена не принимаются и не смешиваются с final серией, canonical/quiet/ASan/counts/protocol/calibration/baseline повторены на final binaries. Production и valid central15/16 не менялись. [Superseded](evidence/iteration-0013/superseded-fixture.json)

| Режим | Owners | CPU мкс/operation | Wall мкс/operation | Peak working set байт |
|---|---|---|---|---|
| ordinary | 1 | 11,7578125 | 12,021633 | 10260480 |
| ordinary | 32 | 14,5703125 | 14,71261775 | 15589376 |
| specialized | 1 | 11,953125 | 12,12586075 | 10264576 |
| specialized | 32 | 14,8046875 | 15,19590725 | 15585280 |
| dense | 1 | 123,4375 | 125,93033 | 10665984 |
| dense | 32 | 136,71875 | 138,7515225 | 15798272 |

Whole-child CPU/wall включает initialization/prefill/import и final cleanup, operation counters — только warmed interval. Dense native-off control не задаёт частоту fallback в native кампании, отношение dense/direct не определяет долю каждого адаптера. Гарантированы receipts exact modes/actors/N/accepted/target1691/2078 и alternating .25/.75 checksum. Полный GSC/VM marshalling и полный SV тик не измерены.

Per operation counted ordinary имеет allocations3/requested17496B, explicit memcpy22/17776B, specialized3/17496B и23/17788B, dense6/167112B и23/441680B. Dense clone pool hit1/request124704B — не дополнительный malloc, reached pre-mutator guard rows2077. Common GoalBuffers3, GoalLease2, current callbacks2, steady imports/realloc0, direct journal cell/commit1. Explicit macro memcpy не равен compiler-generated copies или физическому трафику. Final pool cleanup вне counters входит в CPU, malloc/calloc−free без realloc/pool не доказывает leak. [Формулы](evidence/iteration-0013/counter-formulas.json) · [Counts](evidence/iteration-0013/counts.json)

Два native-exit0 negative cases отказали при canonical-as-quiet и functional-only-as-benchmark, failed reports/cleanup сохранены. Три asset-helper checks PASS, 12 private contexts удалены. Strict collector содержит18 binary records,12 dependency manifests,22 generator manifests и91 raw log record. Production не изменён, прежняя полная сборка/архив E0014 используются, нового release/speed claim нет. [Protocol](evidence/iteration-0013/benchmark-protocol.json) · [Asset checks](evidence/iteration-0013/asset-helper-checks.json) · [Manifest](evidence/iteration-0013/input-manifest.json)

Повтор в MSVC x86 developer environment требует новых либо пустых build directories. Original bytes остаются private temporary inputs. Команды ASan и exact compiler/source dependencies сохранены в component/input manifests.

```powershell
python tools/tests/run_actor_setanim_transaction_test.py --main "C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main" --build-dir build/setanim-repeat
python tools/tests/run_actor_setanim_transaction_test.py --main "C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main" --timing --build-dir build/setanim-quiet-repeat
python tools/tests/benchmark_actor_setanim_transaction.py --binary build/setanim-repeat/actor-setanim-transaction.exe --main "C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main" --output-dir build/setanim-counts-repeat --ordinary-queries 64 --specialized-queries 64 --dense-queries 64 --rounds 1 --counted
python tools/tests/benchmark_actor_setanim_transaction.py --binary build/setanim-quiet-repeat/actor-setanim-transaction.exe --main "C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main" --output-dir build/setanim-baseline-repeat --ordinary-queries 200000 --specialized-queries 200000 --dense-queries 20000 --rounds 6
```

Следующий NGR-0106 выполняет fixture-only sampled exclusive QPC-wall attribution goal/private/capture/journal/commit/current/other. Начальный период127, rotating offset и N кратное period×owners дают проверяемое owner coverage. Quiet pilot ≥1 с CPU, далее восемь AB/BA quiet/profiled пар каждой из шести cells. Predeclared median paired CPU overhead ≤+5% каждой cell, один более редкий coprime retry допустим, повторный отказ INCONCLUSIVE. Nested exclusive spans/other и unchanged stripped body обязательны, QPC не CPU. Production candidate только после устойчивого cost доказательства, три capture malloc — гипотеза. [Точный следующий план](evidence/iteration-0013/next-setanim-profile.md)

## Итерация 0014 — Sampled exclusive SETANIM QPC-wall attribution

E0016 ACCEPTED_ATTRIBUTION, parent `317433eff6f7db6f8fd769bbcb36f08f5707fc55`, production src-tree `5c53f3c6a396a7021f6cc498f72c7ba1f54f3ce1` unchanged. Counted/quiet/profiled используют одну final E0015 fixture/resources/toolchain. Profiling только fixture, exact production bodies/command/build_id/binary/dependency/resource proofs strict PASS. Предварительные overhead/stability gates сохранены, production candidate/speed claim нет. [Решение](evidence/iteration-0014/decision.json) · [Review](evidence/iteration-0014/profile-boundaries.md)

Period127 coprime32, rotating offset и N кратное period×owners обеспечили per-owner coverage. Восемь AB/BA quiet/profiled пар каждой из шести cells дали96children/13549376 operations. N native1/32=200025/203200, dense1/32=20066/20320. Median CPU overhead≤+5% каждой cell, other largest8/8 каждой, gates PASS без retries. Exclusive integer ticks суммируются без nested double-count, bookkeeping входит в other. QPC — wall, отдельные whole-child CPU/wall/memory измеряют приборную нагрузку. [Formal paired](evidence/iteration-0014/paired.json)

Pilot12children CALIBRATED, minimum quietCPU2,46875с, отдельно от formal acceptance. Canonical4/quiet1/profiled4/ASan-profiled1 по193+5 cases, central15/16 и counted6cells N64 PASS, counted formulas равны E0015. Protocol refusals2actual+10mutated-pilot PASS. Четыре build группы имеют28 body proofs+GoalBuffers reverse proof, actual command/build_id/binary links проверены. [Итог](evidence/iteration-0014/validation-summary.json) · [Pilot](evidence/iteration-0014/pilot.json)

В первой таблице process CPU/wall, не QPC. Каждая строка — median восьми парных CPU отношений этой cell, всего48пар, не отношение unpaired medians. Отрицательные значения означают измеренную вариацию, не ускорение profiler. Specialized32 +4,695513% близко к +5% median gate, individual pairs могут его превышать.

| Режим | Owners | Median CPU overhead % | Median wall overhead % | CPU range по парам % | Peak working set байт |
|---|---|---|---|---|---|
| ordinary | 1 | +0,340136 | +1,545968 | −8,641975…+12,578616 | 10268672 |
| ordinary | 32 | +2,465182 | +2,538361 | −2,450980…+8,056872 | 15589376 |
| specialized | 1 | +3,143699 | +2,321118 | −5,263158…+7,453416 | 10264576 |
| specialized | 32 | +4,695513 | +3,764472 | −5,940594…+8,510638 | 15593472 |
| dense | 1 | −0,075431 | +0,955507 | −4,375…+9,803922 | 10674176 |
| dense | 32 | −0,588235 | +0,453468 | −9,375…+6,707317 | 15810560 |

Во второй таблице instrumented sampled QPC wall. Raw other **уже включает** measured bookkeeping. Bookkeeping — только наблюдаемый subset, не вся perturbation, его нельзя вычитать из CPU или использовать для чистого GAME времени. Доли и durations — отдельные медианы. Other8/8 largest не является именованной GAME функцией или доказанным production bottleneck. [Разбор ограничений](evidence/iteration-0014/attribution-reading.json)

| Режим | Owners | Raw other мкс/sample | Raw other % sampled wall | Measured bookkeeping мкс/sample | Bookkeeping % other |
|---|---|---|---|---|---|
| ordinary | 1 | 11,488667 | 67,1943 | 2,265810 | 19,6144 |
| ordinary | 32 | 11,815031 | 56,8242 | 2,277031 | 19,4786 |
| specialized | 1 | 10,808794 | 64,5616 | 2,306254 | 20,8410 |
| specialized | 32 | 11,268531 | 54,9215 | 2,293875 | 20,7957 |
| dense | 1 | 128,838924 | 94,9559 | 2,336709 | 1,8421 |
| dense | 32 | 126,143438 | 93,8111 | 2,235938 | 1,8157 |

Raw category distributions, owner coverage/first-last, depth/clock/partition checks, QPC reads=4×sum(entry_counts) и process pagefile/working-set сохранены в paired report. Whole-child включает startup/prefill/cleanup, PK3 extraction/hashing вне child. Source/generated/resource provenance содержит19 binaries/13dependency manifests/25generators/162raw logs,11 private contexts удалены. Production5c53 не менялся, новой полной сборки/release нет. [Manifest](evidence/iteration-0014/input-manifest.json) · [Protocol](evidence/iteration-0014/profile-protocol.json)

Базовое повторение в MSVC x86 developer environment использует новые либо пустые build directories. Pilot и formal outputs разделены, `--pilot-only` никогда не принимает attribution. Canonical/ASan команды и повторные functional rounds сохранены в manifests.

```powershell
python tools/tests/run_actor_setanim_transaction_test.py --main "C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main" --timing --build-dir build/setanim-profile-quiet-repeat
python tools/tests/run_actor_setanim_transaction_test.py --main "C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main" --profiling --build-dir build/setanim-profiled-repeat
python tools/tests/profile_actor_setanim_transaction.py --quiet build/setanim-profile-quiet-repeat/actor-setanim-transaction.exe --profiled build/setanim-profiled-repeat/actor-setanim-transaction.exe --main "C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main" --output-dir build/setanim-profile-pilot-repeat --period 127 --native-queries 200000 --dense-queries 20000 --pilot-only
python tools/tests/profile_actor_setanim_transaction.py --quiet build/setanim-profile-quiet-repeat/actor-setanim-transaction.exe --profiled build/setanim-profiled-repeat/actor-setanim-transaction.exe --main "C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main" --output-dir build/setanim-profile-formal-repeat --period 127 --native-queries 200000 --dense-queries 20000 --pairs 8
```

Следующий NGR-0107 добавляет disjoint detail только top-level native other, four cells ordinary/specialized×1/32. Entry_dispatch/fence_guards/mg_prepare/mg_row_guard/ordinary_closure/cleanup/bookkeeping/residual суммируются в прежний other, новая QPC formula проверяется независимо. Overhead≤+5% каждой cell и source-phase stability≥6/8 применяются заново. Без source cost proof NO_CANDIDATE_COST_PROOF/INCONCLUSIVE и независимая обоснованная задача, без бесконечной детализации. Три malloc patch не выбран. [Точный следующий план](evidence/iteration-0014/next-other-attribution.md)

## Итерация 0015 — Native SETANIM other detail

E0017 ACCEPTED_DETAIL_SOURCE_EVIDENCE, parent `1ad5181d8f8511264dd43e6b1f1631aa2fe48616`, production src-tree `5c53f3c6a396a7021f6cc498f72c7ba1f54f3ce1` unchanged. Fixture-only eight-detail partition native other сохраняет восемь top categories/actual bodies/requests/resources. Exact semantic/partition/disabled/ASan/source/dependency/buildID/command/binary gates PASS. Production patch/speed claim нет. [Решение](evidence/iteration-0015/decision.json) · [Review](evidence/iteration-0015/detail-boundaries.md)

Period127/rotating offset/N кратное period×owners и coverage соблюдены. Formal64children выполнили12903200 operations, N1/32=200025/203200, eight AB/BA pairs×4 cells. Median CPU overhead≤+5% каждой cell, fence_guards largest8/8 каждой с видимым bookkeeping/residual, gates PASS без retries. Integer detail ticks точно partition other, не прибавляются к total. QPC — instrumented wall, process CPU/wall/memory отдельно. [Formal paired](evidence/iteration-0015/paired.json)

До timing legacy basic configuration выявила fixture macro-parameter collision ticks/struct.ticks. После двух parameter renames в delta все5 configs пересобраны, ранние reports superseded. Final193+5+3 cases canonical4/quiet1/basics1/detailed4/ASan-detail1, central15/16/counts6 и protocol14 refusals PASS. Pilot8 CALIBRATED отдельно, single-pair ordinary1+5,5944% не формальный verdict. Legacy basic positive32samples/80reads=2560 preserved. [Superseded](evidence/iteration-0015/superseded-compile.json) · [Итог](evidence/iteration-0015/validation-summary.json)

Первая таблица — whole-child process CPU/wall. Median overhead рассчитан по восьми парным отношениям каждой cell, не из unpaired medians. Startup/prefill/cleanup входят в child, PK3 preparation снаружи. VPS dispersion и пары с превышением+5% не скрываются, gate задан для медианы.

| Режим | Owners | CPU overhead median % | Wall overhead median % | CPU range по парам % | Peak working set байт |
|---|---|---|---|---|---|
| ordinary | 1 | +4,341737 | +4,327893 | −2,994012…+12,345679 | 10272768 |
| ordinary | 32 | +2,591787 | +2,563392 | −5,339806…+6,703911 | 15593472 |
| specialized | 1 | +1,374619 | +2,582122 | −8,552632…+6,896552 | 10268672 |
| specialized | 32 | +0,460829 | −0,676185 | −9,523810…+8,415842 | 15593472 |

Следующая таблица — median instrumented QPC мкс/sample, не CPU. Все восемь detail categories видимы. Сумма raw integer ticks каждого sample точно равна other, но сумма независимых медиан не обязана совпасть с median other. Bookkeeping — только measured subset всей perturbation, его не вычитают для чистого GAME времени.

| Detail | Ordinary1 | Ordinary32 | Specialized1 | Specialized32 |
|---|---|---|---|---|
| entry_dispatch | 0,381333 | 0,403750 | 0,378349 | 0,390563 |
| fence_guards | 6,845714 | 6,891187 | 6,961968 | 7,274906 |
| mg_prepare | 0,131778 | 0,132125 | 0,128921 | 0,140219 |
| mg_row_guard | 0,737651 | 0,731750 | 0,704952 | 0,782406 |
| ordinary_closure | 0,427587 | 0,534438 | 0 | 0 |
| cleanup | 0,317238 | 0,332219 | 0,307937 | 0,342281 |
| bookkeeping | 3,515873 | 3,590938 | 3,459238 | 3,569563 |
| residual | 1,607270 | 1,628188 | 1,552095 | 1,834000 |
| top-level other reference | 13,939873 | 14,187531 | 13,662222 | 14,425688 |

Fence_guards8/8 largest каждой cell,48,58–50,94%other, включает два leases и всю guard/comparison chain. Это не изолированное CRT memcmp CPU, не ожидаемая экономия6,8–7,3мкс. Bookkeeping24,56–26,18%other остаётся рядом. Source8-slot MG scan/50row reads и33008 actor/entity comparison bytes — структурные counts, не CPU attribution. [Source reading](evidence/iteration-0015/fence-reading.json) · [Полные данные](evidence/iteration-0015/paired.json)

Normal detailed reads108/104 clocks/sample, bookkeeping entries54/52 и обе integer partitions независимо проверены. Counted6cells равны E0015; пять configs имеют28body proofs+Goal reverse и actual flags/buildID/commands linkage.20 binaries/14dependency manifests/28generators/129raw logs,13 final private contexts удалены, два ранних superseded отдельно. Production5c53 unchanged, existing E0014 build/archive остаются current, нового fullbuild/release нет. [Manifest](evidence/iteration-0015/input-manifest.json) · [Protocol](evidence/iteration-0015/detail-protocol.json)

Воспроизведение quiet/detail и formal серии из MSVC x86 developer environment, на новых либо пустых directories. Остальные configs/ASan и точные compiler commands сохранены в manifests. `--detail` сохраняет legacy basic профиль отдельной configuration.

```powershell
python tools/tests/run_actor_setanim_transaction_test.py --main "C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main" --timing --build-dir build/setanim-detail-quiet-repeat
python tools/tests/run_actor_setanim_transaction_test.py --main "C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main" --detail --build-dir build/setanim-detail-repeat
python tools/tests/profile_actor_setanim_transaction.py --quiet build/setanim-detail-quiet-repeat/actor-setanim-transaction.exe --profiled build/setanim-detail-repeat/actor-setanim-transaction.exe --main "C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main" --output-dir build/setanim-detail-pilot-repeat --detail --period 127 --native-queries 200000 --pilot-only
python tools/tests/profile_actor_setanim_transaction.py --quiet build/setanim-detail-quiet-repeat/actor-setanim-transaction.exe --profiled build/setanim-detail-repeat/actor-setanim-transaction.exe --main "C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main" --output-dir build/setanim-detail-formal-repeat --detail --period 127 --native-queries 200000 --pairs 8
```

Следующий NGR-0108 только PROPOSED, четыре actor/entity mismatch expressions→!R242ExactATRBytesEqual, actual header/backend unchanged, full snapshots/padding/guards/order/two callbacks и request/ref/lease CRT сохраняются. Focused actual-header SSE/доступный AVX/guard-page/FP/cold-dispatch proof предшествует candidate. Quiet8AB/BA pairs×4 native cells должны дать≥5% median CPU improvement и≥6/8 wins КАЖДОЙ cell, all semantic/provenance/fullbuild/graph smoke PASS. Любой провал REJECT/restore, ARCHITECTURAL_ONLY fallback нет. E0017 production patch не содержит. [Точный план](evidence/iteration-0015/next-exact-fences.md)

## Итерация0016 — Existing exact-byte snapshot comparisons

E0018 ACCEPTED, NGR-0108 DONE, parent `2754d9bd18a56690f5bb307f243f25ebc8c1772a`. Control src-tree `5c53f3c6a396a7021f6cc498f72c7ba1f54f3ce1`, accepted source `962e362c161c4392f6a2e8e661cfd87c64a3b680`. Ровно четыре full actor/entity comparisons actual GenericCore используют existing exact-byte backend, header/full snapshots/padding/allocations/copies/guard order/two callbacks/request-ref-lease CRT unchanged. Нормализованный whole-file replacement proof PASS. [Решение](evidence/iteration-0016/decision.json) · [Source proof](evidence/iteration-0016/four-site-proof.json)

Quiet formal series — восемь alternating AB/BA pairs×4 cells ordinary/specialized×1/32,64 children по400000operations, всего25600000. Порядок cells меняется, одинаковые actual resources/toolchain/CLI, clocks/profile/counters выключены. Process CPU user+kernel через GetProcessTimes, wall и memory отдельно. Startup/prefill/cleanup входят, PK3 preparation вне child. Минимальный CPU любого child2,78125с. Predeclared gate каждой cell ≥5% median CPU improvement и≥6/8 wins без ARCHITECTURAL_ONLY fallback выполнен. Pilot8 CALIBRATED не входит в formal verdict. [Paired/raw data](evidence/iteration-0016/paired.json) · [Pilot](evidence/iteration-0016/pilot.json)

| Cell | CPU control→candidate, мкс/op | Median paired CPU delta | Median paired wall delta | Wins/ties/losses |
|---|---:|---:|---:|---:|
| ordinary,1owner |11,093750→7,441406|−33,150731%|−33,245786%|8/0/0|
| specialized,1owner |10,937500→7,324219|−33,863240%|−33,566569%|8/0/0|
| ordinary,32owners |14,375000→10,214844|−30,713421%|−31,174334%|8/0/0|
| specialized,32owners |14,101563→9,589844|−30,747332%|−31,266315%|8/0/0|

CPU deltas — медианы попарных изменений, не отношения независимых CPU median columns. Individual paired CPU ranges ordinary1 −35,211268…−29,104478%, specialized1 −36,236934…−29,710145%, ordinary32 −33,915212…−26,430518%, specialized32 −38,25…−29,301075%. VPS variation остаётся видимой. Peak WS median одинаков обеим сторонам10256384B при1owner и15581184B при32owners, memory savings не заявляются. CommonKVM/4logicalCPU/8GB, AVX2 available, MSVC14.52.37025 x86/SDK10.0.26100.0, exact binaries/commands/environment в [manifest](evidence/iteration-0016/input-manifest.json).

Focused actual-header canonical×4 fresh cold иASan×1 по1685893calls PASS до production patch. Feature1152/guard220/FP25, all lengths0…1025/full actual13376/3128byte-bit differences,32×32alignments19boundaries иrawNaN/±0 cases покрыты. SSE2/available directAVX/dispatcher сравниваются с CRT; guard pages/RO/canaries и raw x87 control/status/MXCSR сохранены. Это не проверка всех512FXSAVEbytes/caller-volatile vector registers, non-AVX hardware dispatch или non-vector compile fallback. [Focused](evidence/iteration-0016/exact-components.json) · [Граница](evidence/iteration-0016/exact-fence-boundaries.md)

Control и candidate каждый canonical4/quiet1/ASan1 по193+5+3 cases PASS, ASan stderr пустой, central15suites/16runs PASS. Twelve counted children — по6cells каждой стороны — имеют одинаковые receipts/layout/counters/reallocations, snapshots/copies не сокращены. Пять protocol negatives PASS. Strict collector23binaryrecords/17dependency manifests/33generator manifests/145rawlogs проверил actual commands/buildID/source/hash linkage и14removedprivate directories. [Итог](evidence/iteration-0016/validation-summary.json) · [Control counters](evidence/iteration-0016/counts-control.json) · [Candidate counters](evidence/iteration-0016/counts-candidate.json) · [Protocol](evidence/iteration-0016/comparison-protocol.json)

ПолнаяMSVCx86сборка WolfSP/GAME/CGAME/UI PASS. Actual copied primaryinclude SHA c0d15b3b…feffde9 соответствует accepted production, backend SHA e413b46c…d1d1cf unchanged. Runtime candidate tree отдельно от parent HEAD metadata. ENGINE/GAME bounded graph receipt1/199/2234/20,target2 PASS, прежний receiver refusal maps/_load51, Session не started. Компонентное ускорение30,7–33,9% не устанавливает полный активный тик, FPS или оригинальный GAME. Fixture current/controller/frame/resources и VM/Session/mounted/detached вне принятого scope. [Build](evidence/iteration-0016/build-manifest.json) · [Smoke](evidence/iteration-0016/graph-smoke.json)

Воспроизведение из MSVC x86 developer environment на новых build/output directories. Control собирается отдельно из pinned parent2754d9b, candidate из принятой ревизии. Rebuilding обеих сторон из candidate checkout недопустим. Число formal pairs фиксировано driver, `--queries 400000`, без profiler. Полный рецепт focused/canonical/quiet/ASan/counts/central/dependency gate/build/graph и точные child commands сохранены в [README](evidence/iteration-0016/README.md).

```powershell
python tools/tests/run_exact_bytes_test.py --build-dir build/reproduce-E0018/exact
python tools/tests/run_exact_bytes_test.py --build-dir build/reproduce-E0018/exact-asan --asan
python tools/tests/compare_actor_setanim_transactions.py --control '<control-copy>/build/reproduce-E0018/control/quiet/actor-setanim-transaction.exe' --candidate build/reproduce-E0018/candidate/quiet/actor-setanim-transaction.exe --main "C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main" --output-dir build/reproduce-E0018/paired --queries 400000
```

Пакет E0018 четырёх модулей получает фактический SOURCE_SHA после публикации, commercial assets не входят. Следующий NGR-0109 — actual stance read/setter baseline, не дальнейшее расширение memcmp replacements. Архивные598calls/0,360msinclusive/0,256native — только основание приоритета. Минимум192read+12validsetter, failure/lifecycle/counted и repeat1/32 CPU/wall/memory с explicit graph/VM boundaries. [Точный план](evidence/iteration-0016/next-stance-replay.md)


## Итерация 0017 — Actual stance read/setter baseline

E0019 ACCEPTED_COMPONENT_BASELINE, NGR-0109 DONE. Parent `09582351ab08d266b63a3adb99fbc704adb8229f`, production src-tree `962e362c161c4392f6a2e8e661cfd87c64a3b680` unchanged. Whole stance.inc/data/path kernel на actual full GAME records и registry/entity/lease helpers, controlled current/session/buffer/map/flag-provider authority. Ни VM/Session marshalling, ни настоящий Pathfinder/full GAME tick не измеряются. Архивные 598calls/0,360msinclusive/0,256native обосновали приоритет ив VPS series не пересчитываются. [Решение](evidence/iteration-0017/decision.json) · [Граница](evidence/iteration-0017/stance-query-boundaries.md)

336cases canonical4/quiet1/MSVCx86ASan1 PASS, stderr пустой.192read включают 156accepted(60allowed1/96allowed0) и 36refused со sentinel,12validsetters проверяют solecell0234 replacement и unchanged sentient/entity. Additional malformed/lease/owner/retirement/reentry/nonce/allocation/private-buffer/NULL cases ичетыре narrow controlled path cases вошли вс suite. Full selector lengths/cursors/phase2/NaN/Inf/FP env инастоящий graph/factory owner не подтверждены. Fresh central15suites/16runs и resource dependency verifier PASS. [Компоненты](evidence/iteration-0017/components.json) · [Central](evidence/iteration-0017/existing-components.json) · [Resource gate](evidence/iteration-0017/existing-resource-dependencies.json)

Predeclaredpilot4children по 1000000queries PASS, CPU4,328125…5,390625 с, only CALIBRATED. Formal24quietchildren,6repeats каждой 4cells, N1000000 fixed, всего 24000000operations. Cell order чередуется прямой/обратный, собственные тяжёлые jobs исключены. Windows GetProcessTimes user+kernel CPU, отдельные wall/peakWS/pagefile. Input formation/whole Game Query/fixture authority/startup/ownerpriming/finalcleanup входят в wholechild. Quiet COUNT/STCOUNT/poison и trace/callback ordinal writes выключены. Whole-child CPU включает per-iteration StRequest construction, CHECK/checksum и controlled callbacks. Это не изолированное CPU native handler. [Predeclared gates](evidence/iteration-0017/acceptance.md) · [Pilot](evidence/iteration-0017/pilot.json) · [Formal/raw data](evidence/iteration-0017/baseline.json)

| Cell | CPU median, мкс/op | Wall median, мкс/op | CPU child range, с | Max peakWS, B | Max peak pagefile, B |
|---|---:|---:|---:|---:|---:|
| read,1actor |4,7421875|4,83190255|4,65625…5,359375|9015296|4857856|
| setter,1actor |4,15625|4,30057425|4,078125…4,421875|9015296|4857856|
| read,32actors |5,234375|5,40749650|5,0625…5,703125|9019392|4861952|
| setter,32actors |4,390625|4,55552220|4,3125…4,578125|9019392|4861952|

Каждая cell имеет 6samples, minimumchildCPU4,078125 с превышает 1s gate. Max memory columns — максимумы наблюдавшихся process peaks, не medians ине размер actor payload. Разные read/setter и 1/32workloads не являются control/candidate, ихотношения не speed/scaling proof. Это baseline одной revision, fulltick/FPS/original performance equivalence не заявляются. WindowsServer26100/CommonKVM,4logicalCPU, MSVC14.52.37025 x86/SDK10.0.26100.0, Python3.15.2; actual commands/binaries/dependencies/environment в[manifest](evidence/iteration-0017/input-manifest.json).

Четыре counted canonical children N64 проверили steady branch formulas, не использованы для quiet CPU. Layout frame16896/actor13376/entity3128/sentient152/request80/lease40. Наоднуоперацию:

| Counted observation | Read | Setter |
|---|---:|---:|
| Frame malloc/free |1/1|1/1|
| Allocated/frame-zero bytes |16896|16896|
| Lease checks / zeroed lease bytes |5 /200|4 /160|
| Full Game scopes |4|3|
| R242 calls / actor+entity comparison bytes |8 /66016|6 /49512|
| Current / buffer checks |5 /2|4 /2|
| Explicit memcpy / path-provider calls |0 /0|0 /0|

Initiallease не является ещёодним fullScope. R242 bytes не включают sentient/request/seal CRT, explicit memcpy0 не учитывает aggregate snapshot assignments ине означает отсутствие копирования. Quiet helpercallbacks не отражают реальную стоимость VM/Sessioncertificates/scopes. Readcycle masks0,1,3,7 при stand даёт allowed0,1,1,1; setter masks1,3,7,5 заменяет actorMask. Independent uint64 checksum формула и typed layout/buildID/branchreceipts проверены. [Counts](evidence/iteration-0017/counts.json)

Getter после последнего NativeBuffers не повторяет full Game Scope, поэтому raw actor fault при fixture authority=true намеренно accepted source-faithfully. Setter имеет post-buffer Scope. Это ограничение caller boundary, не production bug proof. Game Active до capture ещё не выставлен, реальный VMchecking защищает отдельнуюраннююграницу. Fault recovery делает новый StWorld, не same-owner continuation. Actual path runtime coverage ограничено length1/cursor0/phase1/mask7/prone; остальное source описание в review не является runtime acceptance.

11protocol negative checks PASS. Malformedbool/float/count/checksum/build identity/counter и quietobservations отвергнуты; actualfunctionalexit0 без benchmarkreceipt дал failedreport. Отдельная stderr injection искусственно дописала retainedstderr успешного actual64querychild, это protocolfault, не productionnativefailure. Partialreports/rawlogs сохранены. Strict collector18binary records/12compiler dependencies/19generators/75rawlogs связывает stance и transitive float generated/fragments/source/deps/buildIDs,2private central resource directories удалены. Новому stance suite PK3 не нужны. [Protocol](evidence/iteration-0017/protocol.json) · [Итог](evidence/iteration-0017/validation-summary.json) · [Логи](evidence/iteration-0017/component-logs.json)

Из MSVCx86 developer environment, новые или пустые build/outputdirectories. Canonical/counts используют countedmanifest, timing — quietmanifest. Ни --main, ни ресурсы для stance CLI не требуются, originalresourcecentral запускается отдельно сподтверждённым Main.

```powershell
python tools/tests/run_actor_stance_query_test.py --build-dir build/reproduce-E0019/canonical
python tools/tests/run_actor_stance_query_test.py --build-dir build/reproduce-E0019/quiet --timing
python tools/tests/run_actor_stance_query_test.py --build-dir build/reproduce-E0019/asan --asan
python tools/tests/benchmark_actor_stance_query.py --binary build/reproduce-E0019/canonical/actor-stance-query.exe --output-dir build/reproduce-E0019/counts --queries 64 --rounds 1 --counted
python tools/tests/benchmark_actor_stance_query.py --binary build/reproduce-E0019/quiet/actor-stance-query.exe --output-dir build/reproduce-E0019/pilot --queries 1000000 --pilot-only
python tools/tests/benchmark_actor_stance_query.py --binary build/reproduce-E0019/quiet/actor-stance-query.exe --output-dir build/reproduce-E0019/baseline --queries 1000000 --rounds 6
```

Одиночный canonicalCLI здесь — сокращённая повторнаяпроверка, принятые 4freshrounds и actual compiler commands находятся в[components](evidence/iteration-0017/components.json) и[manifest](evidence/iteration-0017/input-manifest.json). Source962e362 unchanged, четыре E0018 module/config hashes проверены в[buildreference](evidence/iteration-0017/production-build-reference.json), новой module build/archive нет. Следующий NGR-0110 — actual Session→VM→Sessionquery→GAME normal public bootstrap, genuine Task/Frame IDs и semantic caller proof без stance Time/ExactCurrent/NativeBuffers mocks. [Конкретный следующий план](evidence/iteration-0017/stance-query-boundaries.md)


Полный рецепт и ограничения повторного запуска находятся в [README E0019](evidence/iteration-0017/README.md).


## Итерация 0018 — Public Session stance caller component

E0020 ACCEPTED_CALLER_COMPONENT, NGR-0110 DONE. Parent `b099c84311f5728d8351265ac52611dfe5fc63c5`, source-tree `962e362c161c4392f6a2e8e661cfd87c64a3b680` unchanged. Принята semantic feasibility normal public Session→VM→Session query→whole GAME stance, не performance experiment. Actual constructor/namespace/stance selectors/program/runtime/stack/start/advance выдают genuine identities; stance SessionHostTimeCurrent/ExactCurrent/NativeBuffers исполняются production bodies. Certificate/entity/resource/getent/marker leaves controlled, ENGINE map/campaign ownership не подтверждается. [Решение](evidence/iteration-0018/decision.json) · [Frozen scope](evidence/iteration-0018/stance-session-boundaries.md)

| Configuration | Fresh child runs | Cases per child | Семантика |
|---|---:|---:|---|
| Canonical |4|22|11legacy/11stack,8positives/14refusals|
| Quiet-semantic |1|22|Те же oracles и semantic observations, не CPU quiet|
| MSVCx86ASan |1|22|Все casesPASS, stderr пустой|

Positive true/false read, mask5setter и wait0.05resume исполняются каждым VM. Immediate logical0/host1000, resumed logical50/host1050. Доставленные typed identities сверяются с public prepared program и actual live scopes, Task serial0 и per-object SessionID reuse разрешены. Refusals различают Game entry/return/accepted/reply/mask и outer Session/VM/script outcome. Accepted GAME setter может остаться полностью committed после late caller rejection, тогда outward reply/marker не публикуются. Это stage oracle, не production rollback. Fourwait-time failures не доходят до GameQuery ине выдаются за отказ самого provider. [Компоненты/actuallogs/commands](evidence/iteration-0018/components.json)

Quiet configuration сохраняет query/validation/certificate/ID/marker observations. CPU user+kernel, wall, peakWS/pagefile из functional child steps сохранены для diagnostics всей 22case suite вместе с bootstrap/catalogparse/programcompile/cleanup. Онине являются isolated handler CPU, steady baseline или speedclaim. Сравнение с E0019fixture caller workload не изолирует стоимость actualVM/Session boundary. Новой timing серии в E0020 нет.

Freshcentral15suites/16runs и resourcecompilerdependencyverifier PASS, старые 336GAME cases прошли canonical1/quiet1/ASan1 с empty stderr.16protocol negative checks проверяют strict bool/int/layout/casecount/taskserial/buildID/config/publicprogram/clock/stage/fullbindmarker schemas; actual successful wrong component отклонён, unexpectedargument даёт exit2 до assetreads, explicit stderr injection отвергнута после successful actual22case child. Последнее — искусственный protocol fault, не production failure. Два asset negative checks подтверждают exceptioncleanup иотказ writeinsideoriginalinstallation. [GAMEregression](evidence/iteration-0018/stance-regression.json) · [Central](evidence/iteration-0018/existing-components.json) · [Resource gate](evidence/iteration-0018/existing-resource-dependencies.json) · [Protocol](evidence/iteration-0018/protocol.json) · [Asset negatives](evidence/iteration-0018/assets-protocol.json)

Original generic_human/gear/wire ATR82787/26/26B приватноизвлекаются из pinnedSteamPK3, сохраняются имена/hashes/cleanupmetadata без коммерческих bytes.8private directories removed. Strictcollector21binary records/24compiler dependencies/25generators/50rawlogs PASS. Exactfourtranslationunits — новый C,gsc_fixture.c,gsc_session.c,gsc_native_imports.c; actual VM/Session/GAMEincludes присутствуют, old float/stance fixture authority mocks в linkage отсутствуют. Transitivegenerated/sourceinventory, actualcompiler commands/dependencies и embedded build IDs связаны с retained binaries. MSVC14.52.37025 x86/SDK10.0.26100.0, WindowsServer26100/CommonKVM/4logicalCPU, Python3.15.2. [Manifest](evidence/iteration-0018/input-manifest.json) · [Assets](evidence/iteration-0018/assets-check.json) · [Итог](evidence/iteration-0018/validation-summary.json)

Wrong SessionID, полноценный entity-controller/campaign lifetime, waittill/notify/endon, path-dependent flags иполныйактивныйтик не покрыты. Source962e362 unchanged, четыре E0018module/config hashes перепроверены, нового module build/archive нет. [Build reference](evidence/iteration-0018/production-build-reference.json)

Воспроизведение из MSVCx86 developer environment в новых/пустых builddirectories. Runner сам извлекаеттри ATR в private context и удаляет их, `--main` обязателен для functionalexecution. `--timing` здесьвыбирает quiet-semantic configuration, не устанавливает timingbaseline.

```powershell
$main = 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main'
python tools/tests/run_actor_stance_session_test.py --main "$main" --build-dir build/reproduce-E0020/canonical
python tools/tests/run_actor_stance_session_test.py --main "$main" --build-dir build/reproduce-E0020/quiet-semantic --timing
python tools/tests/run_actor_stance_session_test.py --main "$main" --build-dir build/reproduce-E0020/asan --asan
```

Один canonicalCLIrun — сокращённаяповторнаяпроверка; принятые 4freshprocesses иточные compiler/childcommands сохранены в components/manifest. Полныйрецепт regressions/resourcegate находится в[README E0020](evidence/iteration-0018/README.md).

Следующий NGR-0111 —8cells legacy/stack×read/setter×1/32, actualscript-owned references,64native calls/batch,wait0.05 и normal50msadvances. No budget raise/Task fabrication/private interpreter/per-operation marker. Отдельный quietmode убирает hot-path observations при actualauthority bodies, counted companion/source proof и final oracle доказываютчисло queries/batches/coverage/result. PilotCPU≥1s/child предшествуетповторнымпроцессам с alternatingcellorder, CPU/wall/memory/dispersion отдельно.22caller+336GAMEregressions/ASan/provenance/private cleanup обязательны, baseline сам не разрешает candidate/speed/full tickclaim. [Конкретныйплан](evidence/iteration-0018/stance-session-boundaries.md)


## Итерация 0019 — Actual caller CPU baseline

E0021 ACCEPTED_CALLER_BASELINE, NGR-0111 DONE. Parent `ee156b291048e33255aa2f588deac6e3319820df`, source-tree `962e362c161c4392f6a2e8e661cfd87c64a3b680` unchanged. Восемь existing workloads legacy/stack×read/setter×1/32 исполняют normal Session→VM→Session query→whole GAME stance. Actual authorities/normal IDs иобъявленные controlled resource/entity/certificate leaves сохраняются. Нового production candidate и speed comparison нет. [Решение](evidence/iteration-0019/decision.json) · [Frozen source/scope proof](evidence/iteration-0019/stance-caller-benchmark-boundaries.md)

Final8 tiny cells×N128 прошли canonical4fresh/CPU-quiet1/MSVCx86ASan1, stderr пустой. Старые 22caller и 336GAME cases каждый в 3configs, central15suites/16runs/resource verifier PASS. Отдельный counted8×N128, затем pilot8N65536 CALIBRATED(minCPU2,40625 с) до formal. Formal48 sequential children N65536,6samples каждой 8cell, всего 3145728operations. VM modes соседние, весь cell order direct/reverse чередуется. Managed compilation/suites завершены до timing, каждый formal CPU≥2,296875 с. [Acceptance](evidence/iteration-0019/acceptance.md) · [Final components](evidence/iteration-0019/components.json) · [Pilot](evidence/iteration-0019/pilot.json) · [Baseline/raw data](evidence/iteration-0019/baseline.json)

| Cell | CPU median, мкс/op | Wall median, мкс/op | CPU child range, с | Max peakWS, B | Max peak pagefile, B |
|---|---:|---:|---:|---:|---:|
| read1/legacy |83,80413|85,25553|5,109375…5,65625|12472320|10403840|
| read1/stack |43,51139|44,02671|2,765625…2,9375|12472320|10412032|
| setter1/legacy |78,08208|79,05054|4,984375…5,484375|12431360|10416128|
| setter1/stack |36,83567|37,17594|2,3125…2,578125|12472320|10416128|
| read32/legacy |77,00920|78,56869|4,90625…5,484375|12722176|10592256|
| read32/stack |41,96167|42,30428|2,609375…2,9375|12722176|10600448|
| setter32/legacy |74,62502|75,36649|4,8125…5,109375|12713984|10600448|
| setter32/stack |37,19330|37,69911|2,296875…2,546875|12713984|10596352|

CPU — whole direct-child GetProcessTimes user+kernel, wall отдельно, memory columns — максимумы process peaks, не medians ине размер payload. Входят startup/catalog parsing/script compile/owner priming/VM array-index-checksum/native+caller work/normal advances/final oracle/cleanup. PK3 preparation вне measured child. Different existing VM/read/setter/owner workloads не являются control/candidate оптимизации. Их разность не измеряет exclusive VM argument conversion, real Current или isolated native-handler CPU; E0019 bare GAME вычитать нельзя. Full tick/FPS/original equivalence иновое ускорение не заявляются.

Script сохраняет normal actor refs до loop.32owners —32distinct slots, lifetime serials, full records и registry mappings.64native calls/batch, wait0.05 только между batches, normal50ms advances с unchanged budgets, один final marker без per-operation getent/setorigin. Для N65536 —1024batches/1023advances, final logical51150/host52150. Read mask1 чередует stand/prone по owner turn, setter masks5/3 сдвумя args в одном native call без дополнительного read. Mod65521checksum/final masks иполные snapshots всех owners проверены, setter меняет только actorMask ифинально равен 3.

Counted8×N128 имеет 128queries, каждый owner128 или 4calls, priming lookups1/32, marker1 и actual preincrement query time/round-robin slot. Provider validations21/read/18/setter — counts, не CPU contribution. Certificate/entity counts включают VM/workload/setup иразличаются, полные receipt values в[counts](evidence/iteration-0019/counts.json). CPU-quiet выбирает direct unchanged actual Game host ите же pure map/entity predicates, hot observations нулевые. Completion accepted/allowed — derived final script totals, не hidden query counter. Counted facades не добавляют Current calls. E0020 semantic quiet остаётся отдельным executable/config, его `--timing` не CPU mode E0021.

Same deterministic BenchScript(N,actors,mode), pinned source и parameters без VM/config branches дают одинаковые script bytes static source proof, **runtime script hash не записывался**. Whole actual VM/Session/GAME и four-TU/dependency/body proofs сохраняются. Первый root3config build не имел независимого query-time proof и SUPERSEDED до timing. Все accepted configs собраны заново в final/ с counted q.now=50×floor(ordinal/64) и slot assertions, ранние binaries в timing не участвовали.13final private directories удалены,3superseded отдельно. [Source/boundary proof](evidence/iteration-0019/stance-caller-benchmark-boundaries.md) · [Superseded](evidence/iteration-0019/superseded.json)

Strict collector24binary records/36compiler dependencies/34generators/120raw logs и 16protocol negative checks PASS. Malformedtypes/buildID/checksum/time/advance/count/coverage/finalmask, actual exit0 wrong child, unexpected CLI и injected stderr успешного 128querychild отвергаются, failed reports/logs сохраняются. Protocol injections не production failures. WindowsServer26100/CommonKVM/4logicalCPU/8GB/AVX2, MSVC14.52.37025 x86/SDK10.0.26100.0, Python3.15.2; exact inputs/source/generated/commands/buildIDs/deps/binaries в[manifest](evidence/iteration-0019/input-manifest.json). [Protocol](evidence/iteration-0019/protocol.json) · [Итог](evidence/iteration-0019/validation-summary.json) · [Логи](evidence/iteration-0019/component-logs.json)

Из MSVCx86 developer environment/Python3, новые/пустые directories. Extracted original3ATR остаются private иудаляются, commercial bytes не публикуются. Полный рецепт всех configs/counts/regressions и actual commands в[README E0021](evidence/iteration-0019/README.md).

```powershell
$main = 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main'
python tools/tests/run_actor_stance_session_bench_test.py --main "$main" --timing --build-dir build/stance-caller-repeat/cpu-quiet
python tools/tests/benchmark_actor_stance_session.py --binary build/stance-caller-repeat/cpu-quiet/actor-stance-session-bench.exe --main "$main" --output-dir build/stance-caller-repeat/pilot --queries 65536 --pilot-only
python tools/tests/benchmark_actor_stance_session.py --binary build/stance-caller-repeat/cpu-quiet/actor-stance-session-bench.exe --main "$main" --output-dir build/stance-caller-repeat/baseline --queries 65536 --rounds 6
```

Source962e362 unchanged, E0018four-module/config hashes перепроверены в[buildreference](evidence/iteration-0019/production-build-reference.json), нового module build/archive нет. GAME startup/campaign/player lifecycle, actor animation simulation, real Pathfinder иполныйактивныйтик не исполнены. Следующий NGR-0112 — один sampled source-attribution actual native pipeline в steady batch envelope, exact exclusive QPC wall dispatch/stack_arg_expand/invoke/Game/real Current/outside-native/bookkeeping.8AB/BApairs каждой cell с median CPU overhead≤+5% и largest≥6/8, semantic/body/reverse/partition/coverage/provenance обязательны. Stack argument materialization отдельно только 181–184, legacy arguments уже Values иих вычисление остаётся outside-native. Production candidate требует stable native source cost+lifetime proof; INCONCLUSIVE/NO_NATIVE_COST_PROOF не ведёт к бесконечному OTHER дроблению. [Точный план](evidence/iteration-0019/stance-caller-benchmark-boundaries.md)


## Итерация 0020 — Finite actual-native pipeline attribution

E0022 ACCEPTED_NATIVE_REGION_EVIDENCE, NGR-0112 DONE. Родительский коммит `cd93e15d86ba9955b4f0d64aa53a8c9a1e8d24ee`, дерево production-исходников `962e362c161c4392f6a2e8e661cfd87c64a3b680` не изменено. Сохранены восемь workloads E0021: legacy/stack×read/setter×1/32, normal caller, script, N65536, budgets,64-call batches,wait0.05,50ms advances и actual authorities. Получено source evidence, production optimization не выполнена. [Решение](evidence/iteration-0020/decision.json) · [Frozen scope](evidence/iteration-0020/native-pipeline-profile-boundaries.md)

Формальная серия содержит 128 дочерних процессов и 8388608 операций: по 8 AB/BA quiet/profiled pairs для каждой из 8 cells. Порядок cells чередуется, offset меняется от 0 до 7 при period127. Минимальный CPU interval —2,328125 с, pilot16 отдельно имеет статус CALIBRATED. Все восемь median CPU overhead≤+5%, largest category устойчива в 8/8 pairs каждой cell. Current крупнейшая во всех stack cells, outside_native — во всех legacy cells. Current принят как eligible native region для read/setter при 1/32 owners. [Predeclared gates](evidence/iteration-0020/acceptance.md) · [Formal/raw](evidence/iteration-0020/attribution.json) · [Pilot](evidence/iteration-0020/pilot.json)

| Cell | Median paired CPU overhead | Median paired wall delta | CPU overhead range | Largest / stability |
|---|---:|---:|---:|---|
|read1/legacy|-1,33049%|-0,62216%|-5,63003…5,70571%|outside_native,8/8|
|read1/stack|2,39360%|2,79218%|-6,25000…11,36364%|current,8/8|
|setter1/legacy|-2,41826%|-2,24988%|-4,74684…1,81818%|outside_native,8/8|
|setter1/stack|2,89090%|0,83453%|-7,05882…8,17610%|current,8/8|
|read32/legacy|0,01089%|-0,21187%|-10,17442…17,57188%|outside_native,8/8|
|read32/stack|0,80431%|-0,21183%|-2,82486…3,26087%|current,8/8|
|setter32/legacy|-3,13873%|-2,83931%|-5,67010…4,77612%|outside_native,8/8|
|setter32/stack|1,65351%|-0,09512%|-7,10383…7,31707%|current,8/8|

CPU и wall deltas вычислены попарно из whole-child times, исходный разброс сохранён. Диапазон individual CPU overhead составляет−10,17442…+17,57188%. Gate относится к медиане каждой cell, а не к каждой паре. Отрицательный legacy overhead не является speed claim. Whole-child interval включает bootstrap, catalog parsing, script compilation, priming, VM loop/index/checksum, native и caller work, advances, final oracle и cleanup. PK3 extraction выполняется вне child. CPU служит overhead gate, не используется для корректировки QPC или вычисления handler CPU. Max process memory приведена отдельно, экономия payload allocations не заявляется.

| Cell | Max peakWS quiet/profiled, B | Max peak pagefile quiet/profiled, B |
|---|---:|---:|
|read1/legacy|12570624/12570624|10493952/10481664|
|read1/stack|12570624/12570624|10502144/10481664|
|setter1/legacy|12525568/12570624|10489856/10489856|
|setter1/stack|12525568/12570624|10493952/10481664|
|read32/legacy|12808192/12820480|10653696/10674176|
|read32/stack|12820480/12820480|10665984/10686464|
|setter32/legacy|12808192/12820480|10674176/10657792|
|setter32/stack|12808192/12820480|10678272/10682368|

Следующие таблицы показывают median raw QPC в мкс на один selected stance native call. Current агрегирует 21/read и 18/setter function entries, поэтому это не время одного короткого Current callback. Каждый selected64-call batch содержит всех 32 owners по 2 раза либо 1 owner64 раза. Integer partition каждого batch точен, но независимые медианы категорий не обязаны суммироваться в median root.

**stack, raw QPC мкс/selected native call**

| Category | read1 | read32 | setter1 | setter32 |
|---|---:|---:|---:|---:|
|dispatch|1,20534|1,15401|1,26918|1,27144|
|stack_arg_expand|0,11363|0,10148|0,14948|0,13984|
|invoke_self|1,61479|1,54615|1,69549|1,58429|
|game_self|14,15688|14,80079|11,76132|12,15044|
|current|25,74349|24,00990|21,45049|21,06224|
|outside_native|4,67795|4,08389|4,98160|4,47656|
|bookkeeping|2,90241|2,71181|2,36348|2,30334|

**legacy, raw QPC мкс/selected native call**

| Category | read1 | read32 | setter1 | setter32 |
|---|---:|---:|---:|---:|
|dispatch|0,22054|0,23681|0,13490|0,13507|
|stack_arg_expand|0,00000|0,00000|0,00000|0,00000|
|invoke_self|1,68264|1,70412|1,68090|1,73521|
|game_self|13,88707|15,59653|11,49404|13,34316|
|current|23,96311|25,62017|20,91904|22,20103|
|outside_native|42,68304|40,37459|44,94071|42,68479|
|bookkeeping|2,66425|2,63522|2,31615|2,35029|

Median per-pair Current fraction для stack составляет 48,90313…50,74136%, outside_native для legacy —46,45982…54,92739%, bookkeeping —2,81399…5,65018% по raw ticks/total ticks. Это доли instrumented wall, не CPU. Bookkeeping содержит только measured transition windows. Timer/return/compiler edges могут оставаться в соседних source intervals. CPU correction/subtraction не выполняется, экономия 21…25 мкс не обещается.

Legacy typed dispatch получает уже собранные Values: outer branch/fetch остаётся вне span, descriptor-name validation находится внутри measured tail. Whole stack bridge включает receiver/result/STACK_HOST_ARGS allocation, а stack_arg_expand — только actual stack_value_read loop183–184. Это разные domains, разность legacy/stack не равна цене 32→280conversion. Current с вложенными VM/Session/resource/entity/provider validations исключается из Game/invoke self ровно один раз. Current вне Game остаётся в категории Current. Steady public advance исключает first setup и last marker batch. Driver независимо перечисляет eligible/selected ordinals, получая 8 либо 9samples на child.

Physical QPC reads=4×sum(nonbook entry counts), bookkeeping entries=reads/2. На selected64-call batch приходится: legacy/read1537entries/6148reads, stack/read1601/6404, legacy/setter1345/5380, stack/setter1409/5636. Positive maxdepth5/finaldepth0,failures0,monotonic/balanced/partition/coverage PASS. Quiet hooks compile-off, unsampled paths не выполняют QPC/counter/histogram writes. Metadata owner histogram начисляется в bookkeeping только при actual Game accepted1. При отказе input не читается.

Финальные quiet4/profiled4/profiledASan1 fresh composite runs прошли проверку:8 cells N256/period127/offset1 с реальным steady batch1, whole actual22-refusal functional root и clock classifier. Whole22 pin —278Current/16Game/18invoke/341nonbook/1364physical reads, balanced. Этот envelope не входит в steady series. Clock classifier проверяет 4success/backward/failure/negative cases без actual QPC reads и не подменяет measurement clock. Прежние 8 bench/22 caller/336 Game×3 configs/central15-16/resource verifier PASS. [Компоненты](evidence/iteration-0020/components.json) · [8 cell](evidence/iteration-0020/benchmark-regression.json) · [22 caller](evidence/iteration-0020/caller-regression.json) · [336 GAME](evidence/iteration-0020/stance-regression.json) · [Resource gate](evidence/iteration-0020/existing-resource-dependencies.json)

Strict collector проверил 27 binary records,48 compiler dependencies,46 generators,208 raw logs и cleanup15 private contexts — PASS.75 negative checks включают 62 strict schema checks,11native CLI checks и 2real driver failed reports. Инъекции не являются production failures. Generated gsc_fixture.native.c честно указан compiler Source,5 inputs+VM primary имеют exact reverse proof. Self-ID headers, raw sources, dependencies, commands, build IDs и binaries связаны. Окружение: MSVC14.52.37025 x86/SDK10.0.26100.0, WindowsServer26100/CommonKVM/4 logical CPU/8 GB/AVX2, Python3.15.2. [Manifest](evidence/iteration-0020/input-manifest.json) · [Итог](evidence/iteration-0020/validation-summary.json) · [Protocol](evidence/iteration-0020/protocol.json)

Полный рецепт MSVC init/build/pilot/formal/protocol находится в [README E0022](evidence/iteration-0020/README.md). Runner по умолчанию исполняет один composite child. Принятые 4 quiet+4 profiled+1 ASan — дополнительные fresh processes тех же pinned binaries. Verifier запускается после timing:

```powershell
python -B tools/tests/verify_actor_stance_native_profile_protocol.py --repo . --build-root build/native-game-runtime/iteration-0020/final --main "$main" --output build/protocol-repeat.json --scratch build/protocol-repeat-runs --allow-native
```

Source962e не изменён, E0018four-module/config hashes проверены, нового build/archive нет. Full tick/campaign/original equivalence не приняты. [Build reference](evidence/iteration-0020/production-build-reference.json)

NGR-0113 TODO/P1/P3/P6 — отдельный private Scope-redundancy experiment в `R243StanceExactCallCurrent`/known Current. Сначала нужны exact pure dependency/writer/callback proof и differential actual normal-caller cases. Предлагается private validated body. RawCurrent сохраняет имя/identity и entry Scope, все post-callback Scopes остаются. Два callback-free повтора не создают checked capability через callback. Task0, request/nonce/busy/cancelled, reentry/retirement/slot reuse/time/map/resource и stage-aware setter проверяются на actual minted identities. Численные speed/no-regression gates фиксируются до следующего code/timing, затем выполняются E0021 CPU-quiet8 cells/8ABBApairs. При принятии нужны full module build/graph smoke. E0022 wrapper receipt21/18 не охватит direct helper и не переносится молча. Это TODO-гипотеза, production candidate ещё не применён. [Точный следующий план](evidence/iteration-0020/native-pipeline-profile-boundaries.md)


## Итерация 0021 — Private ExactCurrent Scope factor

E0023 принят — **ACCEPTED**, NGR-0113 DONE. Родительский коммит `36eb7831fc845e111321b05988885ad3c3e92788`, control src-tree `962e362c161c4392f6a2e8e661cfd87c64a3b680`, принятый candidate src-tree `eae7fc69f713d46159eed88441b5c9c26d36d975`. Изменён только private Scope factor в `stance-vm.inc`, SHA-256 `d09fb0fd53082bb3981f00e89a4982f0e0f82b56865b7fd360d504d03f3390ee`. Raw Current сохраняет имя, function-pointer identity и входной Scope. Все post-callback guards, порядок prechecks, request-by-value, checking/cancelled и membership-before-dereference сохранены. [Решение](evidence/iteration-0021/decision.json) · [Source/lifetime audit](evidence/iteration-0021/exact-current-boundaries.md)

Финальный differential выполнил 36 actual normal-API guard scenarios на control/candidate: canonical4+semantic-quiet1+ASan1 каждой стороны, всего 12 процессов. Все case dictionaries совпали. Проверены полные Actor13376/Sentient152/Entity3128, request bytes, callback order/count/typed arguments/results/errors и stage-aware setter contract. Единственное cross-process исключение — ASLR pointer Entity.targetname в bytes2548…2551. Внутри каждого run полный raw Entity oracle сохраняется; остальные bytes не нормализуются. Semantic quiet включает observations и не является performance CPU-quiet.

Прежний actual benchmark прошёл по 6 процессов каждой стороны, результаты и внешние callback counters равны. Old22caller/336GAME каждый в 3 configs, central15 suites/16 runs и resource dependency verifier PASS. Dev parser slot/schema/full-state oracle исправлены до timing, ранние результаты SUPERSEDED. Все 6 финальных differential configurations собраны заново. Полный каталог R43–R57 не объявляется пройденным по reduced-model tests. [Exact differential](evidence/iteration-0021/exact-components.json) · [Полная reference](evidence/iteration-0021/exact-reference-cases.json)

Performance использует actual E0021 CPU-quiet на 8 cells legacy/stack×read/setter×1/32, N65536. Сохранены ScriptBytes, resource inputs, начальные состояния, budgets,64native calls/batch,wait0.05,normal50msadvances и compiler configuration. Formal128 children/8388608 operations:8 AB/BA pairs каждой cell. Pilot16 использовался отдельно, minimum formal child CPU2,1875 с. Собственные тяжёлые jobs завершены до timing.

До patch/timing закреплены независимые gates: каждая stack cell требует median paired CPU delta≤−3% и≥6/8 wins, каждая legacy cell≤+2%, maximum candidate peakWS≤maximum control peakWS+1048576B в каждой cell, каждый child CPU≥1 с. Все semantic/source/ASan/CPU/memory gates PASS, fallback ARCHITECTURAL_ONLY/STRUCTURAL_ONLY не использовался. Pair delta считается как `(candidate_cpu/control_cpu−1)×100%`, медиана берётся по восьми парам. Она не равна отношению независимых median CPU columns. [Predeclared gates](evidence/iteration-0021/acceptance.md) · [Paired/raw data](evidence/iteration-0021/paired.json)

| Cell | CPU control→candidate, мкс/op | Median paired CPU delta | Wins | Wall control→candidate, мкс/op | CPU delta range |
|---|---:|---:|---:|---:|---:|
|read1/legacy|82,25441→79,27418|-5,42902%|7/8|83,74889→82,00124|-13,82716…2,92398%|
|read1/stack|44,10744→41,60404|-5,48048%|7/8|44,91554→42,50208|-11,70213…4,00000%|
|setter1/legacy|82,85046→81,89678|-0,72886%|4/8|84,47773→83,01194|-8,95954…5,15152%|
|setter1/stack|40,41195→37,43172|-8,18027%|7/8|40,69408→38,08535|-11,69591…6,25000%|
|read32/legacy|83,08887→78,79734|-6,27986%|7/8|83,99671→81,14407|-12,65207…4,37318%|
|read32/stack|44,34586→41,00800|-7,56757%|8/8|45,21702→41,39050|-11,34021…-1,80723%|
|setter32/legacy|76,53236→73,31371|-2,60586%|7/8|77,62539→74,83782|-8,74636…4,26829%|
|setter32/stack|39,57748→35,88200|-5,97871%|8/8|39,74936→36,57929|-15,38462…-2,97619%|

Измерен whole-child GetProcessTimes user+kernel CPU; wall и peakWS/pagefile сохранены отдельно. Включены startup/catalog parsing/script compilation/priming/VM array-index-checksum/native caller work/advances/final oracle/cleanup, PK3 preparation вне child. Individual paired CPU range−15,38462…+6,25% оставлен видимым. Stack выигрыш 5,48048…8,18027% относится к этому component workload, не к полному активному SV тику, FPS или original performance equivalence. Legacy medians отрицательны, но setter1 имеет 4/8 wins и принимается по своему no-regression gate. Memory columns — максимумы process peaks, экономия payload allocations не заявляется.

| Cell | Max peakWS control/candidate, B | Max peak pagefile control/candidate, B |
|---|---:|---:|
|read1/legacy|12468224/12472320|10416128/10395648|
|read1/stack|12419072/12472320|10412032/10420224|
|setter1/legacy|12468224/12476416|10424320/10424320|
|setter1/stack|12468224/12431360|10420224/10416128|
|read32/legacy|12718080/12713984|10600448/10608640|
|read32/stack|12718080/12722176|10612736/10600448|
|setter32/legacy|12718080/12726272|10596352/10604544|
|setter32/stack|12718080/12726272|10612736/10596352|

E0022 profiler compatibility прошла 9 процессов. Logical Current boundary объявлена явно: raw Current включает entry admission, validated helper на Exact path не включает Exact prechecks. Raw-local bypass исключает двойной wrapper entry; реальные raw guards и callback identities сохраняются. Positive logical entries21/18, whole22 receipt278Current и physical-QPC/partition/reverse/quiet-off/ASan gates PASS. Это совместимость наблюдаемости, **нового profile timing нет**. Новая mixed boundary делает старые raw E0022 durations несопоставимыми; уменьшение wrapper count не считается ускорением. [Profiler compatibility](evidence/iteration-0021/profiler-compat.json)

Полная MSVC x86 сборка WolfSP/GAME/CGAME/UI и bounded ENGINE/GAME graph smoke PASS. Receipt1/nodes199/links2234/BeginRefs20,target_status2 сохранены, продолжение отказало по прежнему maps/_load:51, Session не started. Parent HEAD metadata в graph report отделена от фактически пересобранного candidate runtime. Full campaign/tick не принят. [Build](evidence/iteration-0021/build-manifest.json) · [Graph](evidence/iteration-0021/graph-smoke.json)

Strict collector:36 binary records,84 compiler dependencies,73 generators,240 raw logs,24 final private resource directories удалены. Ещё 3 superseded dev contexts удалены отдельно.69 negative checks =55 structural+6 differential+5 CLI+2 real driver failures+1 source gate, PASS. Original resources остаются private, публикуются только metadata/hashes. Component logs сохраняют UTF-8 или lossless zlib+base64 с объявленным encoding и raw SHA/length, VM snapshots закреплены через `.gitattributes -text` для сохранения CRLF SHA. [Итог](evidence/iteration-0021/validation-summary.json) · [Protocol](evidence/iteration-0021/protocol.json) · [Manifest](evidence/iteration-0021/input-manifest.json)

Архив `CODPORT-SP-native-game-runtime-E0023-windows-x86.zip` root создаёт после публикации с фактическим SOURCE_SHA, module hashes, config, +set и manual gameplay checks, без коммерческих ресурсов. На момент этой записи создание архива не подтверждается. SHA архива и source/archive receipt фиксируются в outputs JSON/report вне Git. Следующий запуск сначала восстанавливает packaging при отсутствии receipt, затем продолжает NGR-0201. [Воспроизводимые команды и модули](evidence/iteration-0021/README.md)

Следующий NGR-0201 TODO — bounded native-on, warmed same-tick Look YAW_LIMITS→ActorLookApply→existing Core dense2078 baseline. Нужен новый exact ActorLookApply replay на actual Look arithmetic/header, с independently verified dense branch,64-byte Look oracle, неизменными 2078 node/notify/name cells, callback/refusal/reset/revision/lease и cleanup. Clone/pool/allocation/copy/dense validation/import costs считаются отдельно до CPU/wall/memory repetitions. Простой whitelist ActorLookApply не предлагается: нынешний Apply пишет live64-byte lookCells до final fence и может нарушить rollback. Look cost ещё не измерена, SETANIM dense numbers не являются прогнозом. P2 patch в E0023 не выполнялся. [Следующий bounded scope](evidence/iteration-0021/exact-current-boundaries.md)


## Итерация 0022 — State-only Look YAW_LIMITS baseline

E0024 принят как **ACCEPTED_COMPONENT_BASELINE**. Итерация 0022/NGR-0201, parent `01b285ac34c17784d1d95193b9196d63ff87a5ad`, production src-tree `eae7fc69f713d46159eed88441b5c9c26d36d975` не изменён. Исполняются actual GenericTransaction/Core, ActorLookApply и whole MSVC-x86 Look kernel на полных GAME layouts и original ATR2078/5 clips. Native-on, unmounted, warm same-tick YAW_LIMITS с ready0 действительно достигает dense branch, без forced native-off. Это baseline одной revision, не production candidate и не speed claim. [Решение](evidence/iteration-0022/decision.json) · [Критерии](evidence/iteration-0022/acceptance.md) · [Source boundaries](evidence/iteration-0022/look-limits-boundaries.md)

24 cases прошли canonical4/CPU-quiet1/MSVC x86 ASan1 с пустым stderr. Tiny benchmark N128 проверен для 1/32 owners в каждой из 3configurations. Direct C1AL14_Limits проверен при четырёх caller rounding modes с masked exceptions, literal Look64, count0, точным x87 control word и MXCSR, включая sticky flag. Это **только direct kernel FP proof**. Outer Look admission, весь transaction под всеми FP modes и x87 status/register-stack equivalence не приняты.

Happy-state oracle проверяет все 2078 numeric nodes побитово, полный notify object, все 2078 логических name cells через ActorGenericName, initialized owned prefix и остальное record/Actor/Sentient/Entity состояние. Unowned name capacity tail не сравнивается и не обнуляется как output. Имеются non-empty name/notify sentinels. Восемь fault types на callback1/2 сохраняют source-faithful order: callback1 revision bump может быть принят, lease/map mutations выявляются на final fence. Reset законно уничтожает live tree, выдуманный rollback внешнего reset не требуется. Cleanup stages/command pointers/owned triples проверены. [Final components](evidence/iteration-0022/components.json)

Первый pilot N20000 дал CPU0,796875/1,046875 с для 1/32 owners. Он сохранён как CALIBRATION_TOO_SHORT и не входит в formal verdict. Новый fixed N50000 прошёл отдельную calibration: CPU1,828125/3,125 с. Formal12 последовательных children,6samples каждой cell, всего 600000 operations. Порядок 1/32 owners чередуется, собственные тяжёлые jobs завершены до timing.

GetProcessTimes user+kernel CPU, отдельные wall/peakWS/pagefile относятся ко всему child. Входят parsing/construction/setup/prime, request formation, loop/checksum, полный final2078-state oracle, отдельный follow-up Acquire/reconciliation и cleanup. PK3 extraction выполняется до child. Это не isolated handler или clone CPU. Memory columns — максимумы process peaks, не medians и не размеры clone payload. Разные 1/32-owner workloads не являются A/B кандидата и не доказывают ускорение.

| Owners | CPU median, мкс/op | Wall median, мкс/op | CPU child range, с | Max peakWS, B | Max peak pagefile, B |
|---|---:|---:|---:|---:|---:|
|1|40,000000|41,057941|1,9375…2,1875|10731520|16101376|
|32|60,937500|62,533498|2,9531…3,2031|24530944|24514560|

Данные и calibration — [Formal/raw data](evidence/iteration-0022/baseline.json) · [Short pilot](evidence/iteration-0022/pilot-too-short.json) · [Final calibration](evidence/iteration-0022/pilot.json)

Counted companion N128 на 1/32 owners подтвердил steady native-on dense route. На accepted operation наблюдались следующие requests/calls. Allocation/copy counters учитывают только явные interposed вызовы, не compiler assignments, memset, assembly stores или весь физический memory traffic. Requested validation rows2078 — аргумент проверки, не счётчик физических чтений.

| Наблюдение на accepted hot-loop operation | Значение |
|---|---:|
| Successful malloc / non-null free |3 /3|
| Requested allocation bytes |17088|
| Clone copy / pool hit / pool miss |124840 B /1 /0|
| Explicit copy calls / requested bytes |25 /142584|
| Dense validation calls / requested rows |1 /2078|
| Current callbacks |2|
| Loop imports / import rows |0 /0|
| Journal stages / ordinary commits / specialized commits |0 /0 /0|

Explicit copy breakdown: Core snapshots3/17088B, cached MG map1/200B, clone nodes/notify/initialized2-name prefix3/124840B, LookApply4/152B, whole x86 Look kernel14/304B. Сумма 25calls/142584B. Warmed pool hit не означает отсутствие Clone work и не является новым heap allocation. Три free относятся к snapshot allocations, возврат owned triple в pool не является heap free.

Loop imports и journals равны 0. Core revision меняется, prewarmed sparse importedRevision остаётся старой. После loop выполняется один actual Acquire на owner:1 либо 32imports и 2078×owners rows считаются отдельно, но их CPU входит в whole child. Нельзя скрывать это follow-up как бесплатный hit или вычитать unrelated timings ради «чистой стоимости clone». [Counted receipts](evidence/iteration-0022/counts.json) · [Independent cost ledger](evidence/iteration-0022/cost-ledger.json)

Central15 suites/16 runs и SETANIM193+5+3cases в 3 configs PASS. Strict collector:21 binary records,15 compiler dependency manifests,34 generators,73 raw logs,14 final private directories удалены. Ещё 1 superseded dev context удалён отдельно.102 negative protocol checks PASS. Ранний 23-case dev result superseded финальным 24-case source до timing. [Validation](evidence/iteration-0022/validation-summary.json) · [Protocol](evidence/iteration-0022/protocol.json) · [Manifest](evidence/iteration-0022/input-manifest.json) · [Superseded](evidence/iteration-0022/superseded-dev.json)

E0023 archive receipt проверен: `CODPORT-SP-native-game-runtime-E0023-windows-x86.zip`, SOURCE_SHA `01b285ac34c17784d1d95193b9196d63ff87a5ad`,3578404bytes,10files, SHA-256 `25e8d7e4ad09c1bc62956fc3a334dddab9d3f12ea1892dee6051c4c62b58b1c5`. CRC и module hashes подтверждены, packaging recovery не требуется. Это предыдущая accepted сборка с тем же src-tree eae7fc69, нового module build/archive E0024 нет. [Проверенный receipt](evidence/iteration-0022/prior-build-receipt.json) · [Build reference](evidence/iteration-0022/production-build-reference.json)

Следующий NGR-0202 — отдельный private64 proposal proof только для m.frame0/YAW_LIMITS, существующего native-on same-tick unmounted record. Нужна карта reads/writes/external calls и differential против exact dense baseline при ready0/1 с valid nodes, numeric/refusal/callback1/2/reset/reuse/revision-overflow/owner cases. До final fence live Look64, nodes/notify/names и revision должны оставаться прежними. Proposal защищается range/lifetime guard, после callback нельзя использовать освобождённый tree/notify или старый lease/epoch certificate. Успех публикует только 64bytes и один revision increment после всех проверок.

Первый будущий candidate должен сохранить full-tree validation, MG/resource/frame guards и fallback остальных путей, а также прежний stale importedRevision и отдельный follow-up Acquire. ActorXAnimAcceptMetadata не добавляется автоматически. Наивный direct whitelist ActorLookApply остаётся отвергнутым подходом: current Apply пишет live Look64 до callback2/final fence и может нарушить rollback. Public ABI/shared kernels/client/original GSC и simulation50 мс/20 Гц не меняются. Full Look VM/Session/source broker, active Step/pose/Face/MG/notetrack находятся вне этого baseline. Production patch в E0024 не выполнялся. [Точный private64 proof scope](evidence/iteration-0022/look-limits-boundaries.md) · [Воспроизведение](evidence/iteration-0022/README.md)


## Итерация 0023 — private64 proposal proof

Runtime proof E0025 имеет решение **ACCEPTED_BOUNDED_PROPOSAL_PROOF**, NGR-0202. Parent `c5c82906eb58de6b4c63b457a62259c288f074c3`, production src-tree `eae7fc69f713d46159eed88441b5c9c26d36d975` не изменён. Это test-only dense/proposal overlay actual Core, не production patch и не performance experiment. Финальный collector PASS, production_ready=false. Принят только bounded proposal proof, production implementation не готова к публикации. [Runtime proof](evidence/iteration-0023/proof.json) · [Predeclared acceptance](evidence/iteration-0023/acceptance.md)

Проверяется private64 proposal только для existing native-on same-tick unmounted/non-detached record, frame0/YAW_LIMITS. Full-tree validation, MG/Face/resource guards и прежний final-fence order сохраняются. Captured node/notify/name ranges остаются private даже после reset/retire внутри callback; отдельный proposalStage/proposalBytes защищает весь workspace/header, а не только Look64. Borrowed stage pointers отсоединяются перед cleanup, borrowed triple не освобождается и не возвращается в pool. На успехе публикуются только 64bytes Look и один revision increment после всех проверок. Pointer preservation — намеренное архитектурное отличие от dense replacement, не byte-identical header equivalence.

Контракт ограничен single GAME owner thread и legal public mutation APIs с busy/revision/cancellation. Независимая source-карта проверенных writers не нашла public route, меняющий private generic bytes в обход этих guards. Это bounded map, не универсальная гарантия для любого будущего writer. Raw mutations private nodes/notify/names/header без revision лежат за этим контрактом. [Source/lifetime/privacy boundaries](evidence/iteration-0023/private-look-proof-boundaries.md) · [Public writer map](evidence/iteration-0023/public-writer-map.md)

Собраны 6 configurations: control/proposed×canonical/CPU-quiet/ASan.12 fresh functional children —canonical4/quiet1/ASan1 каждой стороны — выполнили по 24 inherited+32 new cases. Во всех 12 результатах 31 permitted-API case совпали по semantic return, callback order/count и digest. Pointer/clone/privacy architecture facts закреплены отдельно. Один raw_private_writer_counterexample намеренно различает dense и shallow proposal и принят только как expected divergence, не как разрешённое API поведение.

Finite cases включают ready0/ready1, numeric/refusal/no-op limits, callback1/2 revision/reset/retire/reentry/privacy, foreign runtime/catalog/lease, missing owned ranges, tree/frame guards, fallback paths и all32. Callback1 revision bump может быть принят по исходному порядку snapshot. Slot-reuse fault проверяет generation/serial mutation, **не** полный delete/recreate lifecycle. resource_guard отказывает на Build с 0 callbacks; это не доказательство active-resource acquisition. Full outer LookInvoke, VM/Session, Face/resource authorities E15, campaign и полный SV тик остаются за scope. [Финальный differential report](evidence/iteration-0023/proof.json)

Canonical reports прошли 406 typed negative checks, по 203 для control и proposed. Ещё 12 actual native CLI invocations вернули exit2 с пустыми stdout/stderr: unexpected argument и unsupported benchmark128/1 для каждой из 6 builds. Central15 suites/16 runs PASS. Protocol fault injections проверяют validation gate, не являются production failures. Source/reverse/compiler/binary/resource provenance и cleanup приняты финальным collector. [Central](evidence/iteration-0023/central.json) · [Resource gate](evidence/iteration-0023/central-resource-dependencies.json)

CPU/wall/peak-memory функциональных процессов сохранены только как run metadata. Конфигурационное имя CPU-quiet и flag `--timing` не превращают finite proof в benchmark. Новый executable не поддерживает benchmark CLI. Не было CPU performance experiment, comparative speed acceptance, новой DLL или zip. E0024 whole-child baseline сохраняет свой прежний scope, его число нельзя вычитать из E0025 functional run ради clone cost или ускорения.

Следующий NGR-0203 требует отдельного acceptance.md **до** production patch/timing. Нужны адаптация generator к actual production source-patched Core и exact implementation/source/reverse/semantic/ASan/privacy/import gates и заранее объявленные численные per-cell CPU/wins/memory thresholds с reject/restore правилом. Native-on1/32-owner A/B выполняется с fixed N после pilot≥1CPU с каждого child,8 AB/BA pairs каждой cell. Наивный direct whitelist не разрешён. Full four-module build, bounded graph и archive выполняются только для принятого production изменения. Этот bounded proof сам не является blanket approval такого patch или speed claim. [Воспроизводимые команды](evidence/iteration-0023/README.md)


Финальный collector PASS:21 записей бинарников,6 proposal compiler dependency manifests и 9 central dependency manifests,62 raw log records.8 final private resource contexts удалены. Отдельно сохранены 5 superseded dev builds и 4 dev contexts, они не входят в принятую приёмку. Input manifest связывает proof.json builds[].inputs с final/intermediate manifests, actual compiler commands, всеми compiler inputs и hashes. Отдельный несуществующий generated manifest здесь не предполагается. [Validation](evidence/iteration-0023/validation-summary.json) · [Decision](evidence/iteration-0023/decision.json) · [Manifest](evidence/iteration-0023/input-manifest.json) · [Superseded](evidence/iteration-0023/superseded-dev.json)


## Итерация 0024 — production Look64 staging

E0026 **ACCEPTED**, NGR-0203 DONE. Parent `5b08f2e37e083799553437326b48bf6c88087058`, control src-tree `eae7fc69f713d46159eed88441b5c9c26d36d975`, принят candidate `f0c1edaf5900c40a11e7094f2b9f03e78fa92554`. Native-on ready0 same-tick unmounted YAW_LIMITS исполняет actual production Transaction/Core/LookApply и whole MSVC x86 kernel с original ATR2078/пятью clips. Control построен до patch, candidate — из actual source. Прежний overlay не подменяет production. Semantic/count/formal/full-build/graph/collector gates PASS. [Критерии до patch/timing](evidence/iteration-0024/acceptance.md) · [Source proof](evidence/iteration-0024/production-source-body-proof.json) · [Решение](evidence/iteration-0024/decision.json)

До timing прошли 16 actual-source builds и 26 semantic children — proof12, tiny benchmark8, прежний SETANIM6. Все 31 permitted-API return/order/digest совпали, raw private-write counterexample сохранил ожидаемое различие. Canonical/quiet/ASan, central15/16 и final counted4 PASS. Бounded API/writer и pointer-observability ограничения прежние, generation/serial fault не подтверждает full recreate, resource Build refusal не подтверждает late active-assets path. [Control](evidence/iteration-0024/components-control.json) · [Candidate](evidence/iteration-0024/components-candidate.json) · [Before timing](evidence/iteration-0024/before-timing.json)

N100000 закреплён отдельным pilot до formal. Формальная серия выполнила 3200000 операций в 32 последовательных children, восемь AB/BA пар каждой 1/32-owner cell. Minimum child CPU — 2,5 с. Paired delta рассчитывается для каждой пары, затем берётся median восьми deltas, а не отношение независимых CPU medians. Заранее закреплённый gate каждой cell — CPU delta≤−3%, ≥6/8 wins и maximum candidate peakWS/pagefile≤control maximum+1 MiB. Все performance gates PASS, альтернативный ARCHITECTURAL_ONLY не выбран.

| Owners | CPU control→candidate, мкс/op | Median paired CPU delta | Wins | Wall control→candidate, мкс/op |
|---|---:|---:|---:|---:|
| 1 | 39,843750→27,890625 | −31,291349% | 8/8 | 40,886315→28,367770 |
| 32 | 56,953125→35,468750 | −36,062599% | 8/8 | 58,337786→36,550112 |

| Owners | Paired CPU delta range | Max peakWS control→candidate, B | Max pagefile control→candidate, B |
|---|---:|---:|---:|
| 1 | −34,843206…−25,431034% | 10731520→10534912 | 16101376→15839232 |
| 32 | −40,935673…−33,006536% | 24530944→24358912 | 24514560→24252416 |

Raw samples и обе формы CPU/memory summary сохранены в [paired report](evidence/iteration-0024/paired.json). Memory columns — максимумы process peaks, не payload savings или medians. Разброс VPS не скрыт, все 16 пар дали меньший candidate CPU.

GetProcessTimes user+kernel CPU, отдельные wall/peakWS/pagefile относятся ко всему child. Входят parsing/setup/prime/request formation/loop/checksum/full final oracle/follow-up Acquire/import/cleanup, PK3 extraction вне child. Это component gain в указанном workload, не isolated handler/Clone CPU, full tick, FPS или original performance equivalence.

Final counted companion подтвердил на операцию Clone0 против1 и 23 explicit copy requests/17808 B против25/142584 B. Три snapshot allocations/17088 B, 2078 requested validation rows и два callbacks сохранены. В loop нет imports, follow-up Acquire/reconciliation сохранён отдельно и входит в whole child CPU. Explicit counts не включают весь compiler traffic, requested rows не являются физическими reads. Прежний counted driver report из-за postcheck Path/hash ошибки — superseded, не отказ production candidate.

Полная четырёхмодульная MSVC x86 сборка PASS, обе actual copied .inc и emitted GAME dependencies соответствуют candidate source. Bounded graph exit0 сохранил receipt1/nodes199/links2234/BeginRefs20/target2 и maps/_load:51 refusal/noSession, full campaign не принят. Collector — 35 binary records, 26 dependency manifests, 71 generators, 119 raw log records, 21 final private contexts cleanup. Protocol — 574 typed checks, 4 actual CLI refusals и 2 real driver failures до assets. Два superseded reports и contexts отдельно. [Итог](evidence/iteration-0024/validation-summary.json) · [Counts](evidence/iteration-0024/counts.json) · [Manifest](evidence/iteration-0024/input-manifest.json) · [Graph](evidence/iteration-0024/graph-smoke.json)

Archive E0026 создаётся после source publication с actual SOURCE_SHA, source/archive receipt/hash сохраняются в outputs. Неизвестный commit/archive hash не задаётся. Следующий NGR-0204 отдельно исследует actual consumer/cost/certificate boundary follow-up import, не внедряя automatic AcceptMetadata. [Build](evidence/iteration-0024/build-manifest.json) · [README и CLI](evidence/iteration-0024/README.md)


## Итерация 0025 — metadata/import map и cost proof

E0027 **ACCEPTED_BOUNDED_IMPORT_EXPERIMENT**, NGR-0204 DONE. Parent `2bd1c3f3ede2678336942ecbb159e3c69820be59`, production src-tree f0c1edaf неизменён. Обе стороны одной revision исполняют Look→Acquire, experimental capture/postvalidation wrapper находится вне Core и включает собственную стоимость. Это не production candidate, production_ready/production_speed_claim=false. [Критерии](evidence/iteration-0025/acceptance.md) · [Consumer map](evidence/iteration-0025/import-consumer-map.md) · [Решение](evidence/iteration-0025/decision.json)

Финальные primary/supplementary semantic/ASan/source/count gates пройдены до formal. Pilot N50000 дал CPU4,40625/1,421875/4,984375/1,984375 с и закрепил N. Formal PASS/EXPERIMENT_MEASURED:32 children/1600000 операций,8 AB/BA пар каждой 1/32-owner cell, minimum child CPU1,34375 с. Численного production speed gate в этом proof нет.

| Owners | CPU control→experiment, мкс/op | Median paired CPU delta | Lower experimental CPU | Wall control→experiment, мкс/op |
|---|---:|---:|---:|---:|
| 1 | 92,968750→30,781250 | −67,633229% | 8/8 | 94,086953→31,446634 |
| 32 | 109,843750→38,593750 | −66,328089% | 8/8 | 110,768951→39,127563 |

| Owners | Paired CPU delta range | Max peakWS control→experiment, B | Max pagefile control→experiment, B |
|---|---:|---:|---:|
| 1 | −70,945946…−65,084746% | 16371712→16375808 | 28618752→28622848 |
| 32 | −68,975904…−61,414791% | 30699520→30699520 | 37072896→37072896 |

Whole-child GetProcessTimes user+kernel CPU и отдельные wall/peak memory включают bank parsing/setup/prime/request formation/loop/checksum/full sparse+dense oracle/cleanup, PK3 extraction вне child. Control не оплачивает experimental capture/postvalidation, experiment включает эти checks. Paired delta median не равен отношению независимых medians, все samples сохранены. Измеренное различие относится к обёртке и defined workload, не production speedup, целому consumer или full SV tick. E0026 baseline из другого workload не вычитается для получения «чистой цены Acquire».

Counted companion наблюдает реальные Acquire entries/import attempts/completed imports/iterations. В warmed workload обе стороны делают один Acquire на операцию, control проходит 2078 import-loop iterations и один completed import, experiment использует guarded retag и не проходит import loop. Control ledger —12491 explicit copy requests/67680 B, experiment —23/17808 B. Дополнительные12468 requests выводятся из шести четырёхбайтовых finite checks каждого из2078 nodes. Это source requests, не весь compiler/physical memory traffic и не CPU attribution. Full Look validation2078, snapshot allocations3/17088 B и callbacks2 сохраняются.

Primary18 и edge4 cases прошли по12 functional children,12 actual-source builds, canonical/quiet/ASan, tiny12/CLI12 и central15/16 PASS. Collector —31 binaries/22deps/91generators/133rawlogs/17final contexts cleanup,15 contexts с48 original resources. Четыре superseded reports/contexts отдельно. [Итог](evidence/iteration-0025/validation-summary.json) · [Manifest](evidence/iteration-0025/input-manifest.json) · [Paired/raw data](evidence/iteration-0025/paired.json)

Static call reachability/census не устанавливает firing frequency, новый production этап не принят. Автоматизация фактически PAUSED, 30-minute schedule сохранён. Fresh four-module E0027 compile PASS при unchanged source, experimental wrapper не входит в DLL. Root выполняет post-commit archive/download delivery, authoritative receipts сохраняются в outputs. Новая итерация не запускается, на явном resume первым действием проверить published/source/receipt, а не начинать новое исследование автоматически. [Fresh build](evidence/iteration-0025/build-manifest.json) · [Pause](evidence/iteration-0025/automation-pause.json) · [README и CLI](evidence/iteration-0025/README.md)


## Итерация 0026 — private Look commit proof без timing

E0028 ACCEPTED_BOUNDED_CORE_COMMIT_PROOF, NGR-0205A DONE. Parent `729cf76b2952e41f7abea04a35f13f4ee5983431`, production src-tree f0c1edaf неизменён. Нового performance candidate, AB/BA timing или numerical speed acceptance в этом proof нет. CPU/wall/memory functional children сохранены только как diagnostics; E0027 formal measurement не повторяется и не переносится на новый helper. Production_ready/production_speed_claim=false. [Решение](evidence/iteration-0026/decision.json)

Четыре actual-source builds и 10 fresh functional children PASS: canonical×4 и MSVC x86 ASan×1 каждой стороны. Каждый child выполнил 33 cases — 18 primary, 4 edges и 11 новых seams, всего 330 case executions. Полные dense/sparse state, tree counters/clocks/generations, real consumer outcomes и 10 независимых полных notify packet comparisons совпали. Revision differences не нормализовались. Proposed child выполнил 60 helper calls, 48 forwards и 60 callback-free returns; это proof counters, не CPU gain. [Proof](evidence/iteration-0026/proof.json)

Generated overlay ставит private helper после final fences рядом с Look64/revision publication, используя actual Core snapshot после callback1. Descriptor через callback не переносится, outside-Core wrapper отключён у обеих сторон. Сохраняются identity/full lease/importChecked/closure/command/topology/MAX и fallback/refusal guards. Stale numeric/registration state, callback Acquire/publication, cold owner, callback1 revision bump, MAX−1/MAX/serial/pose, отрицательные flags и Look→Look→SETANIM→Look проверены. Production helper этим не внедряется. [Source boundary](evidence/iteration-0026/integration-boundary.md)

Source-chain proof PASS во всех четырёх final build directories, по 217 source bridges каждой. Collector PASS — 19 binary records, 13 dependency manifests, 45 generator manifests и 46 raw log records. Все 6 final private contexts удалены: 4 proof contexts с 48 original resources каждый и 2 central contexts. Central 15 suites/16 runs PASS. Два superseded tooling attempts и один их private context учтены отдельно; compile observer injection и packet parser исправлены до final, не через normalization oracle. [Итог](evidence/iteration-0026/validation-summary.json) · [Manifest](evidence/iteration-0026/input-manifest.json) · [Source chain](evidence/iteration-0026/source-chain-proof.json) · [Superseded](evidence/iteration-0026/superseded-attempts.json)

Применяется verified E0027 full-module source/build reference, archive CRC и четыре module hashes PASS. Новый GAME build, graph run и archive не выполнялись, прежний runtime smoke сохраняет свою границу. После явного resume автоматизация ACTIVE с периодом 30 минут. [Build reference](evidence/iteration-0026/production-build-reference.json) · [Receipt](evidence/iteration-0026/prior-build-receipt.json) · [Resume](evidence/iteration-0026/automation-resume.json)

Архивная cost-проверка нашла 30 вызовов YAW_LIMITS в 285 выбранных тиках, 29 тиков с ненулевым числом вызовов; вся историческая последовательность содержит 2278 logical ticks. Historical attributed time — 0,027261 мс instrumented QPC scope time на выбранный тик, не GetProcessTimes CPU. Это другой instrumented build и смещённая выборка, не текущая frequency/import causality. E0027 CPU нельзя умножать на 30/285 ради full-tick saving. Следующий приоритет пересматривается по aggregate native/ownership cost и фактической частоте, без автоматического Look patch. [Historical ranking/raw CSV provenance](evidence/iteration-0026/historical-cost-priority.json)

| Исторический native | Instrumented QPC scope, мс на выбранный тик |
|---|---:|
| geteye | 1,200748 |
| setanim | 0,950693 |
| getclosestenemysqdist | 0,545838 |
| playsound | 0,465724 |
| setlookatyawlimits | 0,027261 |

Таблица направляет переоценку следующего приоритета. Она не устанавливает текущую CPU-стоимость или причинность последующего import. [Воспроизводимые команды proof](evidence/iteration-0026/README.md)


## Итерация 0027 — GETEYE snapshot backend experiment

E0029 ACCEPTED, NGR-0114 DONE. Parent `cbf730dab5f914e8b3a469a635d28ebc18bfaa4a`, control src-tree f0c1edaf, actual candidate `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a`. Только два ActorEyeSnapshots CRT boolean comparisons заменены существующим R242ExactATRBytesEqual. Полные Actor13376/Entity3128, padding, шесть predicates успешного caller и все guards сохраняются. Header/backend не менялся. [Predeclared acceptance](evidence/iteration-0027/acceptance.md) · [Source](evidence/iteration-0027/candidate-source.json)

Шесть actual-source builds дали 12 functional children, по canonical×4, semantic quiet×1 и MSVC x86 ASan×1 каждой стороны. Каждый исполнил 834 cases, всего 10008 case executions. Tiny18 включают 12 counted path checks и 6 CPU-quiet zero-observation checks; central15 suites/16 runs PASS. Результаты, FP/provider/buffer/refusal/mutation semantics и пути counters совпали. Exhaustive per-byte/guard-page/backend proof повторно не запускался: reused unchanged E0018 evidence, 5 focused children. Свежие 834 cases покрывают выбранные mutations, не каждый байт всех GAME объектов. [Control](evidence/iteration-0027/components-control.json) · [Candidate](evidence/iteration-0027/components-candidate.json) · [Differential](evidence/iteration-0027/differential.json) · [Reuse boundary](evidence/iteration-0027/reused-exact-proof.json)

Pilot6 children N1000000, minimum CPU6,53125 с, закрепил workload до formal. Formal48 children/48000000 операций, 8 alternating AB/BA пар каждой face/turret/unmounted route, minimum child CPU6,0625 с. Median paired CPU deltas — −51,594552/−52,194071/−45,528431%, все24 пары дали меньший candidate CPU. Каждая route прошла≤−3%, ≥6/8 wins и maximum peakWS/pagefile≤control maximum+1MiB; ARCHITECTURAL_ONLY не использован. GetProcessTimes user+kernel CPU относится ко всему child с setup/hotloop/checks/cleanup, wall и process peaks измерены отдельно. Это accepted component gain, не полный SV тик, FPS или original performance equivalence. [Paired data](evidence/iteration-0027/paired.json) · [Независимый пересчёт](evidence/iteration-0027/paired-independent-summary.json)

Полная WolfSP/GAME/CGAME/UI MSVC x86 сборка PASS, actual/copied Generic+Look+exact-header inputs и emitted GAME dependencies связаны с candidate. Bounded graph exit0 подтвердил receipt1/nodes199/links2234/BeginRefs20/target2 и прежний maps/_load:51 continuation refusal/noSession. HEAD:src до commit обозначал control, runtime_build_source явно связан с candidate. Collector —19 actual compiler dependency records,31 generator manifests,1123 distinct current compiler/SDK inputs и124 lossless raw logs;2 private original-resource contexts удалены. Rejected/superseded attempts в этой итерации нет. [Итог](evidence/iteration-0027/validation-summary.json) · [Build](evidence/iteration-0027/build-manifest.json) · [Graph](evidence/iteration-0027/graph-smoke.json)

| Route | CPU control→candidate, мкс/op | Median paired CPU delta | Wins | Wall control→candidate, мкс/op |
|---|---:|---:|---:|---:|
| face | 13,9765625→6,6796875 | −51,594552% | 8/8 | 14,11549775→6,77057225 |
| turret | 13,0859375→6,2265625 | −52,194071% | 8/8 | 13,28142440→6,29467075 |
| unmounted | 13,5234375→7,3437500 | −45,528431% | 8/8 | 13,69637660→7,44990935 |

Median paired CPU delta вычислен по восьми парным deltas, не как отношение независимых CPU medians. Median paired wall deltas face/turret/unmounted —−50,994506/−51,848482/−45,416874%. Все samples и order сохранены, виртуализация не устранялась математической коррекцией. Whole-child CPU включает setup/hot loop/exact checks/cleanup; underlying matrix/provider/resource/clock/VM fixtures не превращаются в полный gameplay pipeline.

| Route | Max peakWS control→candidate, B | Max pagefile control→candidate, B |
|---|---:|---:|
| face | 9875456→9875456 | 5394432→5390336 |
| turret | 9871360→9871360 | 5394432→5394432 |
| unmounted | 9875456→9875456 | 5394432→5390336 |

Memory columns — максимумы process peaks. Структуры и allocations не уменьшались, отличие одной process page не является payload saving. Minimum formal CPU6,0625 с выше predeclared1с. Новая full-module сборка принята, qagamex86.dll3973120B SHA256 `003b66342c7d230549c16b6f8d50f580402c354c64a76b173c143b5c8b14799d`, прочие module/config/+set hashes в build manifest. Candidate graph bounded, не full campaign/player или active tick. Archive E0029 создаётся после publication с actual SOURCE_SHA/receipt; speed claim ограничен указанными component workloads. [Воспроизведение](evidence/iteration-0027/README.md)


## Итерация0028 — actual GETEYE→FACE composition proof

E0030 ACCEPTED_BOUNDED_GETEYE_FACE_COMPOSITION_PROOF, NGR-0115A DONE. Parent `0037fa2d2f96dfc3ca5a4308a6859b28c3a26fbc`, production src-tree5aee unchanged. Native/dense modes сравнивают numeric semantics одного actual source, не новый revision gain. Performance experiment отсутствует; functional CPU/wall/memory — diagnostics. Semantic-quiet имеет нулевые observation counters, но сохраняет functional/fault/oracle machinery и не является готовым CPU benchmark. [Решение](evidence/iteration-0028/decision.json)

Три actual-source builds и6 fresh children — canonical4/semantic-quiet1/MSVC x86 ASan1 — прошли по21 cases, всего126 case executions. Получены312 exact native/dense matches,312 generic-owned FNV checks,18 immediate same-world retry matches и6 animation-sensitive receipts, tracked allocations0 и пустой stderr. Все semantic/layout/domain/animation/case records совпали между шестью children, кроме SOURCE и observation counters; counted/ASan counters совпали, semantic-quiet counters нулевые. [Components](evidence/iteration-0028/components.json)

Original104-bone assembly запрашивает TAG_EYE77, native cold plan строит9 ancestor rows; численная проверка всех104 bones не заявляется. Warm и placement-only cache hits не resample, actual pose change invalidates/rebuilds, cold owner reconciles2078 ordinals. Actual original ordinal2041/stand_aim_look_left_90 через specialized SET/Core/Acquire меняет matrix и все3 Eye translation words при том же placement; native/dense остаются bit-exact. Metadata допустим только для2 nonzero-interval shuffle roots, static2041 использует законный token0. [Boundary](evidence/iteration-0028/provider-boundary.md) · [Независимый audit](evidence/iteration-0028/final-audit.md)

Setup — SAWorld mode1/specialized Core+journal при реальном ScriptedClockSelected=0, с явно controlled eligibility. Clock accessor читает заранее выбранный private Frame; broad storage/map/FS/outer Current authority остаётся bounded. Pose domain от настоящего Acquire положителен (наблюдался71), не обязан равняться1: Destroy/Retire сохраняет историю, reinit увеличивает counter. Manual pose write и defensive-zero runtime test отсутствуют, production zero guard сохранён.

Generic read check — in-process FNV64 по32 Generic headers/nodes/notify/initialized name prefixes, включая pointer bytes внутри одного process. Это не exact whole GAME/Actor/Entity/Sentient comparison и не ASLR cross-process oracle; native cache memoization вне fingerprint намеренно. Receiver snapshot guards исполняются actual source. Protocol —256 typed negatives,3 actual input-integrity refusals с восстановлением и6 CLI exit2 children с пустыми stdout/stderr. [Protocol](evidence/iteration-0028/protocol-checks.json)

Collector PASS —12 actual dependency records,28 generator manifests,383 distinct current compiler/SDK inputs,90 source-body/compiler bindings (30×3),12 typed layout readbacks и3 SET/Core/Acquire ancestry readbacks. Сохранены63 lossless raw log records. Все5 final private contexts удалены:3 composition contexts по56 original resources и2 central contexts. Отдельно удалены4 asset-helper probe и7 superseded dev contexts;10 dev attempts не входят в final acceptance. Central15 suites/16 runs PASS. [Итог](evidence/iteration-0028/validation-summary.json) · [Manifest](evidence/iteration-0028/input-manifest.json) · [Source chain](evidence/iteration-0028/source-chain-proof.json) · [Superseded](evidence/iteration-0028/superseded-attempts.json)

Original resource set — ATR+47clips+8Foley model/parts entries,56 ресурсов, их archive/header/helper provenance pinned. Payloads находятся только в disposable temp context вне retained build/evidence и удалены; retained metadata не содержит commercial bytes.32 owners делят одну composition, это не scaling32 distinct resources. Численно приняты TAG_EYE77 matrix/eye outputs и9ready native rows, не all104 bones/campaign/fulltick.

Verified E0029 archive/source/CRC/four modules и accepted build/validation hashes PASS, новый module build/archive не выполнялся. NGR-0115B должен отдельно определить hot-loop scope/setup boundaries/counters, true quiet equivalence и CPU/wall/memory методику до первого timing. E0029 component gains и historical QPC ranking не переносить на новую композицию или current gameplay frequency. [Receipt](evidence/iteration-0028/prior-build-receipt.json) · [README/CLI](evidence/iteration-0028/README.md)


## Итерация0029 — true-quiet GetEye/FACE baseline

E0031 ACCEPTED_BOUNDED_GETEYE_FACE_BASELINE, NGR-0115B DONE. Parent `669ea3ec11970a2f851611711f406d8da83741dc`, src-tree5aee unchanged. Baseline_only=true, measured_component_gain/production_speed_claim=false: existing native1/dense0, не новая revisionoptimization. [Protocol](evidence/iteration-0029/acceptance.md) · [Validation](evidence/iteration-0029/validation-summary.json)

Три actual-source builds и6 default functional children×12=72cases PASS, отдельно12 tiny CLI children N128. Counted4/true-quiet1/ASan-quiet1 children не являются новым прогоном старых21cases; frozen E0030 proof126cases/312matches переиспользован отдельно. Protocol —737 typed negatives,2actual input-integrity refusals/restored и9CLI exit2 children. [Components](evidence/iteration-0029/components.json) · [Protocol](evidence/iteration-0029/protocol-checks.json) · [Reused proofA](evidence/iteration-0029/reused-proof-receipt.json)

Один pilot по4cells сN32768 дал minCPU1,578125с≥1,5с, этот общийN фиксирован до formal. Formal32children/16pairs/1048576queries,8AB/BA pairs на owner cell, minCPU1,609375с. Median process CPU native1/dense0 —50,783157/101,089478мкс для1owner и76,055527/132,322311мкс для32owners. Paired native/dense CPU ratios0,49651025/0,58017601 — diagnostics existing modes одного source, не новый optimization gain. Numeric speed/wins/memory-improvement gate не применялся. [Formal/raw samples](evidence/iteration-0029/formal.json) · [Independent summary](evidence/iteration-0029/paired-independent-summary.json)

Actual hot path сохраняет7Current callbacks,17Scope,40buffer и24lease checks наquery. Counted companion —4alloc/4free и50696requestedB; native Acquire/cache/Plan по1, planned rows/import/sample/build0 в warm loop; dense выполняет full sample/build104. Explicit intercepted memcpy requests native60/34676B, dense257/51088B, без C struct assignments/calloc zeroing/minimal checksum extraction и без physical-memory/CPU attribution. Quiet cleanup подтверждают actual retirement/private fields, hot counted balance, ASan и reused E0030 tracked proof; old efLive bypassed и не является новым heap ledger.

Collector PASS —12actual dependency records,31generator manifests,392distinct current compiler/SDK inputs,90body/compiler bindings,12typed layouts и3SET/Core/Acquire ancestry readbacks. Сохранены105 lossless process records. Все7accepted private contexts удалены:component3+central2+pilot1+formal1;3dev contexts отдельно,4attempts superseded. Central15 suites/16 runs PASS. [Validation](evidence/iteration-0029/validation-summary.json) · [Manifest](evidence/iteration-0029/input-manifest.json) · [Source readback](evidence/iteration-0029/source-chain-readback.json) · [Audit](evidence/iteration-0029/final-audit.md)

| Owners | Existing backend | Median process CPU, мкс/query | Median wall, мкс/query | Process CPU range, с |
|---|---|---:|---:|---:|
| 1 | native1 | 50,783157 | 52,392613 | 1,609375…1,765625 |
| 1 | dense0 | 101,089478 | 103,257784 | 3,093750…3,546875 |
| 32 | native1 | 76,055527 | 77,141382 | 2,265625…2,687500 |
| 32 | dense0 | 132,322311 | 134,402338 | 4,015625…4,640625 |

| Owners | Paired median CPU native/dense | Paired median wall native/dense |
|---|---:|---:|
| 1 | 0,49651025 | 0,50365928 |
| 32 | 0,58017601 | 0,57520402 |

Ratios — medians парных отношений, не отношения независимых medians. Знак/величина mode difference не были speed acceptance gate. Все32 samples/order/ranges сохранены, включая VPS wall dispersion. Wholechild включает original-resource decode/setup/prime/full oracles/checksum/cleanup, не pure handlerCPU; extraction доchild. N32768 totalqueries и balanced round-robin, не32768 наowner. Fixed headlook2041 и warmcache не являются firstquery-after-each20Hzpose/fulltick model.

| Owners | Max peakWS native/dense, B | Max pagefile native/dense, B |
|---|---:|---:|
| 1 | 20287488/20279296 | 18407424/18407424 |
| 32 | 25743360/25546752 | 26849280/26849280 |

Peaks — весь process/setup/oracle, не isolated payload footprint. Memory improvement gate отсутствовал. Старый EFledger bypassed, !efLive0 не новый leak proof; cleanup scope ограничен actual ownership/retire checks, hot4/4balance, ASan/reused E0030 lifecycle proof. Explicit copy counts не включают struct assignments/calloc zeroing/checksum extraction и не являются physical traffic/CPU attribution.

Production/source/fullmodule/archive новых нет. Следующий NGR-0116 сначала source/history/purity/admission/writer map private sampler с full56/weighted-leaf checks и live published ClosureView послеheaderValidation. Potential2alloc16504B не считать CPU saving без новой paired candidate measurement. [Readable scope/CLI](evidence/iteration-0029/README.md)

## Итерация 0030 — private FACE sampler отклонён

E0032 REJECTED, NGR-0116 REJECTED. Control `ad0f2c0a984a20f002717a0b96f7a81bf7b4545f`/src 5aee, tested candidate53ac76c7; после опыта exact control восстановлен. Source/public-callback/numeric/ASan/protocol PASS, новый production patch не принят. Predeclared v2 сохранён с raw SHA256 `8494114a2812e9718fbea6ec6ff8f386b53851c606d174860900bcf81d5091b9`. [Протокол](evidence/iteration-0030/acceptance.md) · [Решение](evidence/iteration-0030/decision.json)

Original56 resources, warm headlook 2041, TAG_EYE 77/104-bone assembly с 9 native requested rows, shared composition, fixed public native/dense backend ×1/32owners. Whole-child CPU/wall включают setup/prime/independent dense-math oracle/checksum/cleanup; extraction вне child. Ntotalquery, round-robin, Nкратно 32. Pilot 8 children minCPU 1,515625 с зафиксировал общий N32768; formal 64 children/32 pairs/2097152 queries, 8AB/BA pairs каждой cell, minCPU 1,5 с. Собственных parallel heavy jobs во время timing не было. [Полная серия](evidence/iteration-0030/paired.json)

| Backend / owners | CPU control→candidate, мкс/query | Wall control→candidate, мкс/query | Paired CPU median | Wins /8 | Gate |
|---|---:|---:|---:|---:|---|
| native / 1 | 51,498413→50,067902 | 52,266394→50,918828 | -3,697776% | 5 | FAIL |
| dense / 1 | 97,274780→94,890594 | 101,317271→98,688541 | -4,005636% | 5 | PASS |
| native / 32 | 72,002411→72,002411 | 73,806908→73,454585 | -0,653623% | 5 | FAIL |
| dense / 32 | 128,030777→119,924545 | 130,902975→123,653351 | -4,963880% | 8 | PASS |

Native / 1 не прошёл ≥6 wins, native / 32 не прошёл ≤−3%median и ≥6 wins. Dense обе прошли ≤+2%, все WS/pagefile caps PASS. Ни ARCH fallback, ни повторного поиска выгодного результата не было. Отношение абсолютных медиан отличается от median per-pair deltas; решение использует второе. VPS dispersion и все individual samples сохранены; отрицательный median сам по себе не доказывает требуемую устойчивость. [Independent recomputation](evidence/iteration-0030/paired-independent-summary.json)

| Backend / owners | Max WS control→candidate, B | Max pagefile control→candidate, B |
|---|---:|---:|
| native / 1 | 20238336→20140032 | 18661376→18485248 |
| dense / 1 | 20230144→20131840 | 18657280→18489344 |
| native / 32 | 25645056→25538560 | 27111424→26935296 |
| dense / 32 | 25444352→25329664 | 27115520→26931200 |

Кандидат в counted companion давал 2 alloc/2 free/34192 requestedB против 4/4/50696; native explicit copies56/17612 B против 60/34676, dense253/34024 B против 257/51088. GoalBuffers 38 против 40; Current 7/Scope 17/lease 24/FaceFence 3/FaceCurrent 6 unchanged. Native warm Acquire/cache/Plan по 1, planned rows/import/sample/build0; dense full sample/build104. Это explicit intercepted memcpy requests без struct assignments/calloc zeroing/physical traffic и без CPU attribution. Quiet cleanup — actual retirement/private fields, hot counted balance, ASan и reused proof, не новый universal heap ledger. [Counters](evidence/iteration-0030/counter-comparison.json)

Final-v2 6 builds/12×42 cases +24tinyN128 PASS; public30 cases —29 same-world и 1 payload-teardown/fresh-world recovery. Protocol 3214 typed+6 tamper/restored+18 CLI, central 15/16 PASS. Collector15 actual dependencies/55 generator manifests/566 distinct inputs, 180 production body bindings+6 private helpers и отдельно 6 diagnostic allocator clones, 24 layouts, 195 lossless process records.10 final private contexts удалены; 7 superseded attempts/7 contexts отдельно. Raw CRLF source hashes и LF Git blobs проверены раздельно. [Manifest](evidence/iteration-0030/input-manifest.json) · [Restore](evidence/iteration-0030/restoration.json)

Production src 5aee восстановлен, нового full-module build/graph/archive и measured optimization gain нет. E0029 build/archive reference остаётся прежним. Команды и rejected-source replay приведены в [README](evidence/iteration-0030/README.md). Следующий NGR-0117 — actual admission/provider source closure и cost baseline, не новая механическая check deletion.

## Итерация 0031 — cold privacy-root proof, без performance experiment

E0033 ACCEPTED_FULL_GAME_COLD_PRIVACY_ROOT_PROOF, NGR-0117A DONE, часть B TODO. Source 5aee не менялся. Две свежие GAME-only конфигурации включили по 60 production objects и test main; actual EntityStorageProtected/private-predicate root исполнялся без initialized world. Plain 4+ASan 1 по 47 cases дали 235 executions, одинаковые классификации/ABI/read-only flags. [Решение](evidence/iteration-0031/decision.json) · [Протокол](evidence/iteration-0031/acceptance.md)

Следующие данные относятся к целым функциональным процессам, включая CRT/ASan initialization, test setup, 47 probes и cleanup. Это bookkeeping, не handler/query cost, не paired baseline и не ASan overhead estimate. Короткие CPU intervals квантуются, minimum CPU gate здесь не объявлялся. Делить их на 47 ради стоимости admission нельзя.

| Конфигурация | Children | CPU range, с | Wall range, с | Max WS, B | Max pagefile, B |
|---|---:|---:|---:|---:|---:|
| Plain | 4 | 0,015625…0,046875 | 0,0249663…0,0675290 | 5980160 | 89133056 |
| ASan | 1 | 0,109375 | 0,1466078 | 34766848 | 396382208 |

Семь protected facade/global групп и upstream-only GoalHost дают восемь проверенных extents, не семь snapshots. Declared inactive profile, target extents и три external buffers сохраняются; whole GAME memory equality не заявляется. NULLsize0 проверен, fabricated/nonzero-NULL/overflow — нет. Cold static initialization не моделирует warmed actors/resources, полный GoalBuffers admission, VM/Session или server tick.

Collector PASS:122 objects/122 actual dependencies, 2740 context input records в 8 groups, 1109 unique input identities, 23 lossless process records и один superseded dev attempt. Все 60 GAME Source/Includes/config-header states/config связаны с objects каждой стороны, exact main/link commands и map-owner root. Main без `/GL`; только ASan снимает GAME `/GL` и link `/LTCG`. Explicit WinMm file pinned; default CRT только compiler/linker/LIB context, без отдельных library hashes. [Manifest](evidence/iteration-0031/input-manifest.json) · [Header/body source audit](evidence/iteration-0031/harness-source-audit.md)

Protocol 1362 typed negatives+14 actual tamper/restored+2 native CLI PASS. Source-only census98 functions/67 files, GStorage closure 87/recursive SCC 0 не является execution count. Original assets не нужны, commercial payloads отсутствуют. Production performance/новые четыре модуля/архив не принимались; E0029 build reference актуален. [Команды и decode](evidence/iteration-0031/README.md) · [Independent readback](evidence/iteration-0031/independent-final-readback.json)

## Итерация 0032 — public pre-ready lifecycle, без benchmark

E0034 ACCEPTED_PUBLIC_PRE_READY_ENTITY_LIFECYCLE_PROOF, B1 DONE; overall NGR-0117/B IN_PROGRESS, B2 TODO. Повторно использованы 60 plain и 60 ASan GAME objects/IR E0033, новые только 2 main objects/deps и 2 EXE links. Это не новая 120-object compilation. Source 5aee неизменён. [Решение](evidence/iteration-0032/decision.json) · [Протокол](evidence/iteration-0032/acceptance.md)

Whole-child CPU/wall/WS/pagefile ниже — bookkeeping функциональных процессов, включая CRT/ASan startup, один prefix fixture, actual APIs/callbacks/assertions/cleanup. Не calibrated benchmark и не per-call cost; делить на 18 или сравнивать с E0033 ради attribution нельзя. Один ASan sample не оценивает overhead.

| Конфигурация | Children | CPU range, с | Wall range, с | Max WS, B | Max pagefile, B |
|---|---:|---:|---:|---:|---:|
| Plain | 4 | 0, 093750…0, 109375 | 0, 1095122…0, 1229546 | 41443328 | 89157632 |
| ASan | 1 | 0, 281250 | 0, 2655800 | 70549504 | 398503936 |

По 18 cases в 5 children:90 executions PASS;3 epochs, 5 Spawn, 7 Free/Unlink, 2 Locate на child. Actual reuse и injected innerFree→Spawn/MapEnd проверяют source owner fences, не warm actor/Anim или full ENGINE scene. Prefix fixture — три GAME-owned assignments один раз, не полная initialization; no private/mapflag/cvar seeding. Ready profile false, RNG LEGACY 0. Actual/default producer strides 3128 / 2248 / ref 16 / lease 40 и MAX_CLIENTS 128 получены из source/typed-C witness, не ручного layout расчёта.

Collector:120 reused GAME objects/deps +2 fresh main objects/deps, 2 EXE/24 symbol bindings, 978 current source/header bridge records, 59 unique fresh-main inputs, 58 source bodies/32 files и 14 lossless processes. Source head старого IR 4b64 и нового main 4a47 различаются при общем src 5aee. Parent E0033 proof сохранён immutable SHA reference, старые main objects не linked и cold 47-cases не повторялись. Explicit WinMm bytes pinned; implicit CRT имеет только compiler/linker/LIB context. [Manifest](evidence/iteration-0032/input-manifest.json) · [Parent E0033](evidence/iteration-0031/input-manifest.json)

Protocol: 832 typed+14 tamper/restored+2 native CLI PASS. Один dev parser-only mismatch сохранён с native exit 0 и точными прежними sources. Collector-only NameError также сохранён, без изменения native proof. Ни speed/performance/fulltick claim, ни нового four-module build/archive нет. B2 изучает actual FS/BSP59/bootstrap/authority internal dependencies до следующего warm protocol. [Decode и команды](evidence/iteration-0032/README.md) · [Independent readback](evidence/iteration-0032/independent-final-readback.json)

## Итерация 0033 — incomplete observer checkpoint, без performance A/B

Обе actual ASan ENGINE попытки остановлены watchdog 180/600 s после одного partial valid state без graph publication. Пустой diagnostic stderr не является завершённым sanitizer pass. Bounded source loops не доказывают runtime progress или стоимость; Sampler сообщил OpenProcess error87 до получения context; actual stack samples=0, hardened follow-up helper не запускался. Plain/ASan completed-observable equivalence имеет status not_comparable/equal=null, а не PASS или semantic difference. Original acceptance gates сохранены, full_acceptance=false, experiment_completed=false. ENGINE EXE uninstrumented; GAME+observer ASan-built. Whole-process CPU/wall/WS/pagefile включают startup/loading/constructors/observation/graph/shutdown либо kill. Это bookkeeping неодинаково завершившейся работы, не handler cost, ASan overhead estimate или speed result.

| Процесс | CPU, с | Wall, с | Peak WS, B | Peak pagefile, B | Outcome |
|---|---:|---:|---:|---:|---|
| Plain ENGINE + plain GAME/observer | 40.562500 | 42.384162 | 377196544 | 536027136 | Verified plain checkpoint |
| ASan GAME/observer, watchdog 180 s | 176.062500 | 180.171564 | 649551872 | 1071034368 | FAILED / incomplete |
| ASan GAME/observer, watchdog 600 s | 584.281250 | 600.133174 | 650711040 | 1072082944 | FAILED / incomplete |

В завершённом plain Training run actual ENGINE подтверждены epoch 1, entity_count 233, captured/validated 105/105 и 10 reservations, все current/read. У всех наблюдённых actors alive=1, nativeDataInitialized=1, initialized=0; DObj present/busy/models/topology=0 и GenericPresent=0. Это реальные public allocation/lease authorities, не warmed provider, GetEye или VM/tick permission. Оба ASan процесса дали только один partial valid state; полная graph path не подтверждена.

Проверены 120 reused GAME objects/IR, 6 новых objects/dependency records и 4 links: два observer DLL и два forwarding EXE. GAME заново не компилировался. Collector связал 978 current source/header bridge records, 65 unique fresh compiler inputs, 71 source bodies/23 files и 23 lossless process records. Protocol: 822 ENGINE-receipt negatives, 254 forwarding-receipt negatives, 16 input tamper/restored и 2 actual native CLI refusals. ASan protocol — wire-only с явно указанным plain ENGINE reference, не ASan bootstrap. [Manifest](evidence/iteration-0033/input-manifest.json) · [Collection-only attempts](evidence/iteration-0033/collection-attempts.json)

Plain/ASan comparison [not_comparable](evidence/iteration-0033/scoped-engine-equivalence.json), без false semantic-difference label. Original full acceptance не выполнена, E0035 INCOMPLETE. [Diagnosis](evidence/iteration-0033/graph-diagnostic-boundary.md) · [Команды/decode](evidence/iteration-0033/README.md)

NGR-0117B2B TESTING: подготовить собственный live PID/ready WOW64 sampler и воспроизводимый actual stack/progress capture, связанный с module/symbol/source identity. Установить причинность ASan graph delay до любого третьего длинного запуска или optimization. NGR-0117B3 TODO — all-campaign actor classname/module-case census, actual FS и compiled module identity proof, затем bounded general stock-name correction с прежними guards/interfaces и без asset/GSC edits. NGR-0117B4 TODO — source-localize Training randomfloat module/expression/capability, без blind flag retries. Общий NGR-0117/B остаётся IN_PROGRESS; независимые source tasks не объявляются все внешне BLOCKED.


## Итерация 0034 — bounded diagnostic, без performance experiment

E0036 ACCEPTED_LIVE_GRAPH_DIAGNOSTIC_EVIDENCE. Тот же uninstrumented E0029 ENGINE и E0035 ASan GAME/observer, source 5aee unchanged. New fixture selftest и actual capture — functional/tool-safety evidence, а не quiet/profiled или plain/ASan A/B. GAME recompilations 0, нового four-module build/archive нет. [Протокол до capture](evidence/iteration-0034/acceptance.md) · [Итог](evidence/iteration-0034/validation-summary.json)

| Whole diagnostic child | CPU, с | Wall, с | Peak WS, B | Peak pagefile, B |
|---|---:|---:|---:|---:|
| ASan GAME/observer + unsanitized ENGINE, planned capture stop | 91.015625 | 95.8372376000043 | 649773056 | 1071329280 |

Запуск включает startup/resources, actual graph work, sanitizer, sample pauses и supervisory waits. Нельзя делить его CPU на contexts/calls или сравнивать с иначе завершёнными E0035 watchdog runs как speed/ASan-overhead estimate. Exit 1 — explicit diagnostic_capture_complete stop/reap, не natural GAME shutdown или completed graph.

15 contexts в трёх bursts, 15/15 Suspend/Resume, max actual pause 0.0059148999862372875 с, memory writes 0. Independently checked 347 GAME address sites; offline PDB разрешил 59 distinct RVA, 58 current production-source line witnesses и одну test ObserverVmMain line. EIP и return-minus-one candidates сохранены отдельно. Три actual EIP соответствуют R325_Avx2Equal; 12 compiler-runtime EIP / 11 RVA разрешены matching local ASan PDB. Это context coverage, не CPU share или доказанный cost/cause. [Actual resolution](evidence/iteration-0034/actual-pdb-resolution.json) · [Runtime resolution](evidence/iteration-0034/actual-asan-runtime-resolution.json) · [Limits](evidence/iteration-0034/runtime-boundary.md)

Fixture-v3 проверил 10 normal contexts, шесть identity refusals и preallocation/post-Suspend exception paths. 62 protocol negatives не выполняли новые native jobs. Один accepted fixture compile, три superseded fixture attempts и initial context-zero pre-capture abort сохранены отдельно. Полный E0035 ASan graph/equivalence по-прежнему INCOMPLETE. Следующий B2B2 измеряет actual bank-comparison sizes/calls/cause с отдельным протоколом; отключение SAN/full-byte guards не является следствием этих samples.


## Итерация 0035 — existing weapon-bank configuration baseline

Formal 32 fresh children, восемь alternating A/B и B/A pairs на каждый predicate, PASS. Общий N: CAR 5248, Mask 5760 для обеих конфигураций; 176128 query iterations, minimum scoped thread CPU 0.359375 s при gate≥0.25 s. CPU medians: CAR 74.4 мкс plain /3528.1 мкс ASan; Mask 70.5/3774.7 мкс. Scoped process CPU, QPC wall и whole-child CPU/wall/WS/pagefile сохранены отдельно. Это coupled build-configuration baseline, не production gain или pure SAN-overhead measurement; broad-chain calls/tick не измерены. Квантизация CPU и чуть более широкий CPU bracket допускают CPU немного выше QPC. Python resource extraction вне native child; outer runner wall сохранён отдельно. [Метрики](evidence/iteration-0035/benchmark-summary.json) · [Окружение](evidence/iteration-0035/environment.json)

| Predicate / configuration | N / child; repeats | CPU median [min–max], µs/check | Wall median, µs/check | Whole-child CPU / wall median, s | Max WS / pagefile, MiB |
|---|---:|---:|---:|---:|---:|
| car/plain | 5248; 8 | 74.4 [68.5–83.4] | 73.1 | 0.5312 / 0.5872 | 9.74 / 7.00 |
| car/asan | 5248; 8 | 3528.1 [3456.7–3635.3] | 3573.8 | 18.8125 / 19.1094 | 21.02 / 282.57 |
| mask/plain | 5760; 8 | 70.5 [67.8–73.2] | 71.9 | 0.5547 / 0.6401 | 9.74 / 7.01 |
| mask/asan | 5760; 8 | 3774.7 [3477.6–3984.9] | 3912.8 | 22.0469 / 22.9125 | 21.02 / 282.57 |


Scoped query intervals содержат actual existing predicate + минимальный call/checksum consumer; setup, original resource parsing, cache/snapshot build и printing находятся вне scoped interval. Whole-child CPU/wall/WS/pagefile включают эти этапы и cleanup. Plain/ASan также различаются compiler configuration/LTO, поэтому ratio не выделяет чистый SAN overhead. 48×19440=933120 — logical input extent, не physical traffic/cost. Частоту broader Health/ReadEntity/World chain и full-tick saving из этого component не выводим.

42 canonical children PASS: plain 4 и ASan 38. В каждой конфигурации пройден весь диапазон 19440 raw bytes последней definition без пропусков/пересечений. Plain дополнительно имеет576 selected-row и72 повторных state cases, 20088 recovery pairs; ASan 5472/684/25596 соответственно. Все private resource contexts очищены. 51 typed refusals, 8 input tamper/точных восстановлений, 1 wrong-resource refusal и4 native CLI exit2 PASS. Два preparation build failures и original ASan 4860 timeout60 s сохранены; диагностический one-byte PASS исключён из canonical coverage. Follow-up512 batching объявлен до jobs, guards/source/timeout не изменены. [Batch plan](evidence/iteration-0035/functional-batches-v2.json) · [Независимая сверка](evidence/iteration-0035/independent-final-readback.json)

Collector и независимая сверка PASS: 514 raw files, 11494185 restored bytes в 5 zlib/base64 containers, 10 opaque artifacts только по hash. Сохранены92 reports, 4 compile/3 link attempts, 88 native executions +4 CLI=92; 88 resource contexts очищены. Actual source 19 files/33 body spans, 24 tool/data/Python pins и обе compiler dependency captures проверены; PDB ABI и все 48 original resource metadata совпали. Коммерческие payloads не публикуются. [Raw index](evidence/iteration-0035/packed/raw-index.json) · [Collector](evidence/iteration-0035/packed/collection-verdict.json)

[Решение](evidence/iteration-0035/decision.json) · [Validation](evidence/iteration-0035/validation-summary.json) · [Протокол](evidence/iteration-0035/acceptance.md) · [ABI](evidence/iteration-0035/abi-resource-boundary.md) · [Команды](evidence/iteration-0035/README.md)


## Итерация 0036 — correctness correction, без performance experiment

| Component | Whole-child CPU, s | Wall, s | Peak WS / pagefile, MiB |
|---|---:|---:|---:|
| control/plain | 0.046875 | 0.072252 | 5.801 / 1.152 |
| control/asan | 0.156250 | 0.151722 | 21.875 / 284.410 |
| candidate/plain | 0.046875 | 0.069841 | 5.805 / 1.152 |
| candidate/asan | 0.125000 | 0.154760 | 21.824 / 283.402 |


Component/central и actual ENGINE CPU/wall/memory — bookkeeping разных функциональных workloads, не A/B speed test. Four-module build CPU относится только к PowerShell supervisor и исключает compiler/linker/vcvars child CPU; wall охватывает сборку. ENGINE 11.140625 CPU s / 11.7367895 wall s включает startup/resources/preflight/refusal/shutdown, не активный тик.

Fresh full Windows x86 WolfSP/GAME/CGAME/UI build-v2 PASS, 60 GAME dependency records и5 changed private Includes связаны с source-tree 5bb7. V1 служебный Windows PowerShell Utility preflight остановился до компиляции и сохранён. Bounded actual ENGINE использовал прежний E29 ENGINE и новый GAME: exit0, CPU 11.140625 s/wall11.7367895 s, peak WS297779200 B/pagefile462520320 B. Source-qualified ADVANCED_PAST_ACTOR_DECLARATION_PREPASS: выбранная программа требует готовый actor prepass; следующий observed refusal — magicbullet, line563, до полноценного startup. Unique original source hit maps/burnville.gsc — inference, runtime error module identity не сообщает. Это не startup/campaign/graph/tick PASS. Четыре test binaries упаковываются после publication SHA; commercial assets/OpenAL/system DLL исключены. [Build](evidence/iteration-0036/build-manifest-v2.json) · [ENGINE boundary](evidence/iteration-0036/engine-boundary.md)

Private history ABI growth 131072 B и local Phase context growth 256 B — source/typed-layout extent, не измеренная peak-memory экономия или full-tick cost. Guards сохранены/усилены, raw callback class identity отделена от canonical module identity. Full lifecycle certificate paths имеют source proof; pure comparator tests не равны runtime deletion/recreation/Current/Phase execution.

Четыре actual-source builds/runs PASS: control/candidate × plain/ASan, 16 compiler TUs и4 links. Все 90 unique stock classname keys и2117 metadata declarations из 49 BSP проверены actual registration body: control88/90 и2106/2117, candidate90/90 и2117/2117. Это metadata input sequence, не 2117 игровых allocations. Пройдены 20 edges, 256 suffix bytes, 36 capacity calls; candidate также256 helper-byte atomic cases, 9 direct helper и9 pure raw-name comparisons. Actual GSC compiler компилирует неизменённый BAR stock source в 2 profiles, dependency/link refusal диагностический; 4 authored wire link profiles проверяют canonical modules и существующие R95 strict/R107 names callable policies. Полный runtime Current/Phase/reset/reuse не исполнялся: сохранение guard/captured-serial доказано exact source reversal. Central GSC compare/value/storage/frame: 4 suites/5 runs PASS; protocol168 typed+16 exact local-input restore+4 CLI PASS. [Components](evidence/iteration-0036/component-summary.json) · [Ownership scope](evidence/iteration-0036/ownership-validation-scope.md)

Collector-v2 и независимая metadata сверка PASS: 539 raw files/8974543 restored bytes в 3 compressed containers; 2208 opaque hash-only artifacts в 6 inventory parts. Все 4 private stock contexts очищены. Engine logs119 lines/empty stdout+stderr reviewed, 3 exact logs approved как port diagnostics/metadata без original payload. Collector-v1 отверг лишь Windows8.3/long-name spelling; исходник/failed receipt сохранены, native0/containers0. Native-filesystem ancestor identity/resolved-path proof прошёл для4contexts/12members. Candidate-v1 normalization-only отвергнут source review до native jobs; v2 добавляет exact raw classname/captured serial. [Raw index](evidence/iteration-0036/packed-v2/raw-index.json) · [Audit](evidence/iteration-0036/independent-final-readback.json)

Нового speed/FPS/2ms/full-game claim нет. [Решение](evidence/iteration-0036/decision.json) · [Validation](evidence/iteration-0036/validation-summary.json) · [Протокол](evidence/iteration-0036/acceptance.md) · [Методика](evidence/iteration-0036/README.md)

## Итерация 0037 — native-preflight diagnostic, без performance experiment

Production src-tree 5bb7 неизменён. Plain/ASan builds включили 8 compiler TUs и 2 links; functional children дали 64 authored cases и 4 unchanged whole-original diagnostics. Это actual compiler/link/typed-site work, без runtime/draw/GAME execution, production candidate или timing hypothesis. Cross-config equality проверяет semantics и не превращает конфигурации в performance A/B. [Компоненты](evidence/iteration-0037/component-summary.json) · [Протокол](evidence/iteration-0037/acceptance.md)

| Functional child | CPU, с | Wall, с | Peak working set, B | Peak pagefile, B |
|---|---:|---:|---:|---:|
| Plain | 0.078125 | 0.10901750007178634 | 8171520 | 4767744 |
| ASan | 0.25 | 0.29899889999069273 | 33300480 | 311574528 |

Это single-process bookkeeping, включающий запуск, authored checks, whole-original compile/audit diagnostics и cleanup. Эти два наблюдения не оценивают ASan overhead, numeric projection, native handler cost, полный SV тик или ускорение. 186 typed/4 exact input restores/2 CLI protocol checks и cleanup 2 contexts прошли отдельно. Whole-original partial-link refusals 9/13 и отсутствие runtime execution сохранены явно. Нового four-module build/archive нет; применима verified E0038 сборка с source 5bb7. [Validation](evidence/iteration-0037/validation-summary.json) · [Prior-build receipt](evidence/iteration-0037/prior-build-receipt.json)

## Итерация 0038 — conditional original numeric oracle, без speed experiment

Unchanged source 5bb7, 2 direct-include builds/2 TUs/2 links и 6 inspect/smoke/full children. Actual original scalar calls — 12585984, actual vmMain API exchanges — 4, world/ENGINE initialization — 0. Conditional native arithmetic execution не является initialized GAME/Session authority. Исходная DLL не инструментирована, ASan относится к harness; коэффициент SAN overhead не измерялся. [Компоненты](evidence/iteration-0038/component-summary.json)

| Full functional child | CPU, с | Wall, с | Peak working set, B | Peak pagefile, B |
|---|---:|---:|---:|---:|
| Plain | 1.625 | 1.672372700064443 | 6201344 | 4132864 |
| ASan harness | 2.640625 | 2.7345846999669448 | 17272832 | 287354880 |

Это single functional runs, охватывающие private map/binding, exhaustive pointwise checks/callbacks/FP environment и cleanup. Пер-call CPU, native-handler cost, speed ratio или полный SV тик из них не вычисляются. Каждый full покрывает 16 payloads × 32768 draws × 12 explicit PC/RC; Это 16 declared bounds и все 15-bit draws, не все float32 значения/32-bit RNG seeds. FP sticky flags 0/32 сохранены, полной FP-state/ambient-game-policy equivalence нет. Protocol 202 typed / 4 restores / 2 CLI / 2 missing-DLL и cleanup 6 distinct copies — отдельные проверки. Нового four-module build/archive нет; применима verified E0038 source/build reference. [Протокол](evidence/iteration-0038/acceptance.md) · [Validation](evidence/iteration-0038/validation-summary.json)

`ACCEPTED_CONDITIONAL_RETAIL_RANDOMFLOAT_PROJECTION`; collector/independent readback PASS, 76 raw files / 2108280 restored bytes в одном container и 9 opaque hash-only artifacts. Это retention/provenance, не новая performance серия. [Решение](evidence/iteration-0038/decision.json) · [Сверка](evidence/iteration-0038/independent-final-readback.json)

## E0041 — functional bookkeeping, без performance hypothesis

Четыре compiler-linked components, 208 main/12 MAX/24 DOMAIN и88 distinct candidate main cases; четыре native functional children. Цикл измерений A/B не проводился. Plain /GL-LTCG и ASan/no-LTO отличаются несколькими flags; разность времени не является изолированным SAN overhead или production speed gain. Whole-child initialization/compile-script/check/cleanup costs не равны native randomfloat или full GAME tick.

| Source/config | CPU s | Wall s | Peak WS B | Peak pagefile B |
|---|---:|---:|---:|---:|
| control/plain | 0.046875 | 0.08868489996530116 | 6709248 | 4947968 |
| control/ASan | 0.109375 | 0.14567060000263155 | 36864000 | 362582016 |
| candidate/plain | 0.09375 | 0.12501680001150817 | 6918144 | 4943872 |
| candidate/ASan | 0.203125 | 0.2723246000241488 | 78684160 | 566874112 |

[Команды/бинарные identities и CPU](evidence/iteration-0039/component-summary.json). Original DLL не запускалась, commercial payload не требовался.

## E0042 — functional owner proof, без speed hypothesis

Speed hypothesis/A-B performance experiment отсутствуют. CPU/wall/memory новых whole functional children сохранены отдельно; эти величины не являются native cost или full tick. Production src-tree73dc8ae6 неизменён. Новых GAME source compiles0;2 новых test-main compile/link. E0041 ENGINE/GAME/CGAME/UI и ZIP остаются reference: SOURCE_SHAac7b9d0a6a82ebc449d5b745267b75c85d546305,3691032B,SHA2566646d0ad4de9658c4cd74ce2a93a48aa8a2b1e01d3545491e4061975bdece48a; новый gameplay ZIP не создавался. Это стоимость ограниченного компонента вместе с проверками/инициализацией, не native-handler/full-tick CPU и не FPS. Reused GAME object instrumentation и новый harness должны учитываться раздельно. [Component identities/CPU/wall/memory](evidence/iteration-0040/component-summary.json)

GetMoveDelta census не измеряет runtime frequency/cost:11 lexical sites/9modules,8dynamic arguments; production decoder/provider не исполнялись в этом source/metadata исследовании. Полный активный тик и ориентир2мс не измерены.

E0042 actual functional accounting: source parent `ac7b9d0`, production src-tree `73dc8ae6`; Windows Server/KVM4logicalCPU, [наблюдаемое окружение](evidence/iteration-0040/environment.json). Native argv без дополнительных arguments; две fresh-main конфигурации одного29-case компонента, не control/candidate speed comparison. Compiler/link flags, binaries и SHA hashes находятся в manifest references component-summary.

| New main / reused GAME | Repeats | CPU s | Wall s | Peak WS B | Peak pagefile B |
|---|---:|---:|---:|---:|---:|
| plain / E0041 same60 | 1 | 0.3125 | 0.3733583999564871 | 42528768 | 92966912 |
| asan / E0041 same60 | 1 | 0.484375 | 0.6000900999642909 | 75866112 | 447324160 |

## E0043 — namespace correctness and source/object validation

Это архитектурное отделение metadata admission; ускорение не заявлено. CPU/wall/peak memory функциональных children сохранены раздельно, повторные A/B speed trials не проводились; полного активного тика/2мс не измеряли. Final namespace matrix PASS128 групп: candidate52 +control12 в plain и ASan, по2VM backends; protocol80 отказов,12 точных восстановлений generated inputs,4 CLI exit2 и4 semantic comparisons PASS. Существующие compare/value/storage/frame PASS4 компиляции/5 прогонов. V2 fixture-console failure и V3 certificate-count oracle failure сохранены; V4 исправляет только тестовые предпосылки, production frozen9a8 не менялся. Fresh Windows x86 ENGINE/GAME/CGAME/UI build PASS; GAME60 TUs:54 historical609A/5 current/1 historical713A. Все60 objects зафиксированы после cl и до/после LTCG link; новый header реально прочитан Session TU. Бинарные SHA/config в build-summary.json. Component/control execution и different sanitizer flags не являются speed experiment. Whole-child initialization/check costs не равны native-handler, Actor или full-tick CPU. [Build identities/CPU/wall/memory](evidence/iteration-0041/component-summary.json)

Источник: parent `b87c3f469655a537f4d0df3fc740443f53635340`, candidate production src-tree `9a8cbd364c1596a9f3c52b3db6bc90b5027a4b25`. Fresh Game objects и owner harness должны учитываться отдельно; старые E0042 executable/object pins не подтверждают новый production код. Real GAME RNG-owner regression на60 свежих GAME objects PASS plain/ASan:58 cases,86 owner transitions,32 adapter commits,38 public refusals и36 callbacks. ASan у owner покрывает только новый main; namespace ASan покрывает все4 заново скомпилированных component TUs. Это не полный ASan GAME/world/startup. Полный активный тик/ориентир2мс не измерен.

## E0044 — catalog correctness, без speed experiment

CPU-время, настенное время и память функциональных children сохранены отдельно. Ускорение и полный активный тик около 2 мс не подтверждены. Логический шаг остаётся 50 мс / 20 Гц.

Контроль: `55ebfe5ed75df0c6fe2cd614bfd23b8906633708` / src-tree `9a8cbd364c1596a9f3c52b3db6bc90b5027a4b25`. Кандидат: src-tree `e370a91fbdd0a1867ff5d4a0568aaa389c631a68`. Функциональные plain/ASan children не являются сопоставимой A/B speed-серией. Их CPU, wall, peak memory, команды и build identities учитываются раздельно в [component-summary.json](evidence/iteration-0042/component-summary.json); свежие бинарные SHA и конфигурация — в [build-summary.json](evidence/iteration-0042/build-summary.json).

Пройдены 58 cases RNG-owner на 60 fresh GAME objects. Owner ASan инструментирует только новый main; повторно используемые GAME objects собраны без ASan. Инструментирование owner main и whole GSC component TUs имеют разный scope. Стоимость актора, native-handler и полный активный тик этим прогоном не измеряются.

## E0045 — declaration intake, без speed hypothesis

Архитектурная приёмка, без утверждения об ускорении. CPU/wall/peak memory функциональных children сохранены отдельно. Пять ENGINE запусков проверяют разные возможности, а не сопоставимый A/B speed trial. Полный активный tick и цена нового currentness чтения/514-byte поля/двух расширенных seals не измерены. Source-qualified cost: отдельное raw-поле на 514 байт, автоматическое расширение двух existing sizeof-based seals и дополнительное чтение setting при currentness, включая default-empty. Полный tick cost этих операций не измерен. Persistent ATR bank и дополнительные raw copies через ATRSeal не вводились.

Источник контроля: `36b87b1aae11124c17909a903f05f91da68b670b` / src-tree `e370a91fbdd0a1867ff5d4a0568aaa389c631a68`. Кандидат: `abbb8e29e5068750709237c68cd8a3c802407233`. Команды, повторы, CPU, wall, память и функциональные результаты сохраняются раздельно в [component-summary.json](evidence/iteration-0043/component-summary.json), source/binary/config hashes — в [build-summary.json](evidence/iteration-0043/build-summary.json). Parser/ASan и actual ENGINE startup имеют разные workload и instrumentation scope; их elapsed time не является сравнением native cost.

Свежий ENGINE подтверждается компиляцией. Actual integration использует прежний transport ENGINE E0029 с новым GAME DLL; результат не подтверждает исполнение свежего ENGINE. RNG-owner regression на60 свежих GAME objects:58 cases plain/ASan PASS. Owner ASan покрывает только новый main; namespace/query ASan покрывают main и3 заново собранных GSC TU, parser ASan — parser и4 header mains. GAME host целиком ASan не инструментирован. Стоимость актора, полный активный тик и ориентир 2 мс остаются неизмеренными; simulation 50 мс / 20 Гц сохранена.

## E0046 — existing predicate admission, без speed hypothesis

Принят архитектурный допуск. CPU-время, настенное время и пиковая память функциональных children сохранены отдельно. Разные нагрузки control 12 / candidate 56 и четыре ENGINE-профиля не образуют сопоставимый speed A/B. Стоимость актора, полный активный тик и ориентир 2 мс ещё требуют измерения. Шаг 50 мс / 20 Гц сохранён. V1 oracle был исправлен одной строкой expected output согласно уже документированной native policy legacy LTR/stack RTL; C, VM и production не менялись. Изменение устраняет unrelated selection gate; прежние native read/current bodies и resource/entity fences сохраняются. Новые functional CPU/wall/memory не являются A/B native-cost или full-tick measurement.

Контроль: `3ddb2df3dcd7a2c5fac1ce29fc03b22b4e5276a8` / src-tree `abbb8e29e5068750709237c68cd8a3c802407233`. Кандидат: `9c755f36d6928ba65c0c220f528a4896499c838d`. Команды, повторы, отдельные child metrics и функциональные результаты — в [component-summary.json](evidence/iteration-0044/component-summary.json), source/binary/config hashes — в [build-summary.json](evidence/iteration-0044/build-summary.json). Первый wrapper false failure из-за Git warnings учитывается отдельно от успешного production manifest в [accounting readback](evidence/iteration-0044/build-accounting-readback.json).

Свежий ENGINE подтверждается компиляцией. Actual integration использует прежний E0029 ENGINE transport с новым GAME DLL; исполнение свежего ENGINE этим не подтверждается. Проверки RNG-владения прошли 58 случаев на 60 свежих GAME objects. ASan охватывает новый main и все 3 production GSC TU для presence/namespace/query; у owner инструментирован только новый main с обычными GAME objects. Прежние VM, selectors/wrappers и настоящие GAME read/current сохранены побайтно. Стоимость актора, полный активный тик и ориентир 2 мс остаются неизмеренными; simulation 50 мс / 20 Гц сохранена.

## E0047 — early getter binding, без speed hypothesis

Принят архитектурный допуск. CPU-время, настенное время и пиковая память функциональных children сохранены отдельно. Это baseline корректности и сравнение preflight; сопоставимого speed A/B и полного активного тика здесь нет. Стоимость актора и ориентир 2 мс требуют отдельных измерений. Шаг 50 мс / 20 Гц сохранён. Диагностический query доказывает transport и index_valid, а реальный model resolution перед GetInt1 пока подтверждён только неизменённым source-путём. Девять строк выполняют setup/admission под existing owner seal. Стоимость актора, actual GetPartName, полный активный тик и ориентир 2 мс не измерялись.

ENGINE control: `0238dee39591de0569b1cf0743cf3a360f5dc8ca` / `9c755f36d6928ba65c0c220f528a4896499c838d`; candidate: `ab2a21d5c1b272427b1fe6b091c60092cf570130`. Current-source getter baseline не является source A/B. Отдельные child CPU/wall/memory и результаты — [component-summary.json](evidence/iteration-0045/component-summary.json); исходники, binary hashes и config — [build-summary.json](evidence/iteration-0045/build-summary.json).

Проверки RNG-владения прошли 58 случаев на 60 свежих GAME objects; четыре базовых GSC-набора прошли 4 компиляции и 5 прогонов. Getter ASan инструментирует новый main и все 3 GSC TU; owner ASan — только новый main с обычными GAME objects. Прежние E0046 namespace/query/presence проверки служат reference для неизменённых тел и не объявляются новыми E0047 прогонами. Actual ENGINE observation использует прежний E0029 transport и отдельно привязанные parent E0046/fresh E0047 GAME DLL. Свежий ENGINE подтверждается только компиляцией; preflight advance не доказывает runtime GetPartName/isAI, Actor world, successful delta, startup/campaign/tick или ускорение. ASan scope указывается по фактически инструментированным translation units. Simulation 50 мс / 20 Гц сохранена.

## E0048 — failure-only diagnostics, без speed hypothesis

VPS: Windows Server2025 KVM,4 logical CPU,~8GiB RAM; MSVC14.52.37025 x86/SDK10.0.26100.0. Изменение направлено на корректность наблюдения неудачного preflight; speed hypothesis отсутствует. CPU/wall/peak working set/pagefile каждого функционального child сохранены отдельно. Три real ENGINE запуска имеют одинаковый профиль/ресурсы и подтверждают неизменность отказа/повторяемость metadata, не A/B стоимости native и не полный active tick. Новое ускорение и стоимость актора не установлены. Контроль: `df334ce2485c5ad10b07ad34272cba5164a6bd3e` / `ab2a21d5c1b272427b1fe6b091c60092cf570130`; кандидат src-tree `0fe962e5eb7495f8727f177ddc42b0a228895658`. CPU, wall и память сохранены отдельно в [компонентном отчёте](evidence/iteration-0046/component-summary.json). [Build/config pins](evidence/iteration-0046/build-summary.json). Simulation 50 мс / 20 Гц сохранена.

## E0049 — producer/resource DATA qualification, без speed hypothesis

VPS Windows Server2025 KVM,4 logical CPU/~8GiB RAM; MSVC14.52.37025 x86/SDK10.0.26100.0. Source performance candidate отсутствует. CPU/wall/peak working set/pagefile относятся к целому функциональному child (catalog parse, private input reads, decodes, DATA checks и stdout), не к одной query, актору или активному GAME tick. Plain/ASan — сравнение семантики при разной инструментации, не speed A/B. Новых ENGINE запусков не было; свежие четыре модуля имеют compile acceptance. Контроль: `460d19f9d804fd879207614ae7cd4e5b707399a5` / `0fe962e5eb7495f8727f177ddc42b0a228895658`; кандидат src-tree `0fe962e5eb7495f8727f177ddc42b0a228895658`. CPU, wall и память сохранены отдельно в [компонентном отчёте](evidence/iteration-0047/component-summary.json). [Build/config pins](evidence/iteration-0047/build-summary.json). Simulation 50 мс / 20 Гц сохранена.

## E0050 — stock source/Program syntax qualification, без speed hypothesis

VPS Windows Server2025 KVM,4 logical CPU/~8GiB RAM, MSVC14.52.37025 x86/SDK10.0.26100.0. CPU/wall/memory относятся к whole child original-file read+compile+public-syntax checks/stdout, не к VM execution, native handler, actor или GAME tick. Plain/ASan — сравнение семантики при разной инструментации, не speed A/B. Перфоманс-кандидат отсутствует; fresh4module compile acceptance отдельно от reference-only E0048 real ENGINE observations. Контроль: `2a11dac747bd4c3f4e3f97b51b4f7ecbf9e76eed` / `0fe962e5eb7495f8727f177ddc42b0a228895658`; кандидат src-tree `0fe962e5eb7495f8727f177ddc42b0a228895658`. CPU, wall и память сохранены отдельно в [компонентном отчёте](evidence/iteration-0048/component-summary.json). [Build/config pins](evidence/iteration-0048/build-summary.json). Simulation 50 мс / 20 Гц сохранена.

Пользователь запросил отдельный software OpenGL runtime experiment для наблюдения игры на VPS. Его software-render FPS не заменяет CPU-время GAME и не является текущим E0050 performance result.
