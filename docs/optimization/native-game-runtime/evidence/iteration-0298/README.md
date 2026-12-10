# E0300 / iteration0298 — partial note → command → same-tree resume

**PASS в ограниченной component области; production не изменён.** Parent `6d99b4c7febf568723eff985457eb6153e1d753b`; src `23a84d823d6beaad0c38ad9fe53573a0aad9a489`; tools `15230c4472c9f8482d45d826e29322dd9438b0cb`.

## Вопрос и проверенный путь

E0299 изменил общую границу typed command admission. Его open/count0 witness не исполнял фактическое потребление нот и следующий sparse clock. Новый риск — stale cursor/registration либо повтор принятой ноты на этом стыке; прежние отдельные R43–R57/R45D clock/fence доказательства не исполняли эту новую композицию. Минимальный достаточный уровень — production components с original resources,plain+ASan. Игра для этого ограниченного вопроса не нужна; coupled VM/whole phase остаются отдельной незавершённой приёмкой.

Реально исполнены14точно извлечённых функций FaceFrameRead/fence/leave/metadata publish,actual sparse ActorXAnimRunFrame/start/commit/mirror,LocomotionDecodeFrame и G_Cod1ActorFaceFrameDrain,реальные C1XAnimBegin/C1XAnimStep/command kernels. После Drain вызывается actual GenericInvoke→GenericMutate→LocomotionMutate; следующая clock transaction берёт актуальное дерево. Body SHA/current-source equality и sourceDependencies проверены в обеих конфигурациях. [Validation](VALIDATION.json).

Original2078ATR/47base-face+11run descendants переиспользованы через E0299 resource runner. Выбран фактический клип166; coherent active/sync ancestry — authored recorded input,не упрощённый GAME. Первая нотаphase0.35/frequency1.5: actual partial заканчиваетсяphase0.3515. На том же prepared frame после CLEAR/KNOB продолжение заканчиваетсяphase0.387499988,после restart phase0.075000003. Это локальные witness значения,не времена кампании или original full-game equivalence.

## Результат

8cases на конфигурацию,plain иASan PASS;stdout одинаков. По2sparse storage modes проверены CLEAR,FLAGGED_RESTART,FLAGGED_KNOB,отказ команды при queued packet/внутри delivery callback,публикация команды после Drain и следующий полныйdt0.05 без повторного Begin. Framegeneration3 и tick1000 сохранены. Старая нота/её настоящий payload приняты ровно один раз;CLEAR удаляетtoken/cursor,restart сбрасываетphase/oldPhase,KNOB сохраняетphase/меняетregistrationgeneration/обновляетcursor. Последующая доставка старой ноты отсутствует.

Ещё2cases: последний external current отказывает после уже принятой ноты. Receipt сразу consumed; до успешного metadata cleanup команда отказывает,повтор Drain не вызывает delivery снова,последующие команда/clock продолжаются. Reentry не снимает busy внешней операции. [Plain](plain-receipt.json) · [ASan](asan-receipt.json) · [Actual functions](plain-actual-source.json).

Ограничения: VM/Session/controller/selectors/readiness и native closure callback — authored boundaries. Сам outer public Begin/Step dispatcher не исполнен: тест напрямую вызывает actual native RunFrame. Full FaceFrameClosure и глобальный scheduler/real GSC тут не приняты. Из fixture нельзя вывести разрешение source-owned команд просто из vm_running; существующий one-shot source.claim/current broker остаётся необходимым. Dense legacy clock,multiple named/sync owners,slot reuse across a rendered yield,все команды/фазы и кампания не квалифицированы этим witness.

## Новое архитектурное расхождение

Сохранённые original proofs: GAME2001F41F запускает текущую VM после partial step,2001F42A проверяет deadline и через2001F2E6 сохраняет **тот же** slot. При resume занятость/flag проверяются заново; live дерево и изменения GSC сохраняются. R237 cancellation/restart proof и original budget probe переиспользованы,не запускались заново. [Original stage/budget](../../../ACTOR_ARCHITECTURE_AUDIT.md#budget) · [Notetrack→GSC](../../../../research/gsc-vm-scheduling.md#10-как-нота-анимации-становится-сценарием).

Текущий FoleyDispatchFrame выполняет do/while(resume) до завершения одного актёра и не получает deadline. TrainingCourseClockSteps заранее увеличивает speaking cursor,проверяя expired после целого dispatch. Поэтому existing course cursor **не доказывает original same-slot yield после каждой partial VM границы**. Это подтверждённое расхождение гранулярности cooperative yield в выбранном scheduler;на callback/internal command transaction deadline добавлять нельзя. Source/controller synchronous animation service имеет отдельный контракт. [Точные5functions/следующий контракт](SOURCE_REVIEW.json).

Для исправления нужен private per-row continuation,сохраняющий lease/frame и незавершённый actor cursor. Instructor prepare/resume и speaking callers должны использовать одну семантику;не повторять Begin/weights/oldPhase и не добавлять mission-specific admission. Original deletion/reuse/recheck и current/source-owner границы требуют отдельной квалификации до расширения. Это следующий production этап,не исправленный результат E0300.

## Сборка, игровые проверки, стоимость

Production src/tools не менялись: проверенная GAME60TUs/ABI77-59 из E0299 переиспользована,новой сборки модулей нет. Internal GAME SHA256 `5ed4a191689864f2b9f711f9cdbaf6df1020bf27205295a82758fd483933d5eb` не заменяет user E0297 bundle. Новый GUI/RDP/game не запускались: desktop/input блокер предыдущей необходимой приёмки неизменен. Logical7000/full phase/Look/Training/us_intro остаются pending.

Нового A/B/стоимости/ускорения нет. После общей семантики — copy/allocation/check/traversal/scaling review сoriginal эталоном;2мс не критерий приёмки. Не переносить component PASS на кампанию/полный тик/физическийGPU.

## Воспроизведение

Из корня репозитория,MSVC x86 установлен,build-dir каждый раз новый:

```powershell
python docs/optimization/native-game-runtime/evidence/iteration-0298/run_partial_command.py --main "C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/Main" --build-dir build/native-game-runtime/e0300-repro-plain
python docs/optimization/native-game-runtime/evidence/iteration-0298/run_partial_command.py --main "C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/Main" --build-dir build/native-game-runtime/e0300-repro-asan --asan
```

Это команды воспроизведения,не требование повторять уже успешные неизменные проверки. Original resources читаются локально,в репозиторий не добавляются.

Подготовительные fixture ошибки сохранены только в private builds:missing include paths/profile header;preprocessor main rename пересекался с ancestor fixture;неактивные/несогласованные sync ancestors не воспроизводили partial crossing;idle-check helper нельзя вызывать внутри активной delivery transaction;callback fault index сначала считался без reset счётчика. Исправлен test scaffolding,production guards не менялись. Финальные receipts относятся только к окончательному source и8cases.
