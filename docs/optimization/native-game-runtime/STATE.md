# Состояние автономной работы GAME

| Поле | Состояние на 3 декабря 2026 года |
|---|---|
| Рабочая копия | `C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime` |
| Рабочая ветка | `optimization/native-game-runtime` |
| Исходная ветка | `architecture/native-actor-runtime` |
| Base SHA | `be32540c857f6b099eade25f843065263eb19c6b` |
| Последний принятый коммит до итерации | `09582351ab08d266b63a3adb99fbc704adb8229f` |
| Итерация | `0017`, завершена |
| Этап | P1/P6, actual stance read/setter baseline |
| Текущая подзадача | E0019 ACCEPTED_COMPONENT_BASELINE, NGR-0109 DONE |
| Сделано | 336 cases canonical4/quiet1/ASan1, central15/16, counted4, pilot4, formal24 и strict collector PASS |
| Незавершённое | NGR-0110 Session→VM→Session query→GAME TODO, broader provider chain и общий полный SV тик |
| Производственное состояние | `src` не изменён, accepted src-tree `962e362c161c4392f6a2e8e661cfd87c64a3b680` |
| Автоматизация | `codport-sp-game`, активна каждые 30 минут в этом чате |

Актуальная вершина определяется Git. Поле последнего принятого коммита относится к состоянию до текущей итерации. Запуск продолжает работу под процессным mutex по [регламенту](AUTOMATION.md).

**Принятый результат E0019**

Whole production stance.inc/data/path kernel выполняется с actual full GAME layouts и registry/entity/lease/current scaffold. Все 336 cases прошли canonical×4, quiet×1 и MSVCx86 ASan×1 с пустым stderr. Матрица 192read дала 156accepted, из них 60allowed1 и 96allowed0, ещё 36refused сохранили sentinel. Twelve valid setters проверяют replacement только cell0234. Fresh central15suites/16runs и resource dependency verifier PASS. [Итог](evidence/iteration-0017/validation-summary.json) · [Решение](evidence/iteration-0017/decision.json) · [Граница](evidence/iteration-0017/stance-query-boundaries.md)

Formal24quiet processes выполнили 24000000 операций, по 6 повторов каждой read/setter×1/32 cell. MedianCPU мкс/op read1/setter1/read32/setter32 —4,7421875/4,15625/5,234375/4,390625. Минимальный CPU child4,078125 с, wall/memory/dispersion отдельно. Pilot4 калибровал fixedN1000000, counted4×N64 подтвердил формулы. CPU включает per-iteration request/CHECK/checksum и controlled callbacks, не isolated handler. Это baseline одной revision с fixture authorities, не ускорение или полный GAME tick. [Baseline](evidence/iteration-0017/baseline.json) · [Counters](evidence/iteration-0017/counts.json) · [Методика и команды](BENCHMARKS.md)

Strict collector проверил 18binary records/12compiler dependencies/19generators/75raw log records,11negative protocol checks и удаление 2private central resource directories. Transitive float/stance fragments, actual compiler dependencies, commands/buildID и binary hashes связаны. [Manifest](evidence/iteration-0017/input-manifest.json) · [Protocol](evidence/iteration-0017/protocol.json)

Controlled Current/Session/buffer/map/flag-provider authority не подтверждает настоящий caller lifecycle. Path cases ограничены length1/cursor0/phase1/mask7/prone, стабильными flags и 3provider refusals. Late-buffer getter fault при authority=true принят source-faithfully и не является доказательством caller safety или production bug. Pre-capture Active guard и внешний VM checking различаются, recovery создаёт новый StWorld. Эти границы определяют следующий этап.

**Следующий точный шаг**

NGR-0110 TODO/P1/P6 — normal public Session bootstrap и actual Session→VM→Session query→GAME с genuine minted Task/Frame/call IDs. Mode40, R211 animation namespace с 3private originalATR, R243stance selection, prepareProgram→prepareRuntime, stack selection после PREPARED, start/advance. Stance SessionTime/ExactCurrent/NativeBuffers выполняются actual, controlled certificate/resource/entity leaves остаются явными. Первый результат — semantic feasibility/true-read/false-read/setter/refusal/reentry/provenance/ASan, не profiler или production candidate. При невозможности normalAPI сохранить exactBLOCKED, не подменять opaque Task/Frame. [Конкретный bootstrap и приёмка](evidence/iteration-0017/stance-query-boundaries.md) · [Задачи](TASKS.md)

**Сборка и передача**

E0019 не изменил production, новая сборка модулей/архив не требуются. Полная MSVCx86 сборка E0018 WolfSP/GAME/CGAME/UI и её четыре binary/config hashes повторно проверены на том же source-tree962e362. Архив `CODPORT-SP-native-game-runtime-E0018-windows-x86.zip` создан в outputs с SOURCE_SHA `09582351ab08d266b63a3adb99fbc704adb8229f`,3574156 байт, SHA-256 `94ee473f2f4a32076da56cac3308dcb02fc9d01a2dbbb927c93bef6fab0ed9d1`, без original resources/OpenAL. [Build reference](evidence/iteration-0017/production-build-reference.json) · [Передача сборки](HANDOFF.md)

E0018/NGR-0108 сохраняет ACCEPTED иизмеримый component CPU gain30,7–33,9% с 8/8wins каждой nativecell, header/full snapshots/guards/callback order unchanged. Его focused/fullbuild/boundedgraph evidence не повторяется в E0019. Graph receipt1/199/2234/20,target2 ипрежний maps/_load51refusal оставили Session not started. [E0018](evidence/iteration-0016/README.md) · [Graph smoke](evidence/iteration-0016/graph-smoke.json)

**Сохранённые результаты и блокеры**

E0017/E0016 остаются instrumented QPC-wall evidence с bookkeeping, без CPU correction. E0015/E0013 baselines и E0012 resource integration не исследуются заново. E0014 ARCHITECTURAL_ONLY сохраняет прежний failed speed gate, E0003/E0007 REJECTED не повторяются без новых значимых данных. Полная история иограничения находятся в [журнале опытов](EXPERIMENTS.md), [BENCHMARKS.md](BENCHMARKS.md) и[HANDOFF.md](HANDOFF.md).

Оригинальные ресурсы доступны в `C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main`,16PK3. Asset dependency разрешена, original witness/group и ASan приняты отдельно. Коммерческие resource bytes остаются только в ignored/private build, публикуются результаты, хеши и имена. [Original validation](evidence/iteration-0008/original-resources.json)

NGR-0003 full campaign headless BLOCKED по startup/player lifecycle, обычный campaign owner отклоняет dedicated, продолжение ожидает локального игрока. NGR-0005 pose probe BLOCKED по отсутствующему r236 script. Bounded GRAPH публикация не устраняет эти blockers. Цель ~2 мс активного полного SV тика с сохранением 50 мс/20 Гц не достигнута.

SHA публикации определяется вершиной Git собственной ветки. Для публикации доступен GitHub connector с`force:false` и`expected_sha`, проверкой идентичности дерева, fetch и soft sync.
