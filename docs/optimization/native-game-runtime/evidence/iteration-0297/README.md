# E0299 / iteration0297 — типизированный допуск команд на предыдущем владельце

Статус: **компоненты/компиляция PASS; actual GAME приёмка BLOCKED_DESKTOP_INPUT_PAUSED_BEFORE_TARGET**. Parent `c3fb259bff9eb5017f6c5e9fb8ecab8ff6168942`; src tree `23a84d823d6beaad0c38ad9fe53573a0aad9a489`; tools tree `15230c4472c9f8482d45d826e29322dd9438b0cb`. Последний принятый commit определяется Git, не самоссылочным SHA документа.

## Причина и изменение

User log E0298 дважды показывает FLAGGED_ALL164/runanim на logical7000. Однако проблема относится к общей границе phase/row/operation: ранняя VM может вызывать типизированный обработчик до clock step данного актёра. Дублированный список методов в phase layer отказывал ALL-вариантам до реального mutator.

`ActorGenericTransactionCore` теперь распознаёт существующие типизированные Generic/Scripted/Face mutator boundaries. Closed previous-row receipt подтверждает исключительно владельца/фазу. В приватном stage реальный typed mutator проверяет метод, параметры, ресурсы, registration и notify; после изменения проверяется prospective `ActorFaceFrameClosure`. Сохраняются resource epoch, graph validity, current callback, immutable request/entity/actor/revision, phase revalidation до/после внешнего кода и final publication fences.

Два method enum classifier удалены. Новые ordinal/actor/mission исключения не добавлены. Clock/query/noChange не получают command privilege. Elapsed-time advance, перенос VM, guard494, mounted/detached путь и partial clock не изменены. Look state-only/NODES сохраняют собственный контракт. Legitimate command restart исполняется mutator; из него не следует разрешение скрыто продвигать часы.

## Проверка

Изменён общий transaction, поэтому заново выполнены actual Generic→Locomotion и Face routes, retained phase43 и actual Scripted139 suites. Новый контроль61cases/8дополнительных отказов; кандидат91plain и91ASan/0этих отказов. Использованы оригинальные2078ATR/47base-face clips и11run descendants166..176. Покрыты9методов, prior/same/open same-tick/count0,3storage режима, mixed actors,19callback faults/reentry, owner/frame/pending/mount/time/resource/numeric/admission и post-mutation closure refusal. Проверены атомарный отказ, отсутствие clock advance, соответствие nodes/notify реальному pure mutator proposal и неизменность второго актёра.

Boundaries остаются явными: Session/controller/selectors заданы компонентом; новый FaceFrameClosure entry делегирует actual LocomotionClosure при authored readiness. Полный actual FaceFrameClosure/global scheduler этим не исполнен. Retained actual Scripted suite не доказывает все возможные Scripted состояния и фазы. [Receipts и ограничения](COMPONENT_VALIDATION.json).

GAME:60TUs,2090existing warnings,noC4013,compile/link PASS. Фактически прочитанные два изменённых inputs совпали со snapshots. Internal GAME4076544B, SHA256 `5ed4a191689864f2b9f711f9cdbaf6df1020bf27205295a82758fd483933d5eb`. ABI с неизменными actual consumers:77/59,player1544/usercmd40,4bad sizes,0syscalls PASS; GAME init/audio не запускались. [Build](GAME-build.json). Модуль пользователю не выдан.

Воспроизведение нового компонента из корня репозитория (каждый build-dir новый):

```powershell
python docs/optimization/native-game-runtime/evidence/iteration-0297/run_phase_operation.py --main "C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/Main" --build-dir build/native-game-runtime/e0299-repro-control --control-ref c3fb259bff9eb5017f6c5e9fb8ecab8ff6168942
python docs/optimization/native-game-runtime/evidence/iteration-0297/run_phase_operation.py --main "C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/Main" --build-dir build/native-game-runtime/e0299-repro-plain
python docs/optimization/native-game-runtime/evidence/iteration-0297/run_phase_operation.py --main "C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/Main" --build-dir build/native-game-runtime/e0299-repro-asan --asan
```

