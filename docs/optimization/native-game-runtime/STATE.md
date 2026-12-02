# Состояние автономной работы GAME

| Поле | Состояние на 2 декабря 2026 года |
|---|---|
| Рабочая копия | `C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime` |
| Рабочая ветка | `optimization/native-game-runtime` |
| Исходная ветка | `architecture/native-actor-runtime` |
| Base SHA | `be32540c857f6b099eade25f843065263eb19c6b` |
| Последний принятый коммит до итерации | `32f213b0045bd21b65224c41e13ba5073b856975` |
| Итерация | `0004` |
| Этап | P1/P3/P6, GAME bone provider/cache baseline |
| Текущая подзадача | Итерация 0004 закрыта, E0006 PASS, NGR-0104 остаётся IN_PROGRESS |
| Проверки текущего опыта | 225 cases, тихая и ASan сборки PASS, baseline 72 процесса PASS |
| Производственное состояние | Принятый GETEYE E0005, исходная точка итерации `32f213b` |
| Автоматизация | `codport-sp-game`, активна каждые 30 минут в этом чате |

Актуальная вершина определяется Git. Поле последнего принятого коммита относится к состоянию до текущей итерации. Запуск продолжает работу под процессным mutex по [регламенту](AUTOMATION.md).

**Текущая работа**

Создан `actor_bone_provider_test.c` с runner для фактического разреженного GAME bone provider/cache. Его граница охватывает реальные GAME lease/layout structs, `ActorServerBonesFor`, `ActorGroupTagBank/QueryBones`, production bank/nodes/sample/sparse build и world math. Используются синтетические DObj с 55 костями и 84 typed clips. Внешние resource FS, clock selection, provider fences и reentry в текущем компоненте не исполняются. [Карта границ](evidence/iteration-0004/provider-boundaries.md) · [Проверки](evidence/iteration-0004/provider-components.json)

Следующий точный шаг — E0007, отдельный A/B и B/A для warm ready target. После прежних input/key checks исследовать переход от `C1DObjBoneReady` к существующему `C1DObjWorldTag` с обходом создания локального плана с нулевым числом строк. Сохранить World guards, cold/warm, stale plans, failures и invalidation, проверить тот же численный результат и затем измерить новую ревизию. E0007 имеет статус TODO, производственный кандидат в итерации 0004 не вводился. Полный FACE ownership/resource replay остаётся открытой частью NGR-0104. [Опыт E0007](EXPERIMENTS.md)

Существующие девять suites прошли 40 процессов, новый `actor-bone-provider` — четыре раунда по 225 cases. Всего десять suites и 44 функциональных процесса, отдельно тихий бинарник и debug MSVC x86 ASan прошли 225 cases с retained allocations 0. Baseline завершил 72 процесса и 12384000 queries на одной production версии. Девять count-процессов по десять queries подтвердили warm/cold invariants. [Regression](evidence/iteration-0004/existing-components.json) · [ASan](evidence/iteration-0004/asan.json) · [Baseline](evidence/iteration-0004/baseline.json) · [Счётчики](evidence/iteration-0004/query-counts.json)

**Принятые результаты и сборка**

Итерация 0002 приняла float query replay и regression/measurement-инфраструктуру, E0003 отклонён. Итерация 0003 приняла GETEYE matrix translation E0005 по компонентным критериям и полной сборке. Подробная история, исходные выборки и ограничения находятся в [журнале опытов](EXPERIMENTS.md), [BENCHMARKS.md](BENCHMARKS.md) и evidence [0002](evidence/iteration-0002/input-manifest.json) и [0003](evidence/iteration-0003/input-manifest.json).

Полная MSVC x86 сборка `WolfSP.exe`, `qagamex86.dll`, `cgamex86.dll`, `uix86.dll` итерации 0003 имеет статус PASS. Её src-tree — `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4`. Локальный архив `CODPORT-SP-native-game-runtime-32f213b-windows-x86.zip` создан в outputs этого чата, SHA-256 `ec8d2b0801f0e1aaca1444e6b317c0d1d576d45b8fd21337986bb66220d96cec`. Актуальность новой полной сборки определяется производственным diff текущей итерации. [Манифест четырёх модулей](evidence/iteration-0003/build-manifest.json) · [Передача сборки](HANDOFF.md)

**Границы и блокеры**

E0004 проверял реальные GETEYE adapters при явно отмеченных matrix/resource/clock/VM fixtures. E0006 расширяет baseline на конкретный GAME bone provider/cache. Реальный полный provider/resource chain, обычный GAME startup и полный активный SV тик требуют отдельных подтверждений. [Текущие границы](HANDOFF.md)

Полный campaign headless остаётся BLOCKED. Обычный campaign owner отклоняет dedicated, продолжение startup ожидает локального игрока, оригинальные PK3 отсутствуют в проверенных Desktop и Downloads. Доступные graph/pose probes сохраняют собственные условия приёмки. Независимая компонентная работа продолжается.

Итерация 0004 закрыта по ограниченной компонентной приёмке E0006. Исходники `src` и src-tree совпадают с принятой сборкой итерации 0003. Измерена исходная стоимость существующего компонента, ускорение новой production ревизии в этом этапе не устанавливалось. Provenance и 137 raw logs сохранены. [Manifest](evidence/iteration-0004/input-manifest.json) · [Журналы](evidence/iteration-0004/component-logs.json)

Публикуемый SHA определяется по Git после отправки собственной ветки. Для публикации доступен GitHub connector с `force:false` и `expected_sha`, проверкой идентичности дерева, fetch и soft sync.
