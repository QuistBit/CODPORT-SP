# E0296 / iteration 0294 — typed NODES and original eye-parent retiming

Связанная проверка восстановила два общих механизма. Без live named animation NODES принимает реальные typed bindings вместо фиксированных3role names; graph/resource/phase/current checks прежние. Named domain пока сохраняет прежний qualified role bound: arbitrary named bindings требуют отдельной ownership/notification реконструкции. Это частичная generalization, не полная отмена всех ограничений native API.

Проверка настоящих original lookAtTarget/finishLookAt eye SetAnim consumers обнаружила ещё один конкретный отказ до нового игрового запуска: eyes_straight1614,weight1,blend0.1 является unnotified ancestor реального named clip1647. ENGINE109 kernel меняет только remaining duration; текущий/целевой вес,rate,phase/cycles не меняются. Старый independent SET guard запрещал даже это retiming. Новый общий допуск разрешает **только remaining** у requested unnotified strict ancestor. Любая другая изменённая named cell/ancestor, live named target, goal/current weight/rate/activation, phase/cycle или pending ownership по-прежнему отказывает. NODES exact ancestor fence не ослаблен.

Parent 4b6b35a9ba7d2700aa72d5ab24d83576db8160b6; src bcebc82fc2a567c5c7b9298d97ae3dc3a95aa9c3→db4f86c3e1b90b110a53de0a06752795fb032b7e; tools unchanged 41e491171826e9391e0c8c6192b84d9dd5b43668. Два private server includes; public headers/ABI, numeric kernels, Core, LookClock/dedicated frame и GSC не менялись. E0294 registered GetAnim/97/97/109 shape и E0293 original look.gsc flow переиспользованы.

## Фактические проверки

|Проверка|Результат|
|---|---|
|Exact parent Apply/Core/NamedSet control|54cases PASS:6canonical typed accepts,42alternate typed refusals,4eye-parent refusals и2уже работавших current-tick journal accepts|
|Candidate typed cases|70/config:48no-named binding cases,9invalid/current-resource refusals,12retained named-domain cases,1shared-ancestor refusal|
|Original eye command consumers|78positive/config:4real eye leaves×3weights×3modes×pre/post + eyes_straight1/0.1; unchanged clocks/notify/named state|
|Retime boundaries|5negative/config:goal/rate change,activation by zero blend,pending named event,live named target; atomic refusal|
|Новая компонента|153/config plain+ASan PASS|
|NODES phase regression E0295|45/config plain+ASan PASS|
|Всего final candidate|198/config×2=396executions PASS;control54 отдельно|
|GAME Windows x86|60dependency records,2090existing warnings,noC4013,/O2 /MT /fp:precise /GL;PASS|
|Paired module ABI|GAME77/CGAME59,player1544/usercmd40,4bad sizes refuse,zero syscalls/no init;PASS|

48typed cases:6permutations реальных canonical bindings и2distinct original zero-interval resource triples,3modes×pre/post.42previous alternate refusals теперь допускаются. Новый eye retime исправляет4control refusals;2current-tick cases уже имели другой qualified journal path и не выдаются за новый gain. Numeric remaining берётся из unchanged kernel, не из вручную установленного float0.1.

GAME SHA256 63d5a7c1ef54b7cac9cc0ce3239d2826ba56fb8a116ae079871626fed04fcea8,4076032B; build wall60.8304805s. [Build](GAME-build.json), [contract](FUNCTIONAL_CONTRACT.json), [manifest](SOURCE_MANIFEST.json), [validation](validation-summary.json), [bounded supervisors](bounded-supervisors.json), [zero-context patch](nodes-command-stage.patch). Internal DLL ещё не выдан пользователю; fa1c2ac/старые архивы сохранены. CPU/wall/memory — учёт, не performance A/B/full-tick gain.

## Граница приёмки

Actual typed binding/kernel/Look/Generic/phase/registered named source исполняются на real original resources. VM/Session/controller/resource lifetime и часть provider selectors остаются boundary leaves. Eye cases используют Generic-domain fixture services, выбранные для user4300; это не подтверждает каждый production eye selector. Actual coupled game/pose/notify/first-step chronology здесь не исполнялись. Whole GAME не ASan; reconstructed components инструментированы. Никаких original-native/game/audio/GUI runs или full Training/us_intro/family claims.

E0295 NODES regression повторён из-за changed LookApply; остальные230Generic/named/phase cases переиспользуются по unchanged methods/Core/phase/knob contracts. New153cases непосредственно покрывают changed binding и NamedSet branches, включая original-script eye consumers. Failed/partial attempts не считаются PASS.

Первый eye reference случайно вызывал pure mutator дважды; исправлено на один вызов. Legacy LookEpoch не является универсальным resource-current ключом: inspected active-assets route выбрал general resource provider; финальный missing-provider negative отзывает именно его service, production guards не отключались. Первое ожидание6parent eye refusals было неверным: actual current-tick journal уже принимал2cases. Контроль скорректирован по исполненной ветви; exact parent SET snapshot остаётся прежним. Qualifier имел лишнюю закрывающую скобку, исправлен без повторной production сборки. Final control/candidate fixtures одинаковы.

```text
python docs/optimization/native-game-runtime/evidence/iteration-0294/run_look_typed_nodes.py --main "<Call of Duty/Main>" --build-dir "<new scratch>" --expect-accept 1
```

ASan: --asan; control: --expect-accept 0 --control-ref 4b6b35a9ba7d2700aa72d5ab24d83576db8160b6 в другом scratch. Exact old Apply/Core/NamedSet восстанавливаются отдельно; оригинальные ресурсы не публикуются.

Следующий шаг: USER-20261210_LOOK_BATCH_FUNCTIONAL_ACCEPTANCE / P1/P2: завершить evidence matrix всех14descriptor routes и связанных original look.gsc consumers с covered/fixed/BLOCKED статусами; затем один batched functional run E0292–E0296 для реальной цепочки4300/SetLookAnims→eye SetAnim/eyes_straight277→finish eye resets/Stop/notify. Вопрос: проходит ли actual current VM этот connected frontier с GAME63d5a7c1ef54b7cac9cc0ce3239d2826ba56fb8a116ae079871626fed04fcea8 без нового named/phase refusal; minimum expectation — source-correlated progress beyond4300 and eye retiming, не full Training claim. Reuse user E0291 log/source flow: mandatory GetEye/GetTagAngles precede failing SetLookAnims; это real path progress, не численная pose parity или доказательство всех scripted providers. Source/typed components покрывают Generic lane; coupled VM/Session/pose/notify нужна адресная приёмка, без нового общего GUI/RDP/menu smoke. Genuine CanSee perception provider и arbitrary named NODES/parent weight/rate/cancellation BLOCKED; constructor LookClock first-step original VM/AI order OPEN, код не менялся. Не блокировать независимые proved fixes; если GUI/input действительно недоступен, сохранить exact blocker и подготовить одну root-layout batch DLL/build для прямого WolfSP.exe Proton со старыми2Steam args, безPS/BAT/CFG/path flags. Original resources/user archives не менять;50ms/20Hz,clientcamera/renderer/Pathfinder untouched. Full Training/us_intro остаётся pending.
