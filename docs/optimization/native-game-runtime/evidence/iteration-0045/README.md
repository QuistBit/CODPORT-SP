# E0047 — existing GetPartName binding

## Accepted E0047 summary

ACCEPTED_EXISTING_MODEL_PART_GAME_BINDING_BOUNDED.

Новый baseline существующего GetPartName контракта прошёл 96 групп: по 24 случая на legacy/stack в plain и ASan. Одна точная сверка plain/ASan сохраняет отдельную политику каждого backend. Все реальные Source/Include трёх GSC TU сверены с parent Git blobs; это неизменённый код, а не новый вариант VM. R107 не требует RNG, namespace, turret или root-map. Четыре настоящих ENGINE-наблюдения прошли: контроль остановился на GetPartName:479, кандидат с отдельным R129 дошёл до randomfloat:516, модуль неизвестен. Кандидат без ATR тоже выбирает ModelPart; без R129 остаётся GetMoveDelta:752.

Свежая Windows x86 компиляция ENGINE/GAME/CGAME/UI прошла с нулевым stderr. Подтверждены 60 GAME objects после cl и до/после LTCG, контексты заголовков 54/5/1 и фактический readset единственного изменённого GameTest.c. Хеши четырёх модулей и параметры сохранены в build-summary.json. Проверки RNG-владения прошли 58 случаев на 60 свежих GAME objects; четыре базовых GSC-набора прошли 4 компиляции и 5 прогонов. Getter ASan инструментирует новый main и все 3 GSC TU; owner ASan — только новый main с обычными GAME objects. Прежние E0046 namespace/query/presence проверки служат reference для неизменённых тел и не объявляются новыми E0047 прогонами.

Accepted totals: 96 current getter baseline groups, 1 exact per-backend plain/ASan comparison, 58 owner cases on fresh 60 GAME objects, 4 ENGINE observations, broad 4 compiles / 5 runs. Getter baseline is not source A/B; actual GSC Sources/Includes are parent-byte-equal. E0046 namespace/query/presence remain references, not fresh E0047 runs. Observed successful ENGINE delta queries: 0; accepted: 0. No genuine GetPartName/isAI/paired ABI74 invocation, Actor world, full startup/tick/speed acceptance.

Принят архитектурный допуск. CPU-время, настенное время и пиковая память функциональных children сохранены отдельно. Это baseline корректности и сравнение preflight; сопоставимого speed A/B и полного активного тика здесь нет. Стоимость актора и ориентир 2 мс требуют отдельных измерений. Шаг 50 мс / 20 Гц сохранён. Диагностический query доказывает transport и index_valid, а реальный model resolution перед GetInt1 пока подтверждён только неизменённым source-путём. Для узкого binding новый ZIP и сервер скачивания не создаются. Доступный E0045 архив относится к исходникам 3ddb2df. Свежие E0047 модули, SHA256 и параметры опубликованы в build-summary.json. ENGINE-наблюдения используют прежний E0029 transport с отдельными контрольным E0046 и новым E0047 GAME DLL; GetPartName invocation, paired ABI74 и свежий ENGINE runtime этим не подтверждены.

Next: NGR-0117B4D2B2D: получить ограниченный typed receipt реального отказа randomfloat:516 на живом Program до drop/reset: модуль, argc, класс/shape аргумента и действовавший профиль. API/profile/RNG binding уже присутствует; operand и модуль пока неизвестны. Не расширять numeric domain или broad math без этого доказательства и не повторять старые E40–42 oracle/census исследования. После неудачного dynamic link mode сбрасывается в 0, поэтому позднее повторное разрешение не заменяет live receipt. Затем изолировать установленный класс на авторском fixture. Реальные GetPartName/INIT/Actor/ABI74, required-tree closure и dynamic8 остаются отдельными проверками.

[Final readback](final-readback.json) · [Qualified build](build-summary.json) · [Safe ENGINE metadata](engine-readback.json) · [Comparison](comparison-summary.json) · [Finite getter plan](model-part-case-plan.json).

## Retained reproduction notes

# E0047 reproduction notes

One production file changes:9 added logical lines/668 recorded CRLF bytes in GameTest.c, source treeab2a21d5c1b272427b1fe6b091c60092cf570130, parent0238dee. The existing model-part API, getter and clock/resource providers remain unchanged. The new early binding reuses the already checked owner seal and preserves the old turret/vehicle paths. EMPTY selection never calls the RUNNING/ready-only query.

Reproduce the existing-contract baseline on this VPS with the recorded MSVC x86 / SDK context and fresh directories:

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
$B = "build/native-game-runtime/iteration-0045"
python -B tools/tests/run_gsc_model_part_test.py --build-dir "$B/model-part-plain-repro"
python -B tools/tests/run_gsc_model_part_test.py --build-dir "$B/model-part-asan-repro" --asan
```

Both builds execute24groups on legacy and stack (96total). They compile the actual main+three complete production GSC TUs. Their real Source/Include repo inputs are checked against parent Git blobs, with raw identity and only CRLF/LF transport recorded; no source overlays or artificial parent comparison builds are used. Diagnostic query names/indices/current callbacks prove VM/Session transport, not genuine GAME model resolution or Actor readiness. [Finite plan](model-part-case-plan.json) records all cases and exact source pins.

GetString0 runtime gate, forwarded index_valid, negative/INT32MAX, all16argument effects, string ownership/copy acrosscalls/wait50, copied descriptor/unload/reload, invalid results/mutation and public cancellation are checked. Backend argument policy remains legacyLTR/stackRTL; compare each backend across plain/ASan rather than normalizing the native effect order. Real GAME model-resolution-before-GetInt1 stays source-qualified until a genuine ready invocation occurs.

Fresh four-module compilation has60actual GAME objects,54/5/1 header contexts and the single actual changed-file readset. Getter ASan instruments main+all3GSC TU; owner ASan onlyitsfreshmain with60plainGame objects. Owner58 and broadGSC4compiles/5runs are fresh E0047 regressions. Earlier E0046 namespace/query/presence matrices are reference-only because the relevant source bodies are unchanged.

[ENGINE plan](engine-case-plan.json): four same-transport/data observations, oldE0029 engine and separately bound E0046control/E0047candidate Game DLL. Exact commands, authored CFG, owned process birth/reap/deadline and sixteen original PK3 identities are in safe reports. Control stops at GetPartName:479; new provider profile advances to randomfloat:516. Neither record identifies a module or proves invocation/Actor/world/fullstartup/tick/pairedABI74. All observed processes stop at preflight; descriptor selection is not a resource query.

Raw ENGINE console/stdout/stderr/runtime/wolfconfig remain only local/hash-only. Only root safe report and own probe CFG may retain raw payloads. Own scripts/componentlogs/build metadata are lossless in packed/; binaries/copiedsource trees and commercial resources are opaque/not published as payload. Original GSC/ATR/BSP/PK3 are unchanged.

[Next source boundary](next-randomfloat-boundary.json) finds an existing RNG/profile/API binding, not another missing selector. Capture a bounded typed failure receipt on the live Program before drop/reset; do not infer argc/operand/module from line516 or widen numeric/domain rules. The dynamic mode resets to0 after failed link, making post-failure re-resolution insufficient. Existing E40–42 original proofs are references, not repeated experiments.

No speed/fulltick or real model bank acceptance is claimed. Step50ms/20Hz is unchanged. E0045 remains the prior downloadable artifact for3ddb2df; no E0047 ZIP/server is created for this narrow binding. Fresh module SHA256/flags are in build-summary.json.
