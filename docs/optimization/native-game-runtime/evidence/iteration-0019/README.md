# E0021 — CPU baseline настоящего stance caller

Итерация0019/NGR-0111, parent `ee156b291048e33255aa2f588deac6e3319820df`. [Решение](decision.json) — `ACCEPTED_CALLER_BASELINE`. Production src-tree `962e362c161c4392f6a2e8e661cfd87c64a3b680` не изменён. Настоящие Session/VM/Sessionquery/GAME authority bodies исполняются на cached script-owned actor references. [Предварительные критерии](acceptance.md), [аудит и границы](stance-caller-benchmark-boundaries.md), [строгий итог](validation-summary.json).

| Workload | CPU, мкс/op, медиана | CPU min…max, с/child | Wall, мкс/op, медиана | Peak working set, байт |
|---|---:|---:|---:|---:|
| read1 /legacy |83.80413|5.109375…5.656250|85.25553|12472320|
| read1 /stack |43.51139|2.765625…2.937500|44.02671|12472320|
| setter1 /legacy |78.08208|4.984375…5.484375|79.05054|12431360|
| setter1 /stack |36.83567|2.312500…2.578125|37.17594|12472320|
| read32 /legacy |77.00920|4.906250…5.484375|78.56869|12722176|
| read32 /stack |41.96167|2.609375…2.937500|42.30428|12722176|
| setter32 /legacy |74.62502|4.812500…5.109375|75.36649|12713984|
| setter32 /stack |37.19330|2.296875…2.546875|37.69911|12713984|

[Formal series](baseline.json):48sequential children,6samples каждой8cell,65536native operations/child, всего3145728. VM modes соседние, порядок списка cells чередуется прямой/обратный. Все child CPU≥2.296875с, raw values/peak pagefile сохранены. [Pilot](pilot.json):8cells при том жеN, minCPU2.40625с, CALIBRATED; длительность выбиралась до formal. Собственные компиляции/suites завершены до timing. VPS CommonKVM/4logicalCPU/8GB/AVX2, MSVC14.52.37025 x86/SDK10.0.26100.0; [полные inputs/environment](input-manifest.json).

Измерен whole direct-child CPU(user+kernel): original-catalog parsing, script compilation, actor priming, VM array/index/CRC/native work, normal advances, final oracle и cleanup включены. Извлечение PK3 — вне child. Это baseline одной revision и сравнение существующих interpreter workloads, не новый optimization candidate или pure native-handler CPU. Нельзя вычитать E0019 fake-current цифры, выводить цену компактной аргументной границы из разности VM, сопоставлять с оригиналом или переносить результат на полный тик.

Script выполняет64nativecalls/batch, wait0.05 только между batches, normal host/level time растёт по50мс, budgets не меняются.32owners —32разных actual GAME records/mappings и сохранённых GSC references. Read: mask1, per-owner stand/prone alternation, true/false. Setter: masks5/3 сдвумя args/одним call, без дополнительного read. Script checksum modulo65521 и финальные masks всех owners проверены C, один финальный marker. Source-shared deterministic BenchScript без VM/config branches даёт одинаковые bytes при N/actors/mode; runtime script hash не заявляется.

[Counted8cells×N128](counts.json) подтвердилNqueries, N/actors на owner, ожидаемые results/masks/checksum и lookups только при priming. Preincrement assertions проверили actual q.now=50×floor(ordinal/64) и round-robin slot. Наблюдаемые provider validations —21/read и18/setter на operation; это число вызовов, не CPU attribution. CPU-quiet выбирает direct unchanged actual Game host и те же pure map/entity leaves, все hot observations нулевые. Completion accepted/allowed вquiet — independently checked script totals, не скрытые callback counters. Новый executable/config `cpu-quiet` отделён от старого E0020 semantic `--timing`.

Final default8cells×N128 прошли canonical4fresh/CPU-quiet1/ASan1, stderr пустой. Старые22caller и336GAME cases прошли каждый в3configs, central15suites/16runs и [resource verifier](existing-resource-dependencies.json) PASS. [16protocol negatives](protocol.json) проверяют types/buildID/time/advances/checksum/all-owner coverage, wrong actual exit0 child, unexpected CLI и injected diagnostic stderr реального успешного128query child. Инъекции — проверки acceptance gate, не production failures.

Strict provenance:24binaries/36compilerdependencies/34generators/120rawlogs,13final private resource directories удалены. Source/body/registry extraction, actual4TUs/VM+Session includes, compiled IDs/commands и parent generator roles связаны. [Components](components.json), [raw logs](component-logs.json). Первый root build не имел независимого query-time oracle, сохранён [SUPERSEDED](superseded.json); все3accepted configs заново собраны вfinal/ до timing, ранние binaries не участвовали в series. Его3private contexts удалены отдельно.

Game init/campaign/player lifecycle, Pathfinder, animation simulation и полный активный тик не исполняются. Certificate/resource/entity leaves явно controlled; original3ATR читаются приватно, bytes не публикуются. Нового production build/archive нет: [E0018 four-module reference](production-build-reference.json) сверена по прежнему source/4binary/3config hashes. Full campaign startup сохраняет прежний внешний blocker.

## Воспроизведение

Из корня репозитория в MSVC x86 developer environment/Python3; directories новые либо пустые:

```powershell
$main = 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main'
python tools/tests/run_actor_stance_session_bench_test.py --main "$main" --build-dir build/stance-caller-repeat/counted
python tools/tests/run_actor_stance_session_bench_test.py --main "$main" --timing --build-dir build/stance-caller-repeat/cpu-quiet
python tools/tests/run_actor_stance_session_bench_test.py --main "$main" --asan --build-dir build/stance-caller-repeat/asan
python tools/tests/benchmark_actor_stance_session.py --binary build/stance-caller-repeat/counted/actor-stance-session-bench.exe --main "$main" --output-dir build/stance-caller-repeat/counts --queries 128 --rounds 1 --counted
python tools/tests/benchmark_actor_stance_session.py --binary build/stance-caller-repeat/cpu-quiet/actor-stance-session-bench.exe --main "$main" --output-dir build/stance-caller-repeat/pilot --queries 65536 --pilot-only
python tools/tests/benchmark_actor_stance_session.py --binary build/stance-caller-repeat/cpu-quiet/actor-stance-session-bench.exe --main "$main" --output-dir build/stance-caller-repeat/baseline --queries 65536 --rounds 6
```

Single canonical CLI — сокращённая повторная проверка; принятые4fresh runs/actual commands сохранены. До timing отдельно выполнить прежние22caller/336GAME/central suites; не компилировать параллельно measurement. Pilot с любым CPU<1с сохраняет CALIBRATION_TOO_SHORT; новый larger fixed N калибруется отдельной серией. Source/header interfaces, clients, master, Pathfinder иoriginal GSC не менялись.

Следующий конкретный шаг — targeted attribution actual native dispatch/argument expansion, cod1_stance_invoke, GameQuery и realCurrent на том же caller. Нужны source reverse proof, неизменные arguments/script/budgets, sampling и per-cell overhead gate, явные outside-native/bookkeeping пределы. До такого свидетельства production candidate не выбран; VM-mode difference и byte/call totals не доказывают причину. [Точный план NGR-0112](stance-caller-benchmark-boundaries.md).
