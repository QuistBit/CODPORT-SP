# E0033 — полный actual GAME cold privacy root

Итерация 0031, NGR-0117 часть A. Parent `4b649ac19d6c2be2db0ee2076ba4fb2479d5b8da`, production src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a`. Протокол согласован с root после source/harness design и фиксируется до нового native runtime. Это критерии proof, а не утверждение PASS.

## Цель и новая граница

Собрать console EXE с новым standalone main и всеми 60 actual production GAME objects. Проверить настоящий `G_Cod1EntityStorageProtected` с полной связанной private-predicate closure в холодном static-initialized состоянии, без GAME world/startup initialization. Production тела, globals и public facade getters входят в реальные GAME objects, не копируются в scaffold и не заменяются field/predicate stubs.

Это новая граница, поскольку в прежней GETEYE/FACE композиции EntityStorageProtected был заменён узким ActorGenericPrivate, а GoalHost facade задан fixture. GoalLease, MapAvailable, EntitySameAllocation и registry predicates уже были actual ancestor code и не считаются новым исследованием. E0032 private sampler candidate остаётся REJECTED и в этом опыте не возвращается.

Холодное состояние сохраняет настоящие статические initializers, включая ненулевые constants/facades. Оно не означает, что все GAME bytes нулевые. Ни актёры, ни warmed resources/cache, ни полный GoalBuffers admission или authority цепочка VM/Session этим proof не устанавливаются.

## Actual build и provenance

Выполнить свежую GAME-only компиляцию двух конфигураций с точной production MSVC x86 recipe: plain и ASan. Plain сохраняет штатные flags, `/GL` и `/LTCG`. В ASan `/GL` и `/LTCG` удаляются только по требованию совместимости sanitizer; все различия flags явно перечисляются. Linking использует все 60 production objects и standalone main; recipes, compiler/linker paths и hashes, commands и libraries сохраняются. DLL build или заимствование одного старого EXE вместо этой компиляции не заменяют gate.

Для каждой конфигурации сохранить hashes всех 60 objects, main object и linked EXE. Проверить фактические compiler `Data.Source`/`Includes` для всех translation units, direct source hashes и состояние headers/resources по group непосредственно после compilation и ДО следующего overwrite. Поздний hash текущего файла не подменяет compile-generation state. Сохранить build/link recipe и source dependency JSON с raw hash links, подтверждающие именно выполненную конфигурацию. Generated-source ancestry или прежний module manifest не объявлять новой compilation.

Production `src` и его Git tree должны остаться неизменными. Source/head/recipe pins проверяются до и после опыта, unknown local changes не удаляются. Original commercial assets не нужны и не публикуются. Нового full four-module build/archive нет.

## Конечные семантические проверки

Четыре свежих plain children и один свежий ASan child исполняют одинаковый finite набор probes. Проверять доступные public facade/private ranges, interior/boundary overlap, local/heap outside ranges, zero-size cases и declared NULL/overflow cases по фактической семантике privacy predicate. Не приписывать NULL/overflow общую public buffer-admission политику: standalone root не является GoalBuffers или разрешением memory dereference.

Expected classifications фиксируются по actual source и exact sizes перед runtime; runtime не используется для подгонки oracle. Проверять одинаковые typed receipts/classifications во всех пяти children, порядок и полноту cases, declared read-only invariants доступных roots и cleanup выделенного standalone memory. Область наблюдаемого state/hash описать точно; checksum не объявляется exact whole GAME state oracle.

ASan child обязан завершиться успешно без sanitizer diagnostics. Каждый child должен иметь проверенный x86 binary/source identity, exit 0 и полный строгий native receipt; exit 0 без receipt недостаточен. CLI/input/schema negative cases и условия сохранения failed reports определяются finite harness protocol и сохраняются с реальными exit/stdout/stderr. Native runs и cleanup не подменяются статическим review.

## Приёмка и ограничения

Приёмка — завершённые source/compiler/object/link proof, 4 plain +1 ASan functional runs, strict typed/classification equality, заявленные fault/boundary/cleanup проверки и отсутствие production changes. Решение при успехе относится только к full actual cold privacy-root component. NGR-0117A можно закрыть DONE, но NGR-0117 в целом остаётся IN_PROGRESS до отдельной actual warm provider/cost части B.

Counted configuration не требуется: production неизменён, observation/cost candidate отсутствует. CPU user/kernel/total, wall и peak WS/pagefile фиксируются как whole-child bookkeeping, без performance experiment, source-vs-fixture attribution, speed gate, speed claim или скрытого вычитания setup. В этой итерации не проводится paired optimization benchmark.

Этот proof не подтверждает warmed actor/resource costs, campaign/player startup, full GoalBuffers admission, VM/Session authority, полный SV tick, dynamic call frequency, numerical animation equivalence или клиентскую интеграцию. Он не разрешает следующий check elision автоматически. Переход к actual warm closure/cost требует отдельного source/lifetime/workload protocol и predeclared measurements. Simulation остаётся 50 мс /20 Гц, автоматизация ACTIVE каждые 30 минут.
