# E0295 / iteration 0293 — explicit NODES command stage

Принят общий private selected-prephase допуск NODES: existing ActorPhaseCommand lease, actual deep clone, graph/resource/current checks и прежний final owner commit. NODES не включён в borrowed state-only путь; frame mutator тоже не получает этого допуска. После реальных97/97/109 kernels дополнительно проверяются весь notify state, initialized names prefix и каждый live named node/все его предки. Если они меняются, clone отбрасывается без частичной публикации.

Parent 2878f7c7bf1b5268e5d8019dc0ab10e48f164e3b; src 4c191e9a9658f1adc4228c753ad1934d124ed5a4→bcebc82fc2a567c5c7b9298d97ae3dc3a95aa9c3; tools 1c3ae2d052ae519de08b765f8184485b6f5f9d46→41e491171826e9391e0c8c6192b84d9dd5b43668. Изменены два private server includes и общий phase-test builder, который импортирует новые actual helper bodies/prototypes. Public headers/ABI, arithmetic kernels, StateOnlyProposal/LookApply/Binding/InvokeCore/dedicated frame и constructor LookClock не изменены. Original NODES registry/command-only доказательство E0294 переиспользовано, не повторено.

## Важное найденное взаимодействие

Первый control с реальным свежим ScriptedInvoke/clip1647 показал: NODES действительно меняет shared named ancestor4 с current≈.001/remaining.125 на current1/remaining0. goalWeight уже1. Поэтому безусловный допуск NODES при named state был бы неверным независимым контрактом. Это не исправлено снятием guard или ручной правкой весов.

Положительная named-композиция использует реальную предшествующую NODES initialization/TARGET из E0293, после которой ancestor уже стабилен. Отдельно проверены три genuine no-named initializations. Свежий named/blending-ancestor случай сохранён как отрицательный: proposed reset изменяет дерево на clone, candidate отказывает, original source nodes/Look cells/notifications остаются прежними. Same-tick старый путь сохранён; новое неизменное-named ограничение относится к расширению selected prephase. Полная original overlap ownership/cancellation не объявлена восстановленной.

## Фактическая проверка

|Проверка|Результат|
|---|---|
|Exact parent Core control, финальная fixture|6cases PASS:3prephase refusal,3same-tick accepted controls|
|Новая NODES компонента|45/config plain+ASan PASS|
|Основные составные случаи|Actual named registration+prior NODES,3modes×pre/post;3no-named initializations;3NODES→TARGET→LIMITS→STOP1000→reacquisition sequences|
|Атомарность/ownership|19callback/resource/phase/reentry faults;9binding/catalog/pending/clock/detached refusals;1real shared-ancestor counterexample;4private clone corruption checks|
|Связанная Generic family regression|149/config plain+ASan PASS|
|Named phase/untagged phase regression|38+43/config plain+ASan PASS|
|Всего final candidate|275/config ×2 =550case executions PASS;control6 отдельно|
|GAME Windows x86|60dependency records,2090existing warnings,noC4013,/O2 /MT /fp:precise /GL;PASS|
|Paired module ABI|GAME77/CGAME59,player1544/usercmd40,4bad sizes refuse,zero syscalls/no init;PASS|

GAME SHA256 7e21ade9de364f42ddda97304f2952b3759137cbcc0da252b249d451c4a0176f,4075008B. Build wall63.7250052s. [Build](GAME-build.json), [contract](FUNCTIONAL_CONTRACT.json), [manifest](SOURCE_MANIFEST.json), [validation](validation-summary.json), [bounded supervisors](bounded-supervisors.json), [zero-context review patch](nodes-command-stage.patch). Internal DLL ещё не выдан пользователю; fa1c2ac/старые архивы сохранены.

Components выполняют actual registered Scripted/Look/Core/phase/helpers на original resources; outer VM/Session/controller/resource lifecycle classifiers, часть closure/current services остаются authored boundary leaves. Physical host3800 и committed tree/Face3750 различимы; test initial states для pre/post являются компонентными условиями, не доказательством original VM/AI chronology. Typed outer LookInvokeCore/constructor clock, actual dedicated frame/eye/tag/scripted pose/notify graph здесь не исполнялись. Whole GAME не ASan; reconstructed компоненты инструментированы. Никаких original-native/game/audio/GUI runs, full Training/us_intro/family или performance claims.

Core изменён, поэтому230/config связанных Generic/named/phase cases повторены один раз. E0293 pure TARGET/LIMITS/STOP результаты переиспользуются: их функции/state-only branch неизменны; прежний отрицательный NODES prephase case намеренно заменён этим контрактом. Две промежуточные42case сборки сохранены private; финальные45/config включают реальные no-named initializations. После fixture-only расширения production build/ABI не повторялись.

Первый parent fixture неправомерно требовал неизменных named ancestors у любого NODES; фактическое изменение ancestor4 стало отдельным отрицательным witness. Diagnostic compile сначала ссылался на несуществующий allocated field; исправлен только на actual remaining. Старые failed/partial receipts не считаются PASS. No production guard/clock/GSC обходов.

```text
python docs/optimization/native-game-runtime/evidence/iteration-0293/run_look_nodes_command.py --main "<Call of Duty/Main>" --build-dir "<new scratch>" --expect-accept 1
```

ASan: --asan; parent control: --expect-accept 0 --control-ref 2878f7c7bf1b5268e5d8019dc0ab10e48f164e3b с отдельным scratch. Control восстанавливает exact old Core/classifier; неиспользуемые текущие helper definitions не дают ему новую admission. Original resources не публикуются.

Остаётся three-name restriction, native first-step order, actual frame/pose/events и CanSee provider. Следующий шаг: USER-20261210_LOOK_TYPED_NODE_BINDINGS / P1/P2: по E0294 original GetAnim(0,1,2)→5EA40 квалифицировать реальный typed binding/resource domain против hardcoded-three-names ограничения ActorLookApply. При доказанном общем ресурсе заменить name whitelist проверенным binding/resource/ownership механизмом, сохраняя порядок3операндов, actual deep clone, phase lease, named ancestors/notify и атомарный отказ. E0295 stage принят только при независимости: freshly registered named1647 реально имеет blending shared ancestor4; NODES snaps it и такой prephase остаётся refused. Не подгонять source weights ради admission и не считать overlapping native ownership/cancellation восстановленными. Constructor LookClock=now/same-tick skip остаётся OPEN original VM/AI order; dedicated frame/scripted pose/eye/tag/events ещё pending, не подменять bind pose или lazy step. Reuse E0294 source/E0295 components; повтор только по изменённой зависимости. Каждая связанная строка covered/fixed/BLOCKED перед одной batch user build/game acceptance;50ms/20Hz,original GSC/clientcamera/Pathfinder untouched. CanSee genuine perception provider BLOCKED.
