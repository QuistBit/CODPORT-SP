# Состояние автономной работы GAME

| Поле | Состояние на 3 декабря 2026 года |
|---|---|
| Рабочая копия | `C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime` |
| Рабочая ветка | `optimization/native-game-runtime` |
| Исходная ветка | `architecture/native-actor-runtime` |
| Base SHA | `be32540c857f6b099eade25f843065263eb19c6b` |
| Последний принятый коммит до итерации | `ee156b291048e33255aa2f588deac6e3319820df` |
| Итерация | `0019`, завершена |
| Этап | P1/P6, actual caller CPU baseline |
| Текущая подзадача | E0021 ACCEPTED_CALLER_BASELINE, NGR-0111 DONE |
| Сделано |8 tiny cells N128 canonical4/CPU-quiet1/ASan1, caller22/GAME336×3configs, central15/16, counted8, pilot8, formal48 и strict collector PASS |
| Незавершённое | NGR-0112 finite actual-native pipeline cost proof TODO, broader provider chain и полный SV тик |
| Производственное состояние | `src` не изменён, accepted src-tree `962e362c161c4392f6a2e8e661cfd87c64a3b680` |
| Автоматизация | `codport-sp-game`, активна каждые 30 минут в этом чате |

Актуальная вершина определяется Git. Поле последнего принятого коммита относится к состоянию до текущей итерации. Запуск продолжает работу под процессным mutex по [регламенту](AUTOMATION.md).

**Принятый результат E0021**

Normal Session/VM/Session query/whole GAME stance исполняется на восьми workloads legacy/stack×read/setter×1/32. Script-owned references,32distinct GAME records,64native calls/batch, wait0.05 и normal advances по 50ms сохраняют бюджеты и runtime-minted IDs. CPU-quiet выбирает unchanged actual GAME host и те же pure map/entity predicates без hot observations; counted companion и source proof связывают workload. E0020 semantic quiet остаётся отдельной configuration. [Решение](evidence/iteration-0019/decision.json) · [Frozen boundaries](evidence/iteration-0019/stance-caller-benchmark-boundaries.md)

Formal48 sequential children выполнили 3145728 операций, по 6samples каждой cell при N65536. Все CPU intervals≥2,296875 с. MedianCPU мкс/op legacy/stack — read1 83,80413/43,51139, setter1 78,08208/36,83567, read32 77,00920/41,96167, setter32 74,62502/37,19330. Wall/memory/dispersion отдельно. Whole-child включает bootstrap/catalog parsing/script compile/priming/VM array-index-checksum/native work/advances/final oracle/cleanup; PK3 extraction вне child. Это baseline существующих VM workloads, не новый optimization candidate, pure handler CPU или isolated caller cost. [Baseline](evidence/iteration-0019/baseline.json) · [Таблицы и CLI](BENCHMARKS.md)

Final8cells×N128 canonical4/CPU-quiet1/MSVCx86ASan1 с пустым stderr, прежние 22caller и 336GAME каждый в 3configs, central15suites/16runs/resource verifier PASS. Counted8×N128 подтвердил query-time/slot/owner/result formulas; pilot8 N65536 CALIBRATED до formal. Strict collector24binary records/36compiler dependencies/34generators/120raw logs,16protocol negative checks и 13final private directories cleanup PASS. Первый build из 3configs SUPERSEDED до timing, его 3private contexts удалены отдельно. Static deterministic BenchScript/source+params proof не является runtime script hash receipt. [Итог](evidence/iteration-0019/validation-summary.json) · [Manifest](evidence/iteration-0019/input-manifest.json) · [Superseded](evidence/iteration-0019/superseded.json)

**Следующий точный шаг**

NGR-0112 TODO/P1/P6 — один finite sampled cost proof actual native pipeline. Общий steady public advance/batch envelope исключает первый setup и последний marker batch, выбранный 64-call batch покрывает всех 32owners. Exclusive raw QPC wall spans разделяют dispatch/bridge, stack_arg_expand только actual stack materialization, invoke self, GAME self, real Current, outside-native и bookkeeping. Body/reverse/source/dependency proofs, semantic22/GAME336/8cell/ASan и exact partition/coverage обязательны. Затем 8AB/BA quiet/profiled pairs каждой cell, medianCPU overhead≤+5% и largest stability≥6/8 с видимым remainder. Production candidate возможен только после конкретного native source cost и lifetime/equivalence proof. Outside-native/bookkeeping largest или нестабильная причина дают finite INCONCLUSIVE/NO_NATIVE_COST_PROOF без recursive OTHER study. [Точный план NGR-0112](evidence/iteration-0019/stance-caller-benchmark-boundaries.md) · [Задачи](TASKS.md)

**Сборка и сохранённые результаты**

Source962e362 неизменён, четыре E0018 module/config hashes проверены, новой module build/archive нет. Архив `CODPORT-SP-native-game-runtime-E0018-windows-x86.zip` создан в outputs с SOURCE_SHA `09582351ab08d266b63a3adb99fbc704adb8229f`,3574156 байт, SHA-256 `94ee473f2f4a32076da56cac3308dcb02fc9d01a2dbbb927c93bef6fab0ed9d1`, без original resources/OpenAL. [Build reference](evidence/iteration-0019/production-build-reference.json) · [Передача сборки](HANDOFF.md)

E0020/NGR-0110 сохраняет accepted22-case normal caller proof, genuine Task0/per-object SessionID reuse и stage-aware setter contract. Full GAME commit может сохраняться при late outer rejection, outward reply/marker отказывает. E0019/NGR-0109 сохраняет bare GAME baseline с controlled caller authority; вычитание его CPU из E0021 не изолирует стоимость VM/Session. E0018/NGR-0108 сохраняет accepted component gain30,7–33,9%, focused/fullbuild/boundedgraph evidence. [E0020](evidence/iteration-0018/README.md) · [E0019](evidence/iteration-0017/README.md) · [E0018](evidence/iteration-0016/README.md)

E0017/E0016 остаются instrumented QPC-wall evidence с bookkeeping, без CPU correction. E0015/E0013 baselines и E0012 resource integration не исследуются заново. E0014 ARCHITECTURAL_ONLY сохраняет прежний failed speed gate, E0003/E0007 REJECTED не повторяются без новых значимых данных. Полная история и ограничения находятся в [журнале опытов](EXPERIMENTS.md), [BENCHMARKS.md](BENCHMARKS.md) и[HANDOFF.md](HANDOFF.md).

**Блокеры**

Оригинальные ресурсы доступны в `C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main`,16PK3, asset dependency разрешена. Entity/resource/certificate leaves controlled, actor simulation и полный активный тик не исполняются. NGR-0003 full campaign headless BLOCKED по startup/player lifecycle, NGR-0005 pose probe BLOCKED по отсутствующему r236 script. Bounded GRAPH receipt1/199/2234/20,target2 ипрежний maps/_load51refusal не устраняют blockers. Цель ~2 мс активного полного SV тика с сохранением 50 мс/20 Гц не достигнута.

SHA публикации определяется вершиной Git собственной ветки. Для публикации доступен GitHub connector с`force:false` и`expected_sha`, проверкой идентичности дерева, fetch и soft sync.
