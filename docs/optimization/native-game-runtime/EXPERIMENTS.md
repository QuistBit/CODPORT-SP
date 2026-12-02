# Журнал опытов GAME

Для каждого нового опыта сохранять гипотезу, контроль, изменение, методику, результат и основание принятия либо отказа. Повтор отклонённого опыта требует новых данных. [Регламент](AUTOMATION.md) · [Измерения](BENCHMARKS.md)

**E0001. Компонентный стенд на исходной GAME**

Статус DONE, итерация 0001. Гипотеза состоит в том, что доступные производственные компоненты можно собирать и воспроизводимо проверять на VPS без графического клиента, сохраняя наблюдения по CPU, wall time и памяти.

Контроль — база `be32540c857f6b099eade25f843065263eb19c6b` с неизменёнными исходниками `src`. Изменение — standalone driver `tools/tests/run_native_game_runtime.py`, инфраструктура блокировки и постоянные документы. SHA-256 driver — `ec85a4756208598b74ea1c2466351b0c8f540b9a07362443cb503f800ededd7d`.

Методика использует MSVC x86, существующие GSC compare/value/storage/frame и XAnim clock/pose suites. Четыре раунда compare чередуют control/stack и stack/control, остальные suites повторяются по четыре раза. Всего выполнены 28 child-run после компиляции. `GetProcessTimes` даёт user и kernel CPU, wall измеряется отдельно, память фиксируется по peak working set и peak pagefile. Измеряемая область каждого child-run включает инициализацию процесса и все проверки стенда.

Результат PASS для всех suites и полной сборки `WolfSP.exe`, GAME, CGAME и UI. XAnim clock на один прогон проверил 362 differential steps, 106 partial steps, 1682 events, 58 packets при повторных шагах, 294 held sync, 4494 absent checks и один rollback. XAnim pose получил 626 одинаковых пакетов и декодированных поз, шесть атомарных отказов и все 263 mapped leaves. GSC value проверил 17 kinds, три exact int, два float bits, четыре отказа роста, 1000 transient atoms, 40 bound operations, в конце live allocations 0. Storage прошёл 11 callback fences, output boundaries и atomic remap, frame — четыре комбинации режимов. Некорректные rounds и duplicate suite корректно отказали с кодом 2. [Машинные данные](evidence/iteration-0001/components.json) · [Журналы](evidence/iteration-0001/component-logs.json) · [Сборка](evidence/iteration-0001/build-manifest.json)

В compare медиана CPU одного процесса control составила 179,6875 мс, stack — 54,6875 мс. Медианы wall составили 191,95575 и 59,7929 мс. Это сравнение двух имеющихся исполнителей на одной ревизии в данной нагрузке. Производственная ревизия в E0001 не менялась, полный SV тик и прирост нового native runtime не измерялись. Основание принятия инфраструктуры — успешные функциональные проверки, сборка, воспроизводимые команды и раздельный учёт ресурсов процесса. [Границы измерений](BENCHMARKS.md)

Проверка mutex подтвердила занятого владельца, код 75 для конкурента, release и восстановление после завершения процесса. Инфраструктура принята для последовательных heartbeat-запусков. [Проверка блокировки](evidence/iteration-0001/lock-check.json)

**E0002. Производственный replay float query**

Статус DONE по функциональному replay, итерация 0002. `tools/tests/actor_float_query_test.c` и `run_actor_float_query_test.py` используют полный производственный `g_cod1_actor_float.inc`, фактические layouts `g_local` и registries, исходные lease/entity/math функции и census operation. Внешние ENGINE и VM/Session authority services заданы явно отмеченными host fixtures. Suite `actor-float-query` добавлен в центральный driver. Архив stage-5 указывает 5,361711 мс собственного native времени и 73,23297% измеренного union при 0,008547 мс argv. Архив stage-6 даёт geteye 1,201 мс, setanim 0,951 мс, getclosestenemysqdist 0,546 мс, playsound 0,466 мс, gettagangles 0,361 мс и isstanceallowed 0,360 мс на выборочный тик. В stage-6 измерены 285 тиков с подробными QPC-границами. Таймеры и инструментирование влияют на стоимость. Эти данные определяют предмет replay, оценка полного тика VPS требует собственного измерения. [Stage-5](../evidence/native-actor-runtime/stage-5/profile/README.md) · [Stage-6](../evidence/native-actor-runtime/stage-6/cost/normal-input/README.md)

Гипотеза replay состоит в возможности воспроизвести результаты и границы владения фактического GAME query на VPS с управляемыми внешними authorities. Контроль соответствует производственной query до кандидата. Независимая гипотеза о стоимости подготовки snapshot проверяется в E0003.

Контроль использует фактическую функцию `src/game/gsc_host/g_cod1_actor_float.inc` до изменения. В x86 frame занимает 30864 байта, actor record 13376 байт, entity 3128 байт, sentient 152 байта. Диапазон трёх массивов snapshot занимает 7520 байт с offset 16840 до 24360. Это размеры данных и записей конкретной сборки.

Результат PASS для 357 функциональных cases в четырёх раундах контроля и четырёх раундах кандидата. Проверены float bits, порядок callback, изменения actor/body и registries, deletion, slot reuse, map epoch и owner, reentry, отказы выделения и захвата. Активный противник в строке 35 даёт observation owner HOLD. Неактивная строка 35 с team 2 допускает прежний результат ENEMY. Тихие бинарники отдельно прошли те же 357 cases. x86 ASan candidate прошёл 357 cases с пустым stderr, счётчик незакрытых allocations равен нулю. [Проверенный контроль](evidence/iteration-0002/components-control-verified.json) · [Кандидат](evidence/iteration-0002/components-candidate.json) · [ASan](evidence/iteration-0002/asan.json) · [Журналы](evidence/iteration-0002/component-logs.json)

