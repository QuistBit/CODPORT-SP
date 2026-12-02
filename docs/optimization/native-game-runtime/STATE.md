# Состояние автономной работы GAME

| Поле | Состояние на 2 декабря 2026 года |
|---|---|
| Рабочая копия | `C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime` |
| Рабочая ветка | `optimization/native-game-runtime` |
| Исходная ветка | `architecture/native-actor-runtime` |
| Base SHA | `be32540c857f6b099eade25f843065263eb19c6b` |
| Последний принятый коммит до итерации | `7e5fa254e92968ddcc2039cd4b213be454cddb7d` |
| Итерация | `0007` |
| Этап | P1/P3/P6, StorageProtected/ControllerPrivate baseline |
| Текущая подзадача | Итерация 0007 закрыта, E0009 PASS, NGR-0104 остаётся IN_PROGRESS |
| Проверки текущего опыта | 195 cases/quiet/ASan PASS, 12 suites/52 центральных процесса, baseline 32 процесса PASS |
| Производственное состояние | Принятая версия `7e5fa25`, src-tree `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4` |
| Автоматизация | `codport-sp-game`, активна каждые 30 минут в этом чате |

Актуальная вершина определяется Git. Поле последнего принятого коммита относится к состоянию до текущей итерации. Запуск продолжает работу под процессным mutex по [регламенту](AUTOMATION.md).

**Текущая работа**

E0009 завершил baseline фактического `G_Cod1EntityStorageProtected` wrapper, `ActorControllerPrivate` и `ActorGenericNamesPrivate` с полной ёмкостью 2078 и реальными GAME types. Прочие nested storage leaves, включая AnimationPrivate, задаются контролируемыми fixtures. Полные storage/resource chain и GAME сохраняют отдельные границы. [Карта](evidence/iteration-0007/controller-storage-boundaries.md)

E0007 сохраняет решение REJECTED и восстановленный production. Повтор подхода требует новых значимых доказательств. История и выборки доступны в [решении](evidence/iteration-0005/decision.json) и [журнале опытов](EXPERIMENTS.md).

Следующий точный scope в NGR-0104 — actual `TurretStoragePrivate → GenericPrivate → clip/resource ranges` с packed/split banks и empty/occupied owners. Включить соответствующие production predicates и типы, сохранить прочие leaves явно контролируемыми, проверить ranges и затем получить counted/quiet baseline расширенной границы. Полная private chain остаётся отдельной задачей.

Канонические четыре раунда по 195 cases, quiet и MSVC x86 ASan прошли. С существующей regression получены 12 suites и 52 центральных функциональных процесса. [Компонент](evidence/iteration-0007/storage-components.json) · [Quiet/ASan](evidence/iteration-0007/standalone-checks.json)

32 baseline-процесса выполнили 1024000000 запросов классификации адреса, восемь повторов controller/wrapper в empty/occupied states по 32000000 queries. Медианы CPU нс/query для empty controller/wrapper — 24,90234375/79,58984375, occupied — 38,330078125/87,890625. Это baseline одной реализации, адресные range checks не означают чтение payload. [Выборки](evidence/iteration-0007/baseline.json) · [Счётчики](evidence/iteration-0007/counts.json)

Предыдущая итерация 0006 приняла конечный FACE Current/Fence baseline E0008 с 168 cases, quiet/ASan, 11 suites и 32 baseline-процессами. Его scope и результаты сохраняются отдельно. [Компонент](evidence/iteration-0006/face-components.json) · [Baseline](evidence/iteration-0006/baseline.json) · [Карта границ](evidence/iteration-0006/face-owner-boundaries.md)

Предыдущая итерация 0005 сохранила расширенные 384 cases, quiet/ASan, gated paired tool и отклонённый E0007. Её функциональные процессы, 96 performance-процессов и 48384000 queries документированы отдельно. [Проверки предыдущего этапа](evidence/iteration-0005/components-candidate.json) · [Quiet/ASan](evidence/iteration-0005/standalone-checks.json) · [Парные данные](evidence/iteration-0005/paired.json)

**Принятые результаты и сборка**

Итерация 0002 приняла float query replay и regression/measurement-инфраструктуру, E0003 отклонён. Итерация 0003 приняла GETEYE matrix translation E0005 по компонентным критериям и полной сборке. Подробная история, исходные выборки и ограничения находятся в [журнале опытов](EXPERIMENTS.md), [BENCHMARKS.md](BENCHMARKS.md) и evidence [0002](evidence/iteration-0002/input-manifest.json) и [0003](evidence/iteration-0003/input-manifest.json).

Полная MSVC x86 сборка `WolfSP.exe`, `qagamex86.dll`, `cgamex86.dll`, `uix86.dll` итерации 0003 имеет статус PASS. Её src-tree — `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4`. Локальный архив `CODPORT-SP-native-game-runtime-32f213b-windows-x86.zip` создан в outputs этого чата, SHA-256 `ec8d2b0801f0e1aaca1444e6b317c0d1d576d45b8fd21337986bb66220d96cec`. Актуальность новой полной сборки определяется производственным diff текущей итерации. [Манифест четырёх модулей](evidence/iteration-0003/build-manifest.json) · [Передача сборки](HANDOFF.md)

**Границы и блокеры**

E0004 проверял реальные GETEYE adapters при явно отмеченных matrix/resource/clock/VM fixtures. E0006 расширяет baseline на конкретный GAME bone provider/cache. Реальный полный provider/resource chain, обычный GAME startup и полный активный SV тик требуют отдельных подтверждений. [Текущие границы](HANDOFF.md)

Полный campaign headless остаётся BLOCKED. Обычный campaign owner отклоняет dedicated, продолжение startup ожидает локального игрока, оригинальные PK3 отсутствуют в проверенных Desktop и Downloads. Доступные graph/pose probes сохраняют собственные условия приёмки. Независимая компонентная работа продолжается.

Итерация 0006 опубликована в `7e5fa254e92968ddcc2039cd4b213be454cddb7d`. Итерация 0007 закрыта ограниченной baseline-приёмкой E0009. Production diff пустой, src-tree соответствует сборке и архиву итерации 0003. Manifest содержит восемь dependency records и 12 binary entries, сохранены 105 raw logs. [Manifest](evidence/iteration-0007/input-manifest.json) · [Журналы](evidence/iteration-0007/component-logs.json)

Публикуемый SHA определяется по Git после отправки собственной ветки. Для публикации доступен GitHub connector с `force:false` и `expected_sha`, проверкой идентичности дерева, fetch и soft sync.
