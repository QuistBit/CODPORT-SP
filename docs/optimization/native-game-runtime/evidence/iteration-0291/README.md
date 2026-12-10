# E0293 / iteration 0291 — StopLookAt is state-only

Связанная проверка выявила ошибку прежнего плана: StopLookAt был сгруппирован с NODES как писатель дерева. Оригинальная закрытая leaf2005ED10..2005ED35 (38B) пишет active=0 и при speed>20 меняет только speed. В ней нет вызовов, записи дерева/часов/notifications; поздний dedicated Look step выполняет затухание. Перепроверен literal20 в оригинальном GAME. [Хеш span/граница](ORIGINAL_STOP_SPAN.json). Исходный arithmetic helper уже сохранял эту семантику; изменён только private ActorLookStateOnlyProposal, который теперь включает STOP и по-прежнему исключает NODES/frame.

Parent 52ae59c1c55738031e87706b342ca2dfbdb06a53; src до e2a8f129c02692a1f71c62b5c597af8d97ad343d, после 4c191e9a9658f1adc4228c753ad1934d124ed5a4. Один production файл g_cod1_actor_look_host.inc,4insertions/3deletions; Core, Apply, Binding, InvokeCore, dedicated frame и arithmetic header неизменны. Нет shared ABI, оригинальных GSC, client/renderer/Pathfinder изменений.

## Контроль и проверка

На реальных ресурсах actual ScriptedInvoke/Mutate регистрирует named clip1647. NODES инициализируется через actual LookApply/Core при committed3750, затем команды исполняются при physical host3800 со старым selected tree/Face clock3750. Существующий Kernel/Stop не переписан.

|Проверка|Фактический результат|
|---|---|
|Parent control, финальная та же fixture|57cases PASS:27early Stop refusals,24same-tick Stop controls,6limits/reacquisition controls|
|Candidate plain и ASan|76/config PASS,152case executions|
|Композиция|named registration → committed NODES → TARGET → LIMITS → STOP → TARGET reacquisition;3inherited modes|
|Скорость Stop|−1,0,1,20,20.5,45,100,1000;27соответствующих early вызовов теперь принимаются;1000 — реальный fallback finishLookAt|
|Ownership/refusal|10callback faults/reentry;6pending/future-clock/nonfinite/runtime/catalog refusals;ready0 Stop допускается;NODES prephase/frame не получают shallow grant|
|Состояние|Полные nodes/notify и initialized name prefix, Face/tree clocks неизменны; результат64B совпадает с прежним численным kernel; единственная revision публикация; state-only сохраняет owned pointers|
|GAME Windows x86|60dependency records,2090existing warnings,noC4013,/O2 /MT /fp:precise /GL;PASS|
|Paired module ABI|GAME77/CGAME59,player1544/usercmd40,4bad sizes refuse,zero syscalls/no init;PASS|

GAME SHA256 b7ac718b2650151077e47edb8e39f3ea6f6ef94cd616aa51cfa17601b2c875bd,4075008B; build wall62.4025814s. [Build](GAME-build.json), [contract](FUNCTIONAL_CONTRACT.json), [source manifest](SOURCE_MANIFEST.json), [validation](validation-summary.json), [bounded supervisors](bounded-supervisors.json), [patch](stop-state-only.patch). Новый DLL внутренний, не распределён; прежний user fa1c2ac bundle сохранён. CPU/wall/memory — учёт процессов, не A/B/ускорение/полный server tick. Whole GAME не ASan; reconstructed компонента инструментирована.

## Связанная оригинальная последовательность

