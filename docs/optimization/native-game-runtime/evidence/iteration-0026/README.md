# E0028 — private Look commit integration proof

**ACCEPTED_BOUNDED_CORE_COMMIT_PROOF**, итерация 0026, NGR-0205A DONE. Parent `729cf76b2952e41f7abea04a35f13f4ee5983431`, production src-tree `f0c1edaf5900c40a11e7094f2b9f03e78fa92554` неизменён. После явного resume автоматизация ACTIVE каждые 30 минут. E0027 archive/source/CRC и четыре module hashes проверены, доставка завершена. Историческая пауза сохранена. [Итог](validation-summary.json) · [Решение](decision.json) · [Resume](automation-resume.json) · [Receipt](prior-build-receipt.json)

Generated overlay actual Core добавляет private helper/call только в narrow lookState commit после final fences, рядом с Look64/revision publication. Actual revision snapshot взят после callback1; snapshot/descriptor через callback не переносится. Outside-Core wrapper отключён на обеих сторонах. Сохранены published identity/full lease/importChecked/closure/command/topology/MAX/fallback guards, без нового Acquire/allocation/callback ради certificate. Production helper не внедряется. [Predeclared acceptance](acceptance.md) · [Private boundary](integration-boundary.md) · [Harness/source map](harness-integration-plan.md)

## Результат

Четыре builds — control/proposed×canonical/MSVC x86 ASan. Каждая сторона прошла четыре fresh canonical children и один ASan child, всего 10 children. Каждый выполнил 33 cases: 18 primary, 4 edges и 11 новых private seams, всего 330 case executions. Полные dense/sparse state, tree counters/clocks/generations, real NamedActive/NamedPending/NotifyDrain outcomes и 10 независимых полных notify packet comparisons совпали. Revision differences не нормализовались. Каждый proposed child дал 60 helper calls, 48 forwards и 60 callback-free returns; это semantic proof counters, не speed claim. [Финальный runtime proof](proof.json)

Seams проверяют stale numeric/registration state, их callback-Acquire counterparts, cold-owner callback acquisition, callback1 revision bump с Acquire, tree MAX−1, serial/pose saturation, both-negative flags и Look→Look→real SETANIM→Look. Inherited primary/edge cases сохраняют MAX/refusal/reset/lease/identity/fallback guards. Source transformation/reverse/include order и callback-free interval проверены. [Независимый final audit](final-audit.md)

Source-chain proof PASS во всех четырёх final build directories, по 217 source bridges каждой. Collector принял 19 binary records, 13 compiler dependency manifests, 45 generator manifests и 46 raw log records. Все 6 final private contexts удалены: 4 proof contexts с 48 original resources каждый и 2 central contexts. Central15 suites/16 runs PASS. Commercial payloads не публикуются. [Manifest](input-manifest.json) · [Compiler inputs](compiler-dependencies.json) · [Generated inputs](generator-manifests.json) · [Source-chain closure](source-chain-proof.json) · [Logs](proof-logs.json) · [Central](central.json)

Два ранних tooling attempts сохранены отдельно. V1 отказал на compile из-за newline в observer injection до подготовки assets. V2 native control прошёл 33 cases, но parser неверно ожидал packet literal нового context; исправление подтверждено независимым full-packet oracle без normalization. Один их private context удалён. Эти попытки не входят в final acceptance. [Superseded](superseded-attempts.json) · [Attempt1](proof-attempt-v1.json) · [Attempt2](proof-attempt-v2.json)

Это proof-only этап. Production_changed/production_ready/production_speed_claim=false; performance experiment и full-game tick acceptance отсутствуют. Исходники DLL и оригинальные GSC не менялись, E0027 timing/census не повторялись. Применяется проверенная E0027 full-module сборка source f0c1, новый build/graph/archive не выполнялся. Full campaign startup/player lifecycle, r236 pose probe и полный активный тик сохраняют отдельные ограничения. [Build reference](production-build-reference.json) · [Текущее состояние](../../STATE.md)

## Следующий приоритет

Архивная cost-проверка нашла 30 вызовов YAW_LIMITS в 285 выбранных тиках, 29 тиков с ненулевым числом вызовов; вся историческая последовательность содержит 2278 logical ticks. Historical attributed time — 0,027261 мс instrumented QPC scope time на выбранный тик, не GetProcessTimes CPU. Это другой instrumented build и смещённая выборка, не текущая frequency/import causality. E0027 CPU нельзя умножать на 30/285 ради full-tick saving. Следующий приоритет пересматривается по aggregate native/ownership cost и фактической частоте, без автоматического Look patch. Historic ranking выше у geteye/setanim/getclosestenemysqdist/playsound. Перед любым production adoption нужны actual cost/import causality и отдельные predeclared actual-source semantic/CPU/wins/memory/reject criteria. [Historical ranking и raw CSV provenance](historical-cost-priority.json)

## Воспроизведение

Runner собирает обе стороны в canonical и MSVC x86 ASan, затем выполняет четыре fresh canonical children и один ASan child каждой стороны. Это один suite-run с десятью functional children, не десять повторных запусков CLI. Нужны MSVC x86 environment, оригинальный Steam Main и новые build-root/report paths.

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
python -B tools/tests/run_actor_look_core_metadata_test.py --main 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main' --build-root build/look-core-metadata-repeat --output build/look-core-metadata-repeat/proof.json
```

Control и proposed используют один production source. Proposed получает явно помеченный generated private helper/call, production файлы не патчатся. Старые outside-Core E0027 tools не изменены и не подменяют эту проверку. Точные final compiler commands, flags, binary IDs и dependency manifests связаны в proof/input manifest/source-chain report. Новый запуск использует отдельные directories, не перезаписывает принятое evidence.
