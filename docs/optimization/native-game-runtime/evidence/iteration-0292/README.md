# E0294 / iteration 0292 — native NODES and Look frame boundaries

Parent 536a223d885e805ad60152e57d751a5d5d024a58; active src 4c191e9a9658f1adc4228c753ad1934d124ed5a4. Production/tools не изменены. Это адресное архитектурное исследование оставшейся NODES/frame композиции после E0292/E0293, а не новый игровой probe или формальное расширение suites.

## Подтверждённый оригинальный контракт

Actual registry row20089590 связывает setlookatanimnodes со wrapper20067380. Три imported GetAnim вызываются в порядке0,1,2 с одним actual actor-derived tree entry; wrapper вызывает helper2005EA40. Wrapper132B и helper230B замкнуты до RET. Helper сохраняет три node cells, выполняет ENGINE97(left,0),97(right,0),109(straight,weight1/blend0/rate1/notify0/force0), обнуляет два slope cells, пишет текущий GAME time в stamp+210 и ready=1. Отдельного7a/7b или animation step нет. Caller/backend execution здесь не выполнялись.

Запись nodes/ready вокруг трёх импортов в оригинале не является сама по себе доказательством port transaction commit/reentry equivalence. Numeric C1AL14_Nodes уже формирует тот же ordered command vector; arithmetic не переписывался. Настоящие native handles и port ordinals не объявляются взаимозаменяемыми.

В этих original wrapper/helper нет сравнения трёх имён скриптовых узлов. Текущий ActorLookApply дополнительно требует look_straight/look_left/look_right. Это подтверждённое ограничение порта относительно исследованного typed API. Оно не даёт разрешения обойти tree/runtime/catalog, actual resource, pending или named ownership. Область других каталогов/ресурсов требует отдельного доказательства.

## Конкретные оставшиеся границы

1. NODES — writer дерева. Current Generic Core делает глубокую копию, но command-only prephase допускает только Generic/Scripted animation mutators. LookApply с NODES затем отказывает по selected-tree clock. Это уже выполненный отрицательный case E0293; он не запускался снова. Возможен общий private command stage с existing phase receipt, deep clone и named ancestor/notify protection. Shallow state-only расширение отвергнуто.
2. Typed NODES success записывает port LookClock=now; actual G_Cod1ActorLookFrame при равенстве tick возвращает раньше pose/step. Native aligned AI call2004E6E3 идёт в2005ED40; entry gates проверяют ready/active/limits/yaw, не constructor-stamp equality в квалифицированном участке. Это новая конкретная гипотеза первого шага, **не доказанная игровая регрессия**. Нужен настоящий порядок original VM/AI/constructor; нельзя сдвигать часы или принудительно интегрировать .05 только по локальной ветви.
3. E0099 actual tag resource witness переиспользован по его честной границе:45typed cases/config и875eye cases/config были non-scripted sampler с authored Session receipt. Он явно не доказывает настоящий busy Session/scripted/source pose consumer. Для full LookFrame нужны его genuine pose/eye/tag и event owners, topology/bind transform недостаточно.
4. CanSee остаётся source-gated genuine perception-provider blocker из E0293. Original script flow, stop/notify order, E0292 named knobs и E0293 state-only Stop не повторялись и не отменены.

## Проверка и воспроизведение

[Verifier](qualify_nodes_frame.py) и [receipt](source-verification.json):5pinned original regions, из них2closed functions, real registry row/argument indices/import slots/direct call targets/command codes/current7source pins PASS. [Contract](NODES_FRAME_CONTRACT.json), [validation](validation-summary.json). Verifier проверяет вручную изученные bytes/operands; это не decoder/emulator/полный native CFG. Raw original bytes/disassembly/resources не публикуются.

```text
python docs/optimization/native-game-runtime/evidence/iteration-0292/qualify_nodes_frame.py --game "<Call of Duty/gamex86.dll>" --output "<new receipt.json>"
```

Первый verifier использовал длину18 вместо19 для null-terminated registration name; assertion отказал до receipt, длина исправлена по actual string. Это ошибка проверки, не изменение оригинала/production. Exploratory disassembly, начатое до aligned boundary, исключено из accepted spans. Функция66830 имеет изученный arithmetic prefix; считать её VM entry по одному соседству было бы неверно. File-wide E8 candidates вручную подтверждены по aligned call sites, полный call graph из byte search не заявлен.

GAME b7ac718b2650151077e47edb8e39f3ea6f6ef94cd616aa51cfa17601b2c875bd/ABI77-59 и компоненты E0292(230/config),E0293(76/config plain+ASan) сохранены и переиспользованы: source/dependencies не изменены. Нет нового compiler/native/game/audio/GUI run, benchmark, полного Training/us_intro или family acceptance. Frozen proposals, sound worktree и user bundles не изменены.

Следующий шаг: USER-20261210_LOOK_NODES_COMMAND_STAGE / P1/P2: реализовать общий private NODES command stage через actual ActorPhaseCommand lease, deep clone, current/resource validation и сохранение named nodes/всех предков/notify. E0294 замыкает original registry→GetAnim(0,1,2)→5EA40: команды97(left),97(right),109(straight), без7a/7b/clock-step. NODES не добавлять в state-only path. Отдельно проверить original typed bindings против текущего hardcoded-three-names ограничения; расширение допуска требует настоящих ресурсов/ownership, не whitelist или отключение guards. Инициализация port LookClock=now и same-tick skip — OPEN original VM/AI ordering question, не доказанный дефект: не менять первый шаг/clock policy на основании одной локальной ветви. Actual scripted pose/tag/frame/notify composition ещё pending; E0099 non-scripted tags не закрывает её. Reuse E0292/E0293 и E0294 proofs, не повторять неизменные suites/game. Каждая связанная строка covered/fixed/BLOCKED перед одной batch user build/game acceptance;50ms/20Hz,original GSC/clientcamera/Pathfinder untouched.
