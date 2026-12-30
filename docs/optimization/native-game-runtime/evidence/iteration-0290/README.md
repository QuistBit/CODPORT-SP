# E0292 / iteration 0290 — independent named ancestor commands

Проверяемая гипотеза: реальный пользовательский KNOB_ALL2044/stop2040 не должен отказывать только из-за независимой именованной анимации. Родитель 622254adca5969de60b176abf97024ba598415e6; src до 8d4fbe69f7bdd68705ace41a48a6b234d6522be0, после e2a8f129c02692a1f71c62b5c597af8d97ad343d. Исправлены только два private тела в g_cod1_actor_generic_host.inc; shared ABI, оригинальные GSC, client/renderer/Pathfinder не изменены.

Существующий ActorIndependentNamedKnob теперь принимает KNOB_ALL и KNOB_ALL_RESTART через исходный C1AKR14_Select. Оба binding проверяются, exclusive stop задаёт область. Pending named work, пересечение stop/sync с именованным состоянием и изменение любого named node/его предка остаются причинами атомарного отказа. Реальный kernel работает на транзакционной копии; новые часы, отмена именованных notifications или особые имена актёров не введены. Полная overlapping cancellation вне этого контракта.

Повторно используется оригинальное caller-доказательство [E0100](../iteration-0098/README.md): actual SetLookAnims target2044/stop2040, GAME registry/tree resolver, восемь вызовов с 2–5 аргументами вызывают один ENGINE101 без отдельного шага. Backend того caller-стенда задан сервисом; нового исполнения оригинального кода здесь нет. Численный ENGINE101-контракт не исследовался заново.

## Фактическая проверка

|Проверка|Результат|
|---|---|
|Parent control, те же два actual тела|3/3 отказывают в наблюдавшейся Generic named ветви|
|Связанная новая компонента, plain и ASan|149 в каждой: 3 пользовательских формы, 120 вариантов Look, 19 faults/reentry, 7 отказов binding/pending/phase|
|Варианты ресурсов|10 standing/crouched/corner/sniper leaves × 2 команды × 2 stop depths × 3 режима; 60 допускаются, 60 сохраняют отказ при перекрытии|
|Named phase regression|38/config, plain+ASan PASS|
|Untagged phase commands|43/config, plain+ASan PASS; без дополнительного шага|
|Всего финальный candidate|230/config × 2 = 460 case executions PASS|
|GAME Windows x86|60 dependency records, 2090 существующих warnings, C4013 отсутствует; /O2 /MT /fp:precise /GL; PASS|
|Межмодульная загрузка/ABI|GAME77/CGAME59, player1544/usercmd40, 4 bad sizes refuse, zero syscalls/no GAME init; PASS|

GAME SHA256 a172a8997a8f27012bb512da9adc26be7ebcb2c74bab2dd191484523fce4be54, 4075008B. [Сборка](GAME-build.json), [контракт](FUNCTIONAL_CONTRACT.json), [manifest](SOURCE_MANIFEST.json), [валидация](validation-summary.json), [bounded supervisors](bounded-supervisors.json), [патч](named-ancestor-commands.patch). Новый DLL внутренний, пользователю не выдан; fa1c2ac bundle сохранён.

Компонента использует actual ScriptedInvoke/ScriptedMutate registration, GenericInvoke/Core/mutators и оригинальные Look/named resources. Session/controller/provider classification и внешний lifecycle closure остаются заданными сервисами унаследованного стенда. Наблюдавшийся user Generic domain выбран явно; счётчик внутри named ветви только наблюдает вход (exact reverse/hash proof в receipts). Это не полный VM/Session/GAME lifecycle и не native full-game parity. Проверяются named nodes/все предки, initialized names prefix, notify/pending/generation/Look cells/clocks, полный массив результата и единственная revision публикация; неиспользуемый хвост sparse names не является состоянием.

ASan покрывает reconstructed компоненту, не весь GAME. Plain/ASan historical named и untagged suites повторены из-за изменения их private Generic dispatcher/helper. После fixture/receipt исправлений production не менялся, build/ABI не повторялись. Все принятые supervisors завершились exit0, без timeout, дочерние процессы собраны. CPU/wall/memory в receipts — учёт выполнения, не A/B/ускорение/стоимость server tick.

## Воспроизведение

Из корня репозитория (локальный main с законно установленными ресурсами):

```text
python docs/optimization/native-game-runtime/evidence/iteration-0290/run_look_family.py --main "<Call of Duty/Main>" --build-dir "<new scratch>" --expect-accept 1
```

Для ASan добавить --asan; для контроля --expect-accept 0 --control-ref 622254adca5969de60b176abf97024ba598415e6 в другом scratch. Зависимости и команды компиляции сохранены в receipts; оригинальные ресурсы не публикуются.

## Отклонённые попытки и граница приёмки

Первое main-macro переименование конфликтовало с inherited main; исправлено явное имя исторического entry. Два inherited режима сначала проходили другую locomotion ветвь; эти проходы не приняты за user reproducer, добавлена явная Generic классификация и наблюдение входа. Сравнение неинициализированного capacity tail sparse names отклонено, сохранён initialized prefix. Baseline extractor сначала нашёл forward declaration, заменён full signature. ABI process успешно завершился, но последующая печать supervisor имела NameError; использован сохранённый результат без повторного запуска. Qualifier исправлен по фактической схеме receipts (bounded flags относятся к supervisors, не внутренним steps) и stat.st_size property; тесты не повторялись. Более ранние private receipts сохранены.

Семейство Look остаётся IN_PROGRESS. TARGET/NODES/STOP/limits/pose/events требуют связанной композиции; CanSee явно BLOCKED perception provider. Никаких игровых/GUI/audio/original-native запусков, полного Training/us_intro или performance claim в этой итерации. Маркер [376 generic named] теперь фиксирует вход в проверяемую ветвь и сам по себе не доказывает отказ.

Следующий шаг: USER-20261210_LOOK_STATE_PHASE_COMPOSITION / P1/P2: проверить связанную последовательность SetLookAtAnimNodes → named face/body → SetLookAnims → SetLookAt/SetLookAtYawLimits → настоящий dedicated step → StopLookAt → повторное получение цели, с реальными фазами/ресурсами и владельцами событий. TARGET/YAW_LIMITS допускают state-only prephase; NODES/STOP изменяют узлы и требуют корректного deep-clone/commit, их нельзя добавить к shallow state-only пути. Для каждого связанного метода сохранить covered/fixed/BLOCKED evidence до новой пользовательской сборки. CanSee отдельно BLOCKED genuine perception provider, без константы/clear-ray fallback. Сохранить результат E0292 и ранее доказанные алгоритмы; никаких последовательных игровых probes каждого метода.