Это команды воспроизведения, не требование повторять уже успешные неизменные проверки. Original resources локальные, в репозиторий не добавляются.

## Необходимая игровая приёмка

Вопрос: проходит ли coupled actual VM/Session/provider/clock/notify logical7000 и последующую реальную работу? Один isolated owned процесс загружен с source-correlated GAME и известным app-local llvmpipe; неизменные fa1 ENGINE/CGAME/UI. Initial watchdog3600s продлён до3660s по подтверждённому loading progress без restart.

Прогон **BLOCKED_DESKTOP_INPUT_PAUSED_BEFORE_TARGET**, а не hang/timeout. Last profilehost1750; actual logical7000 не достигнут. CreateForMonitor0x80070057 блокирует screenshot. Два read-only x86 minidump не содержат exception; main находится в обычном Com_Frame→SCR_UpdateScreen→render swap/Mesa wait, workers исполняют generated texture code. Private symbol relink из неизменных ENGINE objects имеет идентичный.text; running EXE не заменён.

Read-only bounded source-mapped state уточнил причину: client CA_ACTIVE8,UI keyCatchers2,cl_paused1/sv_paused1. Между13:02:21Z и13:03:51Z com_frameNumber вырос88127→92866; клиент продолжает работать, сервер штатно на паузе. По fresh unique returned window попытка Escape через Computer Use отказала GetCursorPos/Access is denied0x80070005; после неё пауза сохранилась. Это конкретное ограничение desktop/input, длительность/низкая скорость не использовались как доказательство hang.

После подтверждения внешнего блокера только собственный child остановлен и reap PASS. Wall1761.440983s;user5422.078125/kernel146.6875/total5568.765625CPU s;peakWS565334016B,peakcommit811536384B — весь startup/client/GAME/llvmpipe, **не GAME benchmark**. Watchdog не истёк. Все original/runtime/Mesa inputs неизменны. [Санитизированный результат](GAME_ACCEPTANCE.json); raw console/dumps/память остаются приватными.

Необходимое ожидание регулируется новой [политикой](../../TESTING_POLICY.md): нет искусственного cadence/начального timeout предела, slow softwareGL не доказательство зависания. Compile/components не заменяют незавершённую actual приёмку. Повторить batch после восстановления доступного desktop/input либо новых различающих данных, не повторять неизменный paused run/RDP/menu smoke. Full Training/us_intro и весь [phase audit](../../ANIMATION_COMMAND_PHASE_REVIEW.md) **не приняты**.

## Стоимость и политика

Нового сравнительного performance опыта нет; ускорение не заявлено. Новый prospective closure требует последующего cost review после семантики. Эталон — original CoD при эквивалентной работе;2мс не критерий приёмки. CPU/wall/copies/allocations/checks/traversals/memory/scaling рассматриваются отдельно; whole-game performance сравнение — на физическом GPU.

Supervisor получил positive finite `extend N` без restart; initial7200 upper cap снят.12boundary cases/py_compile и actual live extension PASS. Owner/termination/reap guards сохранены. [Validation](WATCHDOG_VALIDATION.json). Это минимальное изменение для конкретной необходимой приёмки, отдельный бесконечный infrastructure этап не создаётся.

## Принятие и следующий шаг

Компонентный срез принят в ограниченной области, игровой target не проверен из-за desktop/input блокера. Общая phase architecture остаётся IN_PROGRESS: qualify actual partial/notetrack cancellation/resume, mixed readiness, later VM/POST/AI/publication и provider/pose/MG domains. Сохранить owner/current/resources/exactly-once notify; не объявлять disjoint-only ограничения оригинальной общей семантикой.

Первоначальные component fixture ошибки (не production): отсутствующий FLAGGED helper include; face metadata builder вместо actual Generic locomotion builder; fixed950 assertion при same-tick. Исправлены в тестовом scaffolding без ослабления resource guards. Частные промежуточные58/87case результаты заменены финальными61/91. Watchdog huge integer overflow исправлен до финальной проверки. Не повторять эти подходы как новые исследования.
