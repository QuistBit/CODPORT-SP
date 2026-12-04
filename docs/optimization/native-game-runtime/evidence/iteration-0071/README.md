# E0073 / итерация0071 — remaining GetMoveDelta DATA batch

Parent `6714b602ade341e1019ba37585be563a8ce63f4f`, production src-tree `1f24b412b4365fd91b48bc26db9966e15ab1f69e` **не изменён**. Закрыта ограниченная source-local/DATA квалификация четырёх оставшихся динамических sites. Это не исполнение оригинальной VM/GAME/Actor и не глобальная приёмка всех аргументов.

| Source/site | Локальный производитель | Допустимые leaf alternatives на путях к запросу | Фазы |
|---|---|---|---|
| SetPoseMovement / CrouchRunToProne1085 | diveanim, definitions1070/1074/1078/1082 | crouchrun2prone_straight, crouchrun2prone_left, crouchrun2prone_right, crouch2prone_gunsupport |0→1|
| ladder_down27 | climbAnim24 | ladder_climbdown |0→1|
| stairs_down27 | climbAnim21/23 | climbstairs_down,climbstairs_down_armed |0→1|
| stairs_up25 | climbAnim16/18 | climbstairs_up,climbstairs_up_armed |0→1|

В CrouchRunToProne switch имеет front/left/right и default: все reaching paths задают один из четырёх literals. Не требуется предположение, что getQuadrant всегда возвращает один из трёх labels; invalid evaluation/cancellation может остановить вызов. В stairs обе ветви if/else полностью задают local. Повторные weaponAnims queries могут наблюдать разное состояние, но третьего leaf не создают. Ladder имеет один dominating literal; проигрываемый ранее ladder_climbon не подставляется в запрос по соседству. Между local definitions и запросом нет нового source-level присваивания. Animation-native consumption не считается записью в binding local. Все контексты generic_human; нет внешнего cached index или параметра, выбирающего arg0. Это source-level доказательство на путях, достигающих query, а не утверждение original switch/coercion/runtime/native-mutation parity или гарантированного вызова. [Hash-bound flow](remaining-value-flow.json).

Переиспользованы E0042 census/winners и его lexer **только для четырёх сохранённых членов**. Нового общего GSC/call census нет. Девять clips и один ATR прочитаны по прежним winning identities, exact bytes/CRC/SHA и before/after container pins совпали. Все девять version14/root-flag2, loops различаются; Python header metadata не выдаётся за decoder acceptance. Коммерческие GSC не извлекались на диск/в Git. [Ресурсные identities](remaining-resource-identities.json) · [План до native runs](resource-case-plan.json).

В существующий `run_gsc_move_delta_resource_test.py` добавлен фиксированный profile `remaining`, привязанный к current1f24/source parent6714. Старые Corner/exposedcombat/ladder-up сохраняют свои old0fe pins: этот source не подменяется текущим. После выбора remaining возврат к каждому прежнему profile восстанавливает точный контекст и byte-identical generated header; C main/production code не менялись. Произвольный список assets или ослабление input/source guards не добавлены. [Совместимость](tool-compatibility.json).

**108 groups plain +108 ASan =216 PASS**, metadata/vector digests совпали. На каждую конфигурацию: один production catalog parse,18 owned decodes,18 decoder EOF refusals,144 DATA accept,135 atomic DATA refusals. Проверены реальные девять исходных clips, source buffers освобождаются до повторных queries, owned roots неизменны. Все четыре actual compiler Source (main +3 whole GSC TUs) и includes/parent bytes/tool/artifact pins проверены до/после. ASan ограничен этими TU/main; VM/Session/provider/Actor не исполняются. По6 warnings в неизменённых GSC источниках, новых ошибок/production defect нет. [Компоненты](component-summary.json) · [Build/commands/provenance](build-summary.json).

В MSVC x86 environment из matching checkout, fresh directories:

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
python -B tools/tests/run_gsc_move_delta_resource_test.py --profile remaining --build-dir build/native-game-runtime/iteration-0071/repro-plain
python -B tools/tests/run_gsc_move_delta_resource_test.py --profile remaining --build-dir build/native-game-runtime/iteration-0071/repro-asan --asan
```

При необходимости указать `--game-main <Main>`. Private readonly resources сохраняются под build output для readback, в публикацию/архив не входят. [Archived one-time VPS producer](source-resource-producer.py) использует pinned private E0042 lexer; native reproduction выше не требует запуска нового census.

Игра/RDP не запускались: существующих production компонентов достаточно для этого вопроса. Source/ABI unchanged; GAME/ENGINE/CGAME/UI повторно не собирались, [E0072 binaries сверены и применимы](production-build-reference.json). Нет performance A/B/ускорения/full SV tick/FPS claim; короткие CPU/wall/memory записи — только functional process diagnostics. Нет нового релиза ZIP. Частота50мс/20Гц и поведение актёров не менялись.

NGR-0117B4D3 в целом остаётся IN_PROGRESS: прежние Corner/exposedcombat/ladder_up ограничения сохраняются, а actual VM/Session/provider/Actor/global-init/traversal требуют своей приёмки. Новых production изменений в integration batch нет. Cadence71/count7, full window70–72 остаётся due/blocked E0071; lastfullattempt69/passnull, unchanged GUI и E0048 integer randomfloat frontier не повторялись.

Следующая независимая P1 задача — NGR-0117B4C: восстановление original magicbullet contract. Переиспользовать E0039 seven-call/retail-table witnesses и matching original GAME hash/function0x20032090; продолжить полное тело после уже известных argc/weapon/vector entry checks. Установить реальные weapon/vector validation/order, trace/damage/event и owner/reentry effects до реализации. Не повторять общий campaign census/table lookup, не заменять magicbullet no-op, bulletTrace/radiusDamage, не обходить integer/GetFloat blocker. B3B2 original postlink publication остаётся BLOCKED существующим E0048/B4B2 contract.
