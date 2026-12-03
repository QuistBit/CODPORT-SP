# Состояние автономной работы GAME

| Поле | Состояние на 3 декабря 2026 года |
|---|---|
| Рабочая копия | `C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime` |
| Рабочая ветка | `optimization/native-game-runtime` |
| Исходная ветка | `architecture/native-actor-runtime` |
| Base SHA | `be32540c857f6b099eade25f843065263eb19c6b` |
| Последний принятый коммит до итерации | `cd93e15d86ba9955b4f0d64aa53a8c9a1e8d24ee` |
| Итерация | `0020`, завершена |
| Этап | P1/P6, конечная атрибуция actual-native pipeline |
| Текущая подзадача | E0022 ACCEPTED_NATIVE_REGION_EVIDENCE, NGR-0112 DONE |
| Сделано |128 процессов формальной серии,8388608 операций, gates всех 8cells, functional/ASan/source/protocol/cleanup PASS |
| Незавершённое | NGR-0113 private Scope proof/experiment TODO, broader provider chain и полный SV тик |
| Производственное состояние | `src` не изменён, accepted src-tree `962e362c161c4392f6a2e8e661cfd87c64a3b680` |
| Автоматизация | `codport-sp-game`, активна каждые 30 минут в этом чате |

Актуальная вершина определяется Git. Поле последнего принятого коммита относится к состоянию до текущей итерации. Запуск продолжает работу под процессным mutex по [регламенту](AUTOMATION.md).

**Принятый результат E0022**

Конечный опыт сохранил прежние 8cells, script/N65536, бюджеты,64 вызова на batch, шаг 50 мс и actual authorities. Формальная серия выполнила 8388608 операций в 128 процессах, по 8 AB/BA пар каждой cell. Минимальный CPU interval —2,328125 с. Медианы instrumentation CPU overhead составили−3,13873…+2,89090%, все прошли gate≤+5%. Largest стабилен 8/8 каждой cell: current во всех 4 stack workloads, outside_native во всех 4 legacy. Current принят как eligible native source region для read/setter при 1/32owners. Производственная реализация этим решением не принимается. [Решение](evidence/iteration-0020/decision.json) · [Итог](evidence/iteration-0020/validation-summary.json)

Raw instrumented wall категории Current на stack read1/read32 —25,74349/24,00990 мкс на selected native call, setter1/setter32 —21,45049/21,06224 мкс. Это агрегат 21/18 Current entries, а не CPU одного callback. Bookkeeping и remainder сохранены, измеренный bookkeeping не покрывает всю perturbation. CPU не корректируется вычитанием. Generated Sources, reverse/body proof, integer partition, physical QPC и coverage прошли проверку. [Attribution](evidence/iteration-0020/attribution.json) · [Таблицы и CLI](BENCHMARKS.md) · [Границы](evidence/iteration-0020/native-pipeline-profile-boundaries.md)

Final composite прошёл 4 quiet,4 profiled и 1 profiled-ASan fresh processes с пустым stderr. Каждый проверил 8cells N256, настоящий 22-case caller в отдельном timed functional envelope и clock selftests. Прежние 8 benchmark/22 caller/336 GAME suites прошли каждая в 3 configs, central15 suites/16 runs и resource verifier PASS. Pilot16 отдельно CALIBRATED. Strict collector подтвердил 27 записей бинарников,48 compiler dependency manifests,46 generator manifests,208 raw logs,75 negative protocol checks(62 strict+11 CLI+2 real driver failures) и удаление 15 private contexts. Original3 ATR приватны, коммерческие bytes не публикуются. [Manifest](evidence/iteration-0020/input-manifest.json) · [Protocol](evidence/iteration-0020/protocol.json) · [Воспроизведение](evidence/iteration-0020/README.md)

**Следующий точный шаг**

NGR-0113 TODO/P1/P3/P6 — отдельная проверка повторных чистых Scope в `R243StanceExactCallCurrent` и известном пути Current. Сначала подтвердить зависимости, отсутствие callbacks между повторами и срок действия проверенного состояния. Предлагаемый private validated body должен сохранить имя, identity и входной Scope у `r243_stance_current`, а также все проверки после внешних callbacks. Проверить реальные отказы, reentry, retirement, Task0, request/nonce/busy/cancelled, slot reuse, time/map/resource changes и прежний контракт setter. Численные speed/no-regression gates закрепляются до следующего изменения и замеров. Затем нужны 8 AB/BA пар каждой из 8cells E0021 CPU-quiet, а при принятии — полная сборка модулей и graph smoke. Старый E0022 wrapper receipt21/18 не охватит direct helper и не переносится молча. Производственный кандидат ещё не применён. [Конкретный план NGR-0113](evidence/iteration-0020/native-pipeline-profile-boundaries.md) · [Задачи](TASKS.md)

**Сборка и сохранённые результаты**

Source962e362 неизменён, четыре E0018 module/config hashes проверены, новой сборки модулей и архива нет. Архив `CODPORT-SP-native-game-runtime-E0018-windows-x86.zip` создан в outputs с SOURCE_SHA `09582351ab08d266b63a3adb99fbc704adb8229f`,3574156 байт, SHA-256 `94ee473f2f4a32076da56cac3308dcb02fc9d01a2dbbb927c93bef6fab0ed9d1`, без original resources/OpenAL. [Build reference](evidence/iteration-0020/production-build-reference.json) · [Передача сборки](HANDOFF.md)

E0021/NGR-0111 сохраняет accepted baseline из 48 процессов и 3145728 операций. E0020/NGR-0110 сохраняет 22-case normal caller proof, Task0/SessionID reuse и stage-aware setter contract. E0019 bare GAME имеет controlled caller, его CPU вычитать нельзя. E0018/NGR-0108 сохраняет accepted component gain30,7–33,9%, focused/full-build/graph evidence. История находится в [журнале опытов](EXPERIMENTS.md) и [BENCHMARKS.md](BENCHMARKS.md).

E0017/E0016 остаются instrumented QPC-wall evidence без CPU correction. E0014 ARCHITECTURAL_ONLY сохраняет прежний failed speed gate, E0003/E0007 REJECTED не повторяются без новых значимых данных. Ни baseline, ни raw QPC не подтверждают speed/full-tick/original equivalence текущей revision.

**Блокеры**

Оригинальные 16 PK3 доступны в `C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main`, asset dependency разрешена. Entity/resource/certificate leaves controlled, actor simulation и полный активный тик не исполняются. NGR-0003 full campaign headless BLOCKED по startup/player lifecycle, NGR-0005 pose probe BLOCKED по отсутствующему r236 script. Bounded GRAPH receipt1/199/2234/20,target2 и прежний maps/_load51refusal не устраняют blockers. Цель ~2 мс активного полного SV тика с сохранением 50 мс/20 Гц не достигнута.

SHA публикации определяется вершиной Git собственной ветки. Для публикации доступен GitHub connector с `force:false` и `expected_sha`, проверкой идентичности дерева, fetch и soft sync.