[ORIGINAL_LOOK_FLOW.json](ORIGINAL_LOOK_FLOW.json) фиксирует hash/имена/номера строк и смысл исходного look.gsc без его коммерческого текста. lookThread регистрирует nodes один раз, создаёт cleanup/eyes threads, ждёт look-now и уведомлением отменяет старую target thread. lookAtTarget сначала задаёт TARGET, затем каждые0.05s читает eye/tag, обновляет animations/limits (selection500ms) и eye weights. finishLookAt сначала сбрасывает четыре eye goals, затем вызывает Stop со scaled speed либо1000, потом notify stop-looking. Cleanup вызывает finish; отдельный Stop на59закомментирован и не является вторым вызовом. Входы endon/reacquisition требуют дальнейшего actual VM/event composition.

CanSee(player) — реальный source consumer в TryToGlanceAtThePlayerNow, за gates not-scripted/not-turret, завершённый previous-look interval и расстояние. Это source flow, не выполненная compiler short-circuit/whole-campaign reachability проверка. Нельзя объявить его ни постоянно недостижимым, ни следующим наблюдавшимся пользовательским отказом. Нативный perception provider676B0→6A680/6A2B0 по-прежнему BLOCKED, без clear-ray/constant fallback.

## Граница приёмки и повторяемость

Реальны named registration, LookApply/Core и Face predicates, но внешние VM/Session/controller/resource lifecycle и часть current/provider services унаследованы как boundary leaves. Current callback моделирует time/epoch части actual LookScope, не полный map/pose owner. Outer LookInvokeCore, actual dedicated frame/eye/tag/decay, original script execution/notify cancellation/CanSee не исполнены. NODES prephase всё ещё отказывает. Весь Look family IN_PROGRESS; полного Training/us_intro/gameplay подтверждения нет.

E0292 retained230cases/config reused: Generic/Core/registration/knob/numeric код неизменен, classifier немедленно отказывает для non-Look mutator как прежде. Новая проверка нужна для ранее непокрытых Stop phase/composition и оригинального fallback1000. После расширения final vector до1000 повторены только новые control/candidate fixtures; production build/ABI не повторялись.

Первый control ошибочно требовал pointer retention у старого same-tick clone; исправлено ожидание. Один wrapper отказал из-за занятого имени log до child creation. Candidate v1/v2 показал constant-true authored current после time change; исправлен именно boundary callback по actual LookScope time/epoch contract, production guards не ослаблялись. Финальные control/candidate используют одинаковую fixture. Первые70/config сохранились private, финальные76/config authoritative. Первый dumpbin range без0x отказал; корректный ограниченный range прочитан. Failed/partial receipts не принимаются за PASS.

```text
python docs/optimization/native-game-runtime/evidence/iteration-0291/run_look_state_sequence.py --main "<Call of Duty/Main>" --build-dir "<new scratch>" --expect-accept 1
```

Для ASan добавить --asan; control: --expect-accept 0 --control-ref 52ae59c1c55738031e87706b342ca2dfbdb06a53 с отдельным scratch. Commands/dependencies/hashes — в receipts, коммерческие ресурсы не публикуются.

Следующий шаг: USER-20261210_LOOK_NODES_FRAME_COMPOSITION / P1/P2: по ORIGINAL_LOOK_FLOW.json связать реальный lookThread init/NODES и actual dedicated G_Cod1ActorLookFrame с текущей позой/eye/tag provider, фазами и named owner. NODES/frame действительно пишут дерево: нужен deep-clone/phase/current/resource/notify commit, не borrowed state-only staging. Stop уже state-only, его active/speed меняются сразу, decay принадлежит следующему dedicated шагу; не вводить lazy step. Учитывать настоящий порядок lookAtTarget: initial/refresh TARGET → GetEye/GetTagAngles → SetLookAnims/limits и eye SetAnim → wait0.05 → finish eye resets → Stop → stop-looking notify; повторный вход/endon и actual notify owner ещё pending. Повторно использовать E0292/E0293 и прежние pose witnesses без неизменных reruns. CanSee source-gated, но genuine perception provider всё ещё BLOCKED. Каждая связанная строка covered/fixed/BLOCKED перед одной batch user build/game acceptance; без actor/mission whitelist, original GSC/clientcamera/Pathfinder edits.
