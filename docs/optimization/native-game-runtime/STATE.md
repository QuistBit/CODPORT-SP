# Состояние автономной работы GAME

| Поле | Состояние на 3 декабря 2026 года |
|---|---|
| Рабочая копия | `C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime` |
| Рабочая ветка | `optimization/native-game-runtime` |
| Исходная ветка | `architecture/native-actor-runtime` |
| Base SHA | `be32540c857f6b099eade25f843065263eb19c6b` |
| Последний принятый коммит до итерации | `b099c84311f5728d8351265ac52611dfe5fc63c5` |
| Итерация | `0018`, завершена |
| Этап | P1/P6, public Session stance caller component |
| Текущая подзадача | E0020 ACCEPTED_CALLER_COMPONENT, NGR-0110 DONE |
| Сделано |22 caller cases canonical4/quiet-semantic1/ASan1,336 GAME×3configs, central15/16, strict provenance и cleanup PASS |
| Незавершённое | NGR-0111 actual-caller CPU baseline TODO, broader provider chain и полный SV тик |
| Производственное состояние | `src` не изменён, accepted src-tree `962e362c161c4392f6a2e8e661cfd87c64a3b680` |
| Автоматизация | `codport-sp-game`, активна каждые 30 минут в этом чате |

Актуальная вершина определяется Git. Поле последнего принятого коммита относится к состоянию до текущей итерации. Запуск продолжает работу под процессным mutex по [регламенту](AUTOMATION.md).

**Принятый результат E0020**

Normal public Session mode40/R211/R243stance/program/runtime/stack-after-PREPARED/start/advance действительно исполняет Session→VM→Session query→whole GAME stance. Session/program/runtime/Task/Frame/call identities выданы runtime, opaque objects не фабрикуются. Actual stance SessionHostTimeCurrent/ExactCurrent/NativeBuffers не заменены mocks. Genuine Task serial0 и per-object SessionID reuse допустимы, authority подтверждается live membership/scopes и normal API. [Решение](evidence/iteration-0018/decision.json) · [Frozen boundaries](evidence/iteration-0018/stance-session-boundaries.md)

Все 22 cases,11legacy и 11stack, прошли canonical×4, quiet-semantic×1 и MSVCx86 ASan×1 с пустым stderr. Восемь positives — true/false read, setter mask5 и wait0.05 resume в каждом VM,14refusals — семь сценариев каждого VM. Wait query имеет logical50/host1050, immediate logical0/host1000. Actual GAME setter может быть fully committed при позднем Session rejection, наружный reply/marker при этом отказывает. Это stage-aware contract, не rollback GAME. [Итог](evidence/iteration-0018/validation-summary.json) · [Компоненты](evidence/iteration-0018/components.json)

Fresh central15suites/16runs/resource verifier и прежние 336GAME stance cases canonical/quiet/ASan PASS. Strict collector21binary records/24compiler dependencies/25generators/50raw log records,16protocol negative и 2asset negative checks PASS,8private resource directories удалены. Original3ATR82787/26/26B извлекаются приватно, публикация содержит только metadata/hashes. [Manifest](evidence/iteration-0018/input-manifest.json) · [Protocol](evidence/iteration-0018/protocol.json) · [Asset checks](evidence/iteration-0018/assets-protocol.json)

Certificate/entity/resource/getent/marker leaves controlled. Wrong SessionID, полный entity-controller/campaign lifecycle, waittill/notify/endon и path flags не покрыты. Quiet E0020 сохраняет semantic observations и не является hot-path timing build, process CPU/wall/memory — только functional diagnostics. Нового speed/full tick/original-equivalence claim нет.

**Следующий точный шаг**

NGR-0111 TODO/P1/P6 — finite actual-caller baseline8cells legacy/stack×read/setter×1/32. Normal script-owned actor references, batches64native calls и wait0.05, normal advances по 50ms без budget raise/fake Task/per-operation marker. Отдельный quiet hot-path mode убирает per-call observation writes, actual authority bodies сохраняются, counted companion и source-equivalence proof связывают workload. Один final oracle, pilotCPU≥1s/child, затем повторные процессы с чередующимся cell order и отдельными CPU/wall/memory/dispersion. Semantic22/GAME336 regressions/ASan, exact query/batch/owner receipts, provenance и private cleanup обязательны. Разность E0019/E0020 workloads не является isolated caller cost. [Конкретный план NGR-0111](evidence/iteration-0018/stance-session-boundaries.md) · [Задачи](TASKS.md)

**Сборка и сохранённые результаты**

Source962e362 неизменён, четыре E0018 module/config hashes проверены, новой module build/archive нет. Архив `CODPORT-SP-native-game-runtime-E0018-windows-x86.zip` создан в outputs с SOURCE_SHA `09582351ab08d266b63a3adb99fbc704adb8229f`,3574156 байт, SHA-256 `94ee473f2f4a32076da56cac3308dcb02fc9d01a2dbbb927c93bef6fab0ed9d1`, без original resources/OpenAL. [Build reference](evidence/iteration-0018/production-build-reference.json) · [Передача сборки](HANDOFF.md)

E0019/NGR-0109 сохраняет accepted336-case GAME baseline и formal24/24000000ops, medianCPU read1/setter1/read32/setter32 —4,7421875/4,15625/5,234375/4,390625 мкс/op. Его controlled caller authority и whole-child request/CHECK/checksum/callback scope не переносятся на новый caller как pure-handler стоимость. E0018/NGR-0108 сохраняет accepted component gain30,7–33,9%, focused/fullbuild/boundedgraph evidence. [E0019](evidence/iteration-0017/README.md) · [E0018](evidence/iteration-0016/README.md)

E0017/E0016 остаются instrumented QPC-wall evidence с bookkeeping, без CPU correction. E0015/E0013 baselines и E0012 resource integration не исследуются заново. E0014 ARCHITECTURAL_ONLY сохраняет прежний failed speed gate, E0003/E0007 REJECTED не повторяются без новых значимых данных. Полная история и ограничения находятся в [журнале опытов](EXPERIMENTS.md), [BENCHMARKS.md](BENCHMARKS.md) и[HANDOFF.md](HANDOFF.md).

**Блокеры**

Оригинальные ресурсы доступны в `C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main`,16PK3. Asset dependency разрешена. NGR-0003 full campaign headless BLOCKED по startup/player lifecycle, обычный campaign owner отклоняет dedicated, продолжение ожидает локального игрока. NGR-0005 pose probe BLOCKED по отсутствующему r236 script. Bounded GRAPH receipt1/199/2234/20,target2 ипрежний maps/_load51refusal не устраняют blockers. Цель ~2 мс активного полного SV тика с сохранением 50 мс/20 Гц не достигнута.

SHA публикации определяется вершиной Git собственной ветки. Для публикации доступен GitHub connector с`force:false` и`expected_sha`, проверкой идентичности дерева, fetch и soft sync.
