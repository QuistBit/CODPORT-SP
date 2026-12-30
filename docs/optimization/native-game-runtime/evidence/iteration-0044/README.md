# E0046 — bounded R191 admission

## Accepted E0046 summary

ACCEPTED_INDEPENDENT_R191_ACTOR_PRESENCE_ADMISSION_BOUNDED.

Свежая V2-матрица isAI прошла 136 групп:24 контрольных и 112 кандидата, legacy/stack и plain/ASan. Четыре точных сравнения сохранили прежнюю политику каждого backend. Основной R107 Session обходится без RNG и AnimTree namespace. Регрессии namespace 104, query 96 и четыре GSC-набора с 4 компиляциями / 5 прогонами прошли. В четырёх настоящих ENGINE-наблюдениях контроль остановился на isAI:96, кандидат с отдельным R129 дошёл до GetPartName:479; модуль не указан. Без ATR кандидат выбирает presence независимо; GetMoveDelta:752 остаётся прежней границей без отдельного провайдера.

Свежая Windows x86 сборка ENGINE/GAME/CGAME/UI и её provenance прошли. Все 60 GAME objects закреплены после cl и до/после LTCG; подтверждены 54/5/1 контексты заголовков и фактические Source/Include для четырёх изменённых файлов. Хеши модулей и параметры сохранены в build-summary.json. Проверки RNG-владения прошли 58 случаев на 60 свежих GAME objects. ASan охватывает новый main и все 3 production GSC TU для presence/namespace/query; у owner инструментирован только новый main с обычными GAME objects. Прежние VM, selectors/wrappers и настоящие GAME read/current сохранены побайтно.

Accepted totals: 136 presence (24 control / 112 candidate), 104 namespace, 96 query refusals, 58 owner, 4 ENGINE observations, broad 4 compiles / 5 runs, 4 exact presence comparisons. Observed successful ENGINE delta queries: 0; accepted successful delta queries: 0. No genuine isAI invocation/Actor world/full startup/tick/speed acceptance.

Build wrapper and V1 oracle failures remain in attempt-notes.json. Existing legacy LTR / stack RTL policy is preserved; the V2 oracle repair changes only one runner expected-output line, with no C/VM/GAME body change for that repair.

Принят архитектурный допуск. CPU-время, настенное время и пиковая память функциональных children сохранены отдельно. Разные нагрузки control 12 / candidate 56 и четыре ENGINE-профиля не образуют сопоставимый speed A/B. Стоимость актора, полный активный тик и ориентир 2 мс ещё требуют измерения. Шаг 50 мс / 20 Гц сохранён. V1 oracle был исправлен одной строкой expected output согласно уже документированной native policy legacy LTR/stack RTL; C, VM и production не менялись. Для этой небольшой правки новый ZIP и сервер скачивания не создаются. Доступный E0045 архив относится к исходникам 3ddb2df. Свежие E0046 модули, SHA256 и параметры опубликованы в build-summary.json. Наблюдения используют известный E0029 ENGINE с отдельными контрольным E0045 и новым E0046 GAME DLL; свежий собранный ENGINE этим прогоном не проверен.

Next: NGR-0117B4D2B2C: подключить существующий general model-part Session selector и GAME clock/resource facade к настоящему early Actor-prefix пути, сохранив прежние ветки и проверки ready-map/time/resource/scene. Следующая фактическая preflight-граница — GetPartName, строка 479, модуль неизвестен. Новый VM API или изменение renderer/DObj для синтаксического допуска не требуется. Отдельно проверить вызов в RUNNING и INIT/Actor construction, а также реальную поддержку ABI74 ресурсного getter в ENGINE. Далее продолжать Actor lifecycle, required-tree closure и dynamic8 с отдельными доказательствами.

[Final readback](final-readback.json) · [Qualified build](build-accounting-readback.json) · [Safe ENGINE metadata](engine-readback.json) · [Comparison rules](comparison-summary.json) · [Finite source plan](isai-case-plan.json).

## Retained reproduction notes

# E0046 reproduction notes

This evidence belongs to parent3ddb2df and candidate src-tree9c755f36d6928ba65c0c220f528a4896499c838d. Scope is independent admission of the existing R191 provider. New private Session API requires existing entity/state/names/scalar-switch/results capabilities; it enables no RNG, AnimTree, root-map, turret, Actor or readiness state. The genuine early GAME binding uses the existing Actor-prefix opt-in and skips the old map/turret paths.

Reproduce on this Windows VPS with the recorded MSVC x86 / SDK context and immutable B44 control receipt. Use fresh output directories:

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
$B = "build/native-game-runtime/iteration-0044"
python -B tools/tests/run_gsc_actor_presence_test.py --build-dir "$B/control-plain-repro" --control
python -B tools/tests/run_gsc_actor_presence_test.py --build-dir "$B/candidate-plain-repro"
python -B tools/tests/run_gsc_actor_presence_test.py --build-dir "$B/candidate-asan-repro" --asan
python -B tools/tests/run_gsc_actor_presence_test.py --build-dir "$B/control-asan-repro" --control --asan
```

The accepted directories end in `-v2`. Control source contains all1845 parent src files without overlays. `control-archive-transport.json` records exact Git blobs or CRLF-export/LF-canonical equality. All four GSC compile units and actual Source/Include captures are retained. The source-owned C fixture has diagnostic typed leaves and no GAME authority. R107 is the primary no-RNG constructor; only three metadata groups use the dynamic factory.

V1 native candidate completed56 groups with exit0, while Python rejected the stack arity effect-order oracle. V2 changes one expected stack array and rebuilds all four configurations. The existing original-emitter research and global getent witness already distinguish legacy LTR and stack RTL. See [plan](isai-case-plan.json), [comparisons](comparison-summary.json), and [attempts](attempt-notes.json). No new original-order investigation or VM/C change was accepted.

Actual dedicated ENGINE commands/configs are in each safe report from the four fixed side/case pairs. The root helper is `work/native-automation/iteration-0044/run_isai_engine_e46.py`; accepted command arguments, process identity/deadline/reap and source/module proofs are retained. The original16 Steam PK3/BSP/GSC remain unchanged. The control uses the published E0045 GAME DLL; candidate uses the fresh E0046 DLL; both use the same known E0029 ENGINE. Fresh compiled ENGINE runtime is unqualified.

Raw ENGINE console/stdout/stderr/runtime/wolfconfig are hash-only in Git. Only safe root reports and authored probe CFG payloads may be retained. Own reproducible Python scripts, component logs and build metadata are lossless in `packed/`; copied complete source trees and binary/object payloads are opaque. No commercial assets are published.

The initial strict build wrapper rejected exactly two Git LF/CRLF notices after successful four-module compilation. [Accounting](build-accounting-readback.json) preserves that failed wrapper and records explicit LF attributes plus fresh zero-stderr verification without source change or recompilation. [Build](build-summary.json) includes four PE32 hashes,60 cl/link object identities,54/5/1 header contexts and all four changed-file readsets.

[Next source boundary](next-getpartname-boundary.json) records GetPartName:479, module unspecified, and the already-existing selector/resource provider. Actual RUNNING/INIT/Actor construction and ENGINE ABI74 invocation need separate qualification. Actor/world/startup/campaign/full tick and speed are not inferred. Simulation remains50ms/20Hz. E0045 is the existing download artifact for source3ddb2df; no E0046 ZIP/server is created for this small step.