Проверка обнаружила существующую границу ответственности. При `current=false`, введённом после последнего census validate, GAME может завершиться принятым результатом. Производственные [Session](../../../src/game/cod1_gsc/actor-float-session.inc#L64) и [VM](../../../src/game/cod1_gsc/actor-float-vm.inc#L94) проверяют актуальность после возврата provider и до публикации. Replay явно помечает соответствующий outer authority случай и выполняет fixture-проверку после GAME. Полный реальный Session/VM путь в этом опыте не запускается. Основание приёмки E0002 ограничено производственным GAME query, census и перечисленными внешними fixtures.

Дополнительно прошли существующие `run_actor_owner_clock_test.py` и `run_cod1_game_frame_work_test.py`. Первый охватил 280 matching transitions, 294 notes, 24 partial steps, десять callback/closure cases и 4096 dense edits. Второй проверил open/idempotence, разные тики, script resume, entity cursor/retire/parent, deferred tail, full drain и restart. Это частичное расширение P6, оставшиеся R43–R57 и save/restore задачи сохраняются. [Исторические регрессии](evidence/iteration-0002/historical-regressions.json)

**E-H01. Архивный typed FaceFrame patch**

Статус REJECTED для текущей автоматизации. Снятые проверки в архивном варианте составляли 0,1305 мс выборочного тика. Разница среднего полного серверного тика меняла знак между сериями. Архивный патч не принят в качестве следующего производственного изменения. Возобновление допускается при новых данных о стоимости и воспроизводимой функциональной границе. [Исходные измерения и патч](../evidence/native-actor-runtime/typed-faceframe/README.md)

**E-H02. Полный campaign headless**

Статус BLOCKED. В ENGINE dedicated пропускает `CL_Init`, доступны серверный DObj owner и precache, однако обычный campaign owner отказывает dedicated и продолжение startup требует локального игрока. Ограниченные graph/pose probes существуют отдельно. Оригинальные PK3 в проверенных Desktop и Downloads не найдены. Полный игровой запуск и измерение полного SV тика на VPS не выполнялись. Следующий этап P0 доступен через производственные компоненты, а полный запуск зависит от ресурсов и разрешённой интеграции. [Точки входа и ограничения](HANDOFF.md)

**E0003. Обнуление перезаписываемого census snapshot**

Статус REJECTED, итерация 0002. Функциональный replay E0002 завершён. Гипотеза состояла в том, что подготовка `R243ActorFloatGameFrame` записывает нули в три массива, которые ENEMY затем полностью перезаписывает. PATH и MOTION используют собственный sentient snapshot и оставляют эти массивы непрочитанными. Проверяемый диапазон начинается на `offsetof(sentients)` 16840 и заканчивается перед `offsetof(players)` 24360, длина составляет 7520 байт в frame 30864 байта.

Контроль сохраняет полный memset frame. Кандидат сохраняет прежнее обнуление prefix и suffix, размер allocation, active pointer, nonce и все callback. До первого возможного чтения ENEMY выполняет три полных memcpy. При отказе capture до публикации active выполняется free. Q/seal, lease, actor/body, ownSentient и поля player/census сохраняют прежнюю инициализацию, включая padding, участвующий в байтовых сравнениях.

Функциональная часть приёмки PASS. Контроль и кандидат воспроизводят 357 cases с прежними битовыми результатами, отказами, порядком callback и HOLD при allocation poison. Кандидат проходит x86 ASan. Count-серия охватывает 18 сочетаний варианта control/candidate, трёх размеров census и методов enemy/path/motion. Обнуляемая область frame сокращалась с 30864 до 23344 байт при прежних allocations, guards и остальных границах. [Контроль](evidence/iteration-0002/components-control-verified.json) · [Кандидат](evidence/iteration-0002/components-candidate.json) · [Счётчики](evidence/iteration-0002/query-counts.json) · [Патч](evidence/iteration-0002/candidate.patch)

Для performance использованы сохранённые тихие бинарники с выключенными observation counters и allocation poison. `tools/tests/benchmark_actor_float_query.py` переиспользует Windows API центрального driver. Fixture инициализировалась один раз на процесс, затем выполнялись 20000 ENEMY queries на 1, 32 либо 36 активных строках. Для каждой размерности завершены восемь пар с чередованием A/B и B/A, всего 48 child-run и 960000 queries. Замер охватывает весь дочерний процесс, включая первоначальную настройку, горячий цикл и завершающую проверку. CPU user/kernel, wall, peak working set и peak pagefile сохраняются отдельно. [Парные данные](evidence/iteration-0002/paired.json) · [Manifest входов и бинарников](evidence/iteration-0002/input-manifest.json)

| Активные строки | CPU control, медиана с | CPU candidate, медиана с | Медиана попарного CPU изменения | Wall control, медиана с | Wall candidate, медиана с |
|---|---|---|---|---|---|
| 1 | 0,671875 | 0,6953125 | +3,543743% | 0,7046537 | 0,7173826 |
| 32 | 1,1796875 | 1,203125 | +1,361111% | 1,2294713 | 1,2193499 |
| 36 | 1,25 | 1,234375 | −0,617284% | 1,2907394 | 1,3051514 |

Медиана peak working set равна 9003008 байтам для всех вариантов и размеров. Проценты вычислены по отдельным парам, их медиана отличается от отношения двух медиан абсолютного CPU. Устойчивый общий выигрыш не подтверждён, в двух размерах медиана CPU выросла. Уменьшение обнуляемого диапазона описывает объём записей и само по себе не подтверждает ускорение.

Решение E0003 — REJECTED. Производственный `g_cod1_actor_float.inc` восстановлен к HEAD `8c2ea85`, исходники `src` совпадают с принятым состоянием и полной сборкой итерации 0001. Приняты replay, regression и measurement-инфраструктура. Патч и данные отклонённого кандидата сохранены. Повтор подхода допускается только при новых данных. Стоимость полного SV тика, игровой маршрут и эквивалентность полного Session/VM этим компонентным опытом не устанавливаются.

**E0004. Производственный GETEYE replay**

Статус DONE по компонентному replay, итерация 0003, опыт NGR-0103. Использована существующая карта самого дорогого архивного native geteye с 1,201 мс на выборочный инструментированный тик, из них 0,844 мс отнесено к ownership. Профиль определяет выбор пути, его длительности включают инструментирование. [Архив geteye](../evidence/native-actor-runtime/stage-6/cost/normal-input/README.md)

`tools/tests/actor_eye_query_test.c` и runner переиспользуют float fixture с фактическими GAME records, исходными Goal/Look/Eye helpers, тремя производственными World wrappers, `C1AT14_MatrixAngles` и двухкостным `C1DObjWorldTag`. Центральный driver получил suite `actor-eye-query`. Matrix providers, FS/resources/clocks и внешняя VM authority явно представлены fixtures. Полная производственная resource/provider цепочка и SV тик в этом опыте не запускаются.

Control и candidate E0005 прошли по четыре раунда 834 cases. Тихие бинарники отдельно прошли те же 834 cases. MSVC x86 ASan candidate прошёл 834 cases с пустым stderr, retained allocations 0. На трёх routes подтверждены битовые результаты и trace. Матрицы проверены во всех 16 ячейках на включённых ±1000000, next float за границей, NaN, sNaN и Inf. Прежние результаты zero, shear, subnormal и signed zero сохранены. Девять FP cases на трёх routes подтвердили прежнюю очистку invalid sticky, точное сохранение остальных sticky bits, CW и MXCSR. [Контроль](evidence/iteration-0003/components-control.json) · [Кандидат](evidence/iteration-0003/components-candidate.json) · [ASan](evidence/iteration-0003/asan.json) · [Журналы](evidence/iteration-0003/component-logs.json)

Функциональная приёмка ограничена production ActorEyeInvoke и adapters при отмеченных fixtures. Полный GETEYE provider/ownership baseline выделен в NGR-0104. Bind-eye fallback исключён требованиями сохранения поведения.


**E0005. GETEYE через существующую матрицу тега**

Статус ACCEPTED по компонентным критериям и полной сборке, итерация 0003. Функциональный replay E0004 завершён. Гипотеза состоит в том, что ActorEyeInvoke оплачивает World adapter и преобразование углов, хотя публикует только translation. Существующий ActorLookTagMatrix выбирает те же scripted, mounted и unmounted providers с прежними fences. Во всех World wrappers положение копируется из matrix[12..14].

Кандидат добавляет private `ActorEyeMatrixOrigin` в `g_cod1_actor_look_host.inc`. Integer gate проверяет IEEE32 magnitude bits всех 16 ячеек не выше `0x49742400`, что сохраняет включённый диапазон ±1000000 и отказ для next float, NaN и Inf. Translation копируется из ячеек 12–14. ActorEyeInvoke вызывает существующий ActorLookTagMatrix с прежним выбором providers и fences. ActorLookPreparePose, EyeSnapshots, caller FP state, финальные range/output guards сохраняются. Проверки World adapters на локальных выходных буферах были избыточны для принадлежащей текущему вызову stack-памяти. Provider pose calculators, общие заголовки, ABI и клиентские области кандидатом не меняются. [Патч](evidence/iteration-0003/candidate.patch)

Функциональная часть приёмки PASS по E0004. Для face, turret и unmounted routes завершены по восемь тихих пар A/B и B/A с 40000 queries на процесс, всего 48 child-run и 1920000 queries. `benchmark_actor_eye_query.py` использует Windows API общего driver. CPU user/kernel, wall, peak working set и peak pagefile измерены отдельно. Контроль и кандидат используют одни входы и providers, observation counters выключены. [Парные данные](evidence/iteration-0003/paired.json) · [Счётчики](evidence/iteration-0003/query-counts.json) · [Manifest](evidence/iteration-0003/input-manifest.json)

| Route | CPU control, медиана с | CPU candidate, медиана с | Медиана попарного CPU изменения | Wall control, медиана с | Wall candidate, медиана с | CPU победы/равенства/проигрыши |
|---|---|---|---|---|---|---|
| face | 0,7109375 | 0,640625 | −11,248736% | 0,746975750 | 0,658498950 | 6/0/2 |
| turret | 0,6328125 | 0,59375 | −5% | 0,646005800 | 0,605558550 | 6/1/1 |
| unmounted | 0,6796875 | 0,6171875 | −9,015152% | 0,693451550 | 0,633681850 | 6/1/1 |

Победа означает меньший CPU candidate в отдельной паре. Проценты вычислены попарно, таблица сохраняет и абсолютные медианы. Не во всех парах выиграл кандидат, медиана CPU уменьшилась на каждом маршруте. Результат учитывает вариацию VPS и относится к указанным workload.

Медиана peak working set control равна 9502720 байтам для всех routes, candidate — 9488384, 9484288 и 9488384 байтам соответственно. Размер allocation EyeSnapshot сохраняется равным 16504 байтам, call context 104 байта, generic record 184 байта. Различие process working set не свидетельствует об уменьшении этих структур.

| Route | Buffer checks control/candidate | Scope checks обоих вариантов | Lease checks обоих вариантов | External fences/current callbacks |
|---|---|---|---|---|
| face | 27/19 | 15 | 17 | 6/6 |
| turret | 21/17 | 13 | 15 | 5/5 |
| unmounted | 23/19 | 15 | 17 | 6/6 |

На запрос обоих вариантов приходится одно allocation и одно free размером 16504 байта, один matrix call. Преобразования углов сокращены с одного до нуля. Снятые buffer checks относятся к принадлежащим текущему вызову локальным World adapter buffers, реальные caller/provider guards сохранены.

Счётчик `QueryCopy` изменился с 16504 до 16580 байт. Он включает новые 64 байта integer bit loads и 12 байт translation, а World copy и внутренние provider copies за его границей. Для суммарной стоимости копирования требуется общая область измерения, текущие числа характеризуют отмеченные сайты. [Счётчики по маршрутам](evidence/iteration-0003/query-counts.json)

Решение E0005 — ACCEPTED по компонентным критериям и полной сборке. Прежние результаты, отказы, callback/FP/range boundaries подтверждены, преобразование неиспользуемых углов исключено, попарная медиана CPU уменьшилась на всех трёх routes. Производственное изменение ограничено private helper и использованием существующего matrix adapter в `g_cod1_actor_look_host.inc`. Полная сборка `WolfSP.exe`, GAME, CGAME и UI завершилась PASS. Источник сборки — parent `ca9622eb034d59bb01b851d7ce15d2bf01ce92e8` с принятым патчем E0005, src-tree `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4`. [Манифест сборки и бинарников](evidence/iteration-0003/build-manifest.json)

Результат ограничен адаптерным workload с явно отмеченными fixtures. Полный ресурсный путь, реальные внутренние provider ownership операции, игровой маршрут и полный активный SV тик остаются отдельными проверками. Для игровой приёмки использовать реальные ресурсы и все три routes с прежними flags, callbacks и events.

**E0006. GETEYE provider и ownership baseline**

Статус PASS по ограниченной компонентной приёмке, итерация 0004, задача NGR-0104 остаётся IN_PROGRESS. Исходная production версия — `32f213b0045bd21b65224c41e13ba5073b856975`, `src` неизменён. Реализован baseline group helper/cache для продолжения карты `ActorFaceTagCurrent`, `ActorFaceQueryBones` и `ActorGroupQueryBones`. Архив geteye включает 0,844 мс ownership внутри 1,201 мс обработчика, поэтому адаптерная и group/cache приёмка сохраняют собственные границы.

Конкретная граница — реальные GAME lease/layout structs, `ActorServerBonesFor` в `g_cod1_actor_dobj_bones.h`, `ActorGroupTagBank/QueryBones` и производственные bank/nodes/sample/sparse build/world операции. `actor_bone_provider_test.c` и runner используют синтетические DObj на 55 костей и 84 typed clips. Внешние resource FS, clock selection, provider fences и reentry не исполняются. Stale-owner test вызывает actual `ActorLeaseValid` перед helper, сам helper внешнюю authority не восстанавливает. [Карта границ](evidence/iteration-0004/provider-boundaries.md)

Четыре раунда по 225 cases прошли, тихая timing-сборка и debug MSVC x86 ASan отдельно прошли 225 cases, retained allocations 0. Матрицы sparse и dense совпали побитово. Проверены cache hit, смена placement, key fields и resource identity, controller signed zero, phases/weights, turret receipt/epoch, gun generation/tree, retirement и stale plans, переполнения, отказы выделения и сохранность output. [Компонент](evidence/iteration-0004/provider-components.json) · [ASan](evidence/iteration-0004/asan.json)

Существующая серия девяти suites завершила 40 процессов PASS, новый компонент добавил четыре. Всего десять suites и 44 функциональных процесса, quiet/ASan учтены отдельно. [Existing components](evidence/iteration-0004/existing-components.json)

Финальный baseline содержит восемь повторов трёх modes для трёх providers, 72 процесса и 12384000 queries. Warm использует 500000 queries на процесс, cold/dense по 8000. Медианы CPU в мкс/query для warm/cold/dense составили unmounted 1,859375/38,0859375/68,359375, dismount 1,953125/62,5/106,4453125, mounted 1,84375/62,5/105,46875. Это исходная стоимость трёх workload одной ревизии. [Методика и память](BENCHMARKS.md) · [Baseline](evidence/iteration-0004/baseline.json)

Девять observation-процессов по десять queries подтвердили warm plans 10, reset/sample/build 1 и шесть sampled/built rows, copies 560 байт. Cold дал по десять reset/sample/build и 60 rows, copies 5600 байт. Оба режима выделяют один binding и завершаются с live 0. Dense group counters равны нулю по области инструмента, фактически выполняются `C1AST14_Sample` и `C1AD14_Build` всех 55 костей. У mounted/dismount cold меняется phase[8] group 0 с синтетическими clip intervals 0, поэтому итоговая матрица может оставаться прежней. Измеряется invalidation и повторный six-row build данного набора. Unmounted использует animated clip 0 с 25 intervals. [Счётчики](evidence/iteration-0004/query-counts.json)

Решение E0006 — PASS для конечного group/cache baseline. Production кандидата и ускорения новой ревизии в этом опыте нет. Сохраняются прежняя production сборка и открытые внешние provider/ownership границы. [Manifest](evidence/iteration-0004/input-manifest.json) · [137 raw logs](evidence/iteration-0004/component-logs.json)

**E0007. Warm ready target без локального zero-plan**

Статус REJECTED, итерация 0005. Исходная production версия — `de60127dcb7c1b229ff76b33a89dcdac0678175c`. Гипотеза касается создания и копирования локального плана с нулевым числом строк. Кандидат group query после существующих input/key checks проверял `C1DObjBoneReady` и вызывал прежний `C1DObjWorldTag` для готовой целевой кости. Cold path, input/key checks и численные World guards сохранялись. [Сохранённый патч](evidence/iteration-0005/candidate.patch)

Статический разбор помещает новую ветвь после прежних bank/input/key/reset operations. Старый ready PlanBone создавал только локальный count 0 plan, не менял cache/pose/revision и не доходил до Build. Оба пути вызывают тот же WorldTag с output/cache alias guard, численными отказами и четырьмя native transforms. Stable ready cache при MAX revision/serial сохраняет прежний допуск, изменённый ключ с исчерпанным reset отказывает прежним путём. Предпосылки — валидные immutable resource/topology, lease после внешней authority и отсутствие несогласованной параллельной записи в cache. [Доказательство границы](evidence/iteration-0005/fast-path-proof.md)

Контроль прошёл четыре центральных раунда по 384 cases, кандидат — все десять suites по четыре раунда, суммарно 48 центральных функциональных процессов. Quiet control/candidate и candidate ASan отдельно прошли по 384 cases с retained allocations 0. Холодные/тёплые запросы, stale plans, failures, invalidation, численные и alias guards прошли. Расширенный fixture и gated paired tool приняты как инфраструктура. [Контроль](evidence/iteration-0005/components-control.json) · [Кандидат](evidence/iteration-0005/components-candidate.json) · [Quiet и ASan](evidence/iteration-0005/standalone-checks.json)

Критерии performance-приёмки объявлены до измерений. Функциональные, ASan, числовые результаты и guards должны пройти. Совокупная медиана попарного CPU изменения 24 warm-пар должна быть не выше −2%, кандидат должен выиграть не менее 16 из 24 warm-пар. Медиана отдельного warm provider не должна превышать +2%, отдельного cold provider +3%. При неясном результате либо невыполнении критериев кандидат отклоняется, patch и evidence сохраняются, собственное production изменение восстанавливается. Архитектурное объяснение без подтверждённых данных оригинала не заменяет эти критерии.

Финальная сравнительная серия завершила восемь пар A/B и B/A для каждого из трёх providers и двух modes. Warm использует 1000000 queries на процесс, cold 8000, всего 96 процессов и 48384000 queries. Dense production path использован для функционального сравнения. Производственный контроль и кандидат собраны отдельно, измерение выполнено `compare_actor_bone_provider.py` с отдельными CPU, wall и памятью. [Выборки](evidence/iteration-0005/paired.json)

Новые FP assertions проверяют CW, MXCSR и exception flags, полный x87 stack oracle в эту проверку не входит. Полные 55-bone матрицы сопоставлены функциональным numeric oracle.

Временная серия проверила receipts каждой пары, iterations/provider/mode и checksum translation. Этот checksum характеризует translation в benchmark workload. Полный матричный oracle относится к функциональной серии. Компиляторы завершены до 96 performance-процессов.

| Provider | Медиана попарного warm CPU изменения | Медиана попарного cold CPU изменения |
|---|---|---|
| unmounted | −2,6011994% | +5,55555556% |
| dismount | −0,8510168% | −0,111234705% |
| mounted | −3,4785239% | 0% |

Совокупная медиана 24 warm-пар равна −2,621336996%, победы/равенства/проигрыши 14/2/8. Требование минимум 16 побед не выполнено. Unmounted cold превысил порог +3%, его попарная медиана CPU delta соответствует одному кванту 15,625 мс при длительности около 0,28 с. Этого недостаточно для утверждения подтверждённой регрессии, заранее объявленные условия приёмки также не выполнены. [Подробные CPU/wall/memory](BENCHMARKS.md)

Решение E0007 — REJECTED по предварительно объявленным критериям. Patch, функциональные проверки, count-серия и временные выборки сохранены. Повтор подхода требует новых значимых доказательств. Следующий точный шаг в NGR-0104 — производственный `ActorFaceTagCurrent/QueryBones` owner-boundary replay с прежними внешними FS/current fences и архивной картой ownership. Новый идентификатор опыта выбирается при формулировании этого следующего опыта.

Собственный production hunk восстановлен к принятому HEAD, src-tree снова равен `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4`. Полная сборка и архив итерации 0003 сохраняют соответствие production исходникам. [Машинное решение](evidence/iteration-0005/decision.json) · [Provenance](evidence/iteration-0005/input-manifest.json)

18 count-процессов подтвердили warm plans 10 у контроля и 1 у кандидата при прежних остальных work/copy/allocation counters. Собственный production diff после восстановления пустой, девять контрольных source hashes совпадают с текущими файлами. [Count control](evidence/iteration-0005/counts-control.json) · [Count candidate](evidence/iteration-0005/counts-candidate.json) · [Проверка восстановления](evidence/iteration-0005/restored-state.json)

**E0008. FACE Current/Fence ownership baseline**

Статус PASS по ограниченной baseline-приёмке, итерация 0006, задача NGR-0104 остаётся IN_PROGRESS. Исходная production версия — `f8bd0f5dad02f1305eebc2e66f09c96a1e8b653e`. `actor_face_owner_test.c` выполняет фактические `ActorFaceTagCurrent`, `ActorFaceTagFence`, `ActorGenericReadOwnerCurrent`, GoalBuffers/Lease и реальные GAME types. Resource readiness, clock selector и external current services задаются fixture preconditions. Production ActorFaceTagPrivate включён через узкий ENGINE storage leaf. Полные FS/resources, GSC VM и matrix-provider chain лежат за текущей границей.

Статический разбор разделяет Current, Fence и внешние acquisition boundaries. Current сравнивает полный actor/entity snapshot и проверяет заголовок перед notify dereference. Fence выполняет Current, external current и повторный Current. FS fences и source-pose callbacks остаются отдельными входами. `ActorXAnimAcquire`, reimport и ClosureView не выполняются внутри Current. Readiness и broad storage fixture leaves не подтверждают настоящий resource chain либо live storage scans. [Карта E0008](evidence/iteration-0006/face-owner-boundaries.md)

Каноническая серия прошла четыре раунда по 168 cases, quiet и MSVC x86 ASan также прошли 168 cases с retained allocations 0. 34 post-callback mutations выполнены после первого успешного Current и проверяют Fence 0 при ровно одном callback. Проверены header-first отказ для bad notify pointer, same-address/new identity, freed old operation, private/staging/source/jumper и контракт наблюдаемости generic payload. Нормальные traces Current/Fence — `VG` и `FVGCVG`. С существующими компонентами выполнены 11 suites и 48 центральных функциональных процессов. [Компонент](evidence/iteration-0006/face-components.json) · [Quiet/ASan](evidence/iteration-0006/standalone-checks.json)

Baseline одной production версии завершил 32 процесса по 500000 queries, восемь повторов current/fence при 1/32 actors, всего 16000000 queries. Timing использует scripted 1, generic.used 1, sourcePose/jumper 0 и AVX2 1. Контексты выбираются последовательно через volatile function pointer. Медианы CPU мкс/query — 1,109375/2,234375 для current/fence при одном actor и 1,6875/2,8125 при 32 actors. CPU включает dispatch, выбор контекста и инициализацию. [Выборки](evidence/iteration-0006/baseline.json) · [Методика](BENCHMARKS.md)

Четыре counted-процесса по десять queries прошли invariants. На Current приходятся два GoalBuffers, один Lease, header span 184 байта, actor span 13376 и entity span 3128 байт. Шесть storage-service calls включают четыре zero-size, фактически ActorFaceTagPrivate обходится дважды. Fence удваивает Current и spans, добавляет один external current. Requested spans описывают аргументы сравнений, физические чтения и копирования этим счётчиком не установлены. [Счётчики](evidence/iteration-0006/counts.json)

Receipt gating проверяет N/mode/actors/accepted/checksum. Отрицательная protocol-проверка с x86 бинарником exit 0 без FACE receipt дала ожидаемые driver exit 1 и failed report. [Protocol check](evidence/iteration-0006/protocol-failure-check.json)

E0008 принят как конечный baseline и regression-инфраструктура. Production исходники и src-tree `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4` сохранены. Следующий точный scope в NGR-0104 — actual `G_Cod1EntityStorageProtected` wrapper и `ActorControllerPrivate` с полной fixed-capacity/NamesPrivate обработкой, при явно контролируемых прочих nested Turret/Generic/resource leaves. E0007 сохраняет решение REJECTED. [Manifest](evidence/iteration-0006/input-manifest.json)

**E0009. StorageProtected/ControllerPrivate baseline**

Статус PASS по ограниченной baseline-приёмке, итерация 0007, NGR-0104 остаётся IN_PROGRESS. Исходная production версия — `7e5fa254e92968ddcc2039cd4b213be454cddb7d`. `actor_controller_storage_test.c` выполняет фактический `G_Cod1EntityStorageProtected` wrapper, `ActorControllerPrivate` и `ActorGenericNamesPrivate` с полной ёмкостью 2078 и реальными types. Остальные nested storage leaves, включая AnimationPrivate, заданы controlled fixtures. Полная storage/resource chain и GAME остаются отдельными границами.

Статический разбор выделяет 16 address-overlap source sites при полном наборе ненулевых указателей. Они защищают диапазоны адресов, чтение payload этим наблюдением не устанавливается. NamesPrivate защищает полную ёмкость 2078, включая tail при nameCount 0. Expected может заимствовать опубликованное дерево, stage/payload сохраняют изменяемость. Private predicate не вызывает callbacks, Scope/Current authority и lifetimes остаются отдельными обязанностями. [Карта E0009](evidence/iteration-0007/controller-storage-boundaries.md)

Четыре канонических раунда по 195 cases, quiet и MSVC x86 ASan прошли. С существующими 11 suites/48 процессами получены 12 suites и 52 центральных функциональных процесса. Actual scripted_resources prefix включён до FaceFrame. Размеры operation/expected/faceFrame — 68384/84720/66304 байта. [Компонент](evidence/iteration-0007/storage-components.json) · [Quiet/ASan](evidence/iteration-0007/standalone-checks.json)

Baseline завершил восемь повторов четырёх empty/occupied × controller/wrapper workloads, по 32000000 queries на процесс, всего 32 процесса и 1024000000 запросов классификации адреса. Медианы CPU нс/query — empty controller 24,90234375, empty wrapper 79,58984375, occupied controller 38,330078125, occupied wrapper 87,890625. Полная CPU/wall/memory методика находится в [BENCHMARKS.md](BENCHMARKS.md), первичные данные в [baseline.json](evidence/iteration-0007/baseline.json).

Четыре counted-процесса по десять queries прошли invariants. Included production overlap calls на direct query — 12/15 для empty/occupied, wrapper добавляет десять и даёт 22/25. Direct Animation leaf вызывается один раз, wrapper использует 22 controlled leaf calls. NamesPrivate — 0/1, полная capacity 2078 сохраняется. Полный production source содержит ещё один animation overlap, которого нет в direct included count. 449804 logical range-extent sum не устанавливает физическое чтение payload. [Счётчики](evidence/iteration-0007/counts.json)

Отрицательный protocol check финального driver подтвердил ожидаемый отказ и сохранённый failed report, CLI limit 100000000 соответствует child. E0009 принят как конечный baseline и regression-инфраструктура, production diff пустой и src-tree `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4` сохранён. [Protocol](evidence/iteration-0007/protocol-failure-check.json) · [Manifest](evidence/iteration-0007/input-manifest.json)

Следующий точный scope в NGR-0104 — actual TurretStoragePrivate→GenericPrivate→clip/resource ranges с packed/split banks и empty/occupied owners. Остальные leaves сохранить явно контролируемыми. Полная private chain и GAME требуют отдельных подтверждений. Отклонённые production гипотезы сохраняют свои решения.

**E0010. Turret/Generic/clip/bank range baseline**

Статус PASS по ограниченной baseline-приёмке, итерация 0008, NGR-0104 остаётся IN_PROGRESS. Исходная production версия — `e10b5ddadec62f9032147d2c0c6bf6a39eec1bc9`. Fixture выполняет actual Turret/Generic/XAnim/Names/Clip predicates и реальные layouts, DecodePair/packing, выбранный reset и sealed Create test. Использованы 42 Generic и 44 Turret pairs синтетических one-bone clips, actor capacity 32, clone pool 2 и вручную подготовленные sparse arrays capacity 3. Прочие Init/partial body leaves контролируются.

Статическая карта сохраняет защиту всех 32 slots независимо от used, sparse capacity+1 sentinel/spare и полного clone triple. Extent относится только к immutable clips, split holes сохраняют точные границы. Packed clips и padding всего sealed bank остаются private. Publication/reset/clone-pool/native-realloc lifetime описаны отдельно, outer authority, FS, payload и gameplay новым range replay не подтверждаются. [Карта E0010](evidence/iteration-0008/resource-storage-boundaries.md)

Четыре канонических раунда по 1595 cases, quiet и MSVC x86 ASan прошли. С прежней regression выполнены 13 suites и 56 центральных функциональных процессов. После коррекции комментария split reset все три финальных варианта пересобраны из окончательного источника. Source/generated inputs связаны только с финальными вариантами и существующими 12 suites. [Компонент](evidence/iteration-0008/resource-components.json) · [Quiet/ASan](evidence/iteration-0008/standalone-checks.json)

Строгий первоначальный замер остановился при allocator-dependent смене Turret extent membership Generic-hole probe. Его driver/report сохранены как диагностика. Финальный driver группирует результаты по actors/scenario/generic_extent_contains_input/turret_extent_contains_input и не объединяет geometry strata. 80 финальных процессов по 500000 queries дали 40000000 запросов, десять strata с фактическим n 8, outside/empty g0-t0 и holes g1-t0. Initial g1-t1 не включён в эти медианы. [Baseline](evidence/iteration-0008/baseline.json) · [Drift report](evidence/iteration-0008/geometry-drift-report.json)

Медианы CPU мкс/query для actor 1 по empty/packed-outside/packed-hole/split-outside/split-hole — 0,9375/0,359375/0,796875/0,375/1,46875, для 32 — 1,34375/0,671875/1/0,6875/1,84375. Timing flags native_anim_enabled 1, clone_pool_entries 2, sealed false, input_bytes 1. Packed timing использует individual packed allocations. Sealed whole-bank Create/reset проверен функционально. Counted 80 процессов N 10 валидированы по receipts и geometry strata. [Методика](BENCHMARKS.md) · [Счётчики](evidence/iteration-0008/counts.json)

Оригинальные 16 PK3 обнаружены в `C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main`. Existing original-resource Training witness на tick 25000, owners 199/228 и TAG_EYE 77 подтвердил 9 cold rows, 0 repeat rows, 104/104 model rows и recorded world matrix побитово. Три GAME group providers проверили 8 poses × 104 bones на 84 stock clips, quaternions/matrices/world tags совпали побитово. Fire-only phase изменил 103 матрицы при прежних generic weights. Дополнительный original-group MSVC x86 ASan PASS. Две original functional проверки и original ASan учтены отдельно от 56 центральных процессов. [Метаданные, команды и хеши](evidence/iteration-0008/original-resources.json)

E0010 принят как конечный baseline и original-resource validation, production исходники сохранены. Assets blocker разрешён. Следующий приоритет — P0/NGR-0004, существующие real-resource GAME probes с проверенными gate/config. Full campaign startup/player lifecycle и полная private chain сохраняют отдельную приёмку. Извлечённые коммерческие файлы остаются в ignored build, публикуются результаты, хеши и имена. E0007 сохраняет решение REJECTED. [Manifest](evidence/iteration-0008/input-manifest.json)

**E0011. Existing real-resource GRAPH invocation**

Статус PASS_BOUNDED_GRAPH, итерация 0009, P0/NGR-0004. Исходная версия — `0d9776522aef0bc9b3c65344792e0e3ed02aef1c`, переиспользована полная ENGINE/GAME сборка src-tree `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4`. Производственных изменений и performance-кандидата нет. Гипотеза — существующий dedicated GRAPH probe с оригинальными ресурсами выполняет реальные early program, native constructors и ENGINE→GAME graph resource publication до независимой границы campaign/player lifecycle. [Статическая карта](evidence/iteration-0009/headless-probe-boundaries.md)

Метод — isolated runtime profile, dedicated 1, native GAME, оригинальные Training map/GSC и 16 PK3 в Steam Main. Существующие gates выставлены перед fresh map, client startup 0 и graph startup 2. После spmap training выполняются prepare, pre-check, continue, post-check и explicit completion marker с quit. Выбранные бинарники, полный config и launch command сохранены в receipt. Client/shared/ENGINE и исходные GSC сохранены, fake player не создавался. [Manifest](evidence/iteration-0009/input-manifest.json)

Окончательный `graph-accepted` завершился с exit 0, `commands_completed=true` и классификацией `GRAPH_PUBLISHED_CONTINUATION_REFUSED`. Early program и native constructors исполнились, graph publication имеет receipt 1, nodes 199, links 2234, BeginRefs 20. Pre-continue check сохранил counts и target_status 2. Это подтверждает bounded graph acquisition/build/publication с owner fences, traversal grant не подтверждён. [Процессы и receipt](evidence/iteration-0009/graph-probe.json) · [ENGINE/GAME logs](evidence/iteration-0009/engine-logs.json)

Continue отказал в `maps/_load` на строке 51 с `state field/script receiver requires an entity or level`, stack содержит `maps/_load::main/8550` и `maps/training::main/3426`. Какой operand вызвал receiver error, не установлено. Общий client lifecycle blocker подтверждён отдельно статическим аудитом. Session не started, graph check после continue отсутствует, frame-smoothing receipt `opened=0`. ENGINE при startup штатно вызывает 3+1 settling GAME_RUN_FRAME, поэтому receipt не означает отсутствие любых GAME frame calls. Продолжение, полный campaign startup и полный активный тик не приняты. Pose route отдельно BLOCKED из-за отсутствующего `scripts/gsc_tests/r236_turret_pose_probe.gsc`.

Сохранены четыре процесса. `graph-first` и `graph-final` относятся к exploratory версиям runner, `graph-accepted` и `watchdog` — к окончательной. Их времена не агрегируются. Окончательный graph CPU 76,46875 с, wall 78,2119586 с, peak working set 434081792 байта, peak pagefile 593272832 байта охватывают полный startup/resource/constructor/failed-continue/shutdown process. Это не tick CPU и не сравнение ревизий. [Методика](BENCHMARKS.md)

Семь protocol cases PASS отделяют exit 0, handled gate refusal, неполные команды, неуспешный process и watchdog от принятого graph receipt. Реальный watchdog 1 с завершил и reap собственный child с итоговым exit 1, WolfSP после проверки отсутствует. Manifest содержит SHA-256 16 PK3 и четырёх entries без ресурсных байтов. E0011 принят только в указанном bounded scope. Следующий шаг P6/NGR-0604 интегрирует принятые original-resource witness/group suites в central driver через `--main`, с полным report, изолированными outputs, exact hashes/logs и missing-assets refusal. Это автоматизация существующих проверок, затем P1/NGR-0104 outer native owner/provider chain. E0007 остаётся REJECTED. [Protocol](evidence/iteration-0009/protocol-checks.json)

**E0012. Original-resource suites в central driver**

Статус ACCEPTED_INTEGRATION, итерация 0010, P6/NGR-0604. Исходная версия — `ad2b52c11b9af227a3e5efd0517ae11d27f92065`, производственная src-tree `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4` сохранена. Гипотеза — уже принятые original-resource witness/group checks можно воспроизводимо включить в central driver через явный `--main` с полным report и provenance, не сохраняя коммерческие bytes в retained outputs. Это инфраструктурная интеграция E0010, без нового performance-кандидата или повторного исследования witness. [Исходный план](evidence/iteration-0009/next-regression-integration.md)

Предварительные критерии требуют отдельно именованных `dobj-bone-witness` и `dobj-group-provider`, фактического `--witness` и original Training tick/104 bones marker, markers трёх providers, 8 poses × 104 bones, 84 stock clips и прежних bitwise/phase checks. Явно запрошенный resource suite при missing inputs либо markers обязан отказать, exit 0 сам по себе недостаточен. Прежние suites без `--main` сохраняются. Extraction/compile выполняются до измеряемого child, private temporary inputs удаляются после success/failure, retained outputs содержат commands, EXE, dependencies, hashes, stdout/stderr и resource metadata.

Реализация меняет central `run_native_game_runtime.py`, добавляет `native_game_resource_suites.py` и read-only `verify_native_game_resource_manifest.py`. Numeric C, GAME/ENGINE, исходные GSC и интерфейсы не менялись. Report schema 2 сохраняет default 13 suites без Main и выбирает 15 при Main. Resource preparation проверяет witness identity/header, восемь model/parts и accepted 84 clips явными checks, работающими под `-O`. Private runtime cwd отделён от retained compiler/runtime logs и binary/dependency/resource metadata. [Граница интеграции](evidence/iteration-0010/resource-regression-boundaries.md)

Основной central run выполнил 15 suites по четыре раунда, 64 native functional runs с обоими GSC compare backends. Без assets прошли прежние 13 suites, один раунд и 14 runs. Две resource suites под Python `-O` дали ещё два runs. Итого 80 positive native runs, два preparation `--names` отдельно. Exact Training witness и group provider markers вместе с прежними bitwise/phase checks прошли. [Central](evidence/iteration-0010/components.json) · [Asset-free](evidence/iteration-0010/without-assets.json) · [Python -O](evidence/iteration-0010/optimized-python.json)

Восемь negative checks прошли. Отказывают missing/nonexistent/empty Main, build/output внутри защищённой original installation, corrupt resource SHA под `-O`, genuine native exit0 без original witness marker и отсутствующий dependency manifest. Marker-negative исполняет actual bone EXE без `--witness`, получает synthetic-only exit0 и expected failed central report. Corrupt input и marker refusal сохраняют failed reports/logs и удаляют temporary inputs. Все шесть private directories фактически удалены. [Protocol и cleanup](evidence/iteration-0010/protocol-checks.json)

Приёмка требует отдельно functional report и strict compiler provenance gate. Новый read-only verifier проверяет emitted JSON, actual Data.Source/Includes, существование in-repo dependencies и связь dependency JSON/binary/compile command hashes. Все шесть resource builds прошли. Настоящий CLI verifier отказал report со статусом passed при отсутствующем dependency file. Root manifest сохраняет 32 compiled binary records, 20 emitted dependency manifests, шесть из них resource, 26 generator manifests и 126 raw log pairs. [Dependency checks](evidence/iteration-0010/resource-dependency-checks.json) · [Manifest](evidence/iteration-0010/input-manifest.json) · [Итог](evidence/iteration-0010/validation-summary.json)

E0012 принят по интеграционным критериям. Direct-child CPU/wall/memory — функциональные diagnostics, измерение нового ускорения отсутствует. Production diff пустой, полная GAME сборка переиспользована, новый ASan не запускали, original ASan E0010 сохранён отдельно. Full campaign, полный активный тик и pose route сохраняют прежние отдельные blockers, E0011 GRAPH proof и E0007 REJECTED сохранены. Следующий P1/NGR-0104 проверяет actual ActorFaceTagRead/Resource под Current/Fence с original Foley composition и FS reentry/unwind. [Точный следующий план](evidence/iteration-0010/next-face-resource-replay.md)
