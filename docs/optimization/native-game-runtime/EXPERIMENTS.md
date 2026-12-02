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

Статус TODO, следующий точный опыт NGR-0103. Продолжить существующую карту самого дорогого архивного native geteye с 1,201 мс на выборочный инструментированный тик. Проверить [ActorEyeInvoke](../../../src/game/gsc_host/g_cod1_actor_look_host.inc#L162), [ActorFaceTagCurrent](../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L102), `ActorFaceQueryBones` и `G_Cod1ActorFaceTagMatrix/World`. Использовать существующие профили и XAnim/DObj fixtures.

Подготовить replay производственного пути с синтетическими валидными позами. Сохранить owner/reentry boundaries и исходные отказы при отсутствии доступной позы. Bind-eye fallback исключён требованиями сохранения поведения. После функционального baseline измерить allocations, copies, provider resolution, CPU, wall и память. Архитектурное изменение выбирать по установленной стоимости и доступной проверяемой границе. Реализация и результаты E0004 ещё отсутствуют.
