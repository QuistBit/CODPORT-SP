# Состояние автономной работы GAME

| Поле | Состояние на 2 декабря 2026 года |
|---|---|
| Рабочая копия | `C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime` |
| Рабочая ветка | `optimization/native-game-runtime` |
| Исходная ветка | `architecture/native-actor-runtime` |
| Base SHA | `be32540c857f6b099eade25f843065263eb19c6b` |
| Последний принятый коммит до итерации | `f8bd0f5dad02f1305eebc2e66f09c96a1e8b653e` |
| Итерация | `0006` |
| Этап | P1/P3/P6, FACE Current/Fence ownership baseline |
| Текущая подзадача | Итерация 0006 закрыта, E0008 PASS, NGR-0104 остаётся IN_PROGRESS |
| Проверки текущего опыта | 168 cases/quiet/ASan PASS, 11 suites/48 центральных процессов, baseline 32 процесса PASS |
| Производственное состояние | Принятая версия `f8bd0f5`, src-tree `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4` |
| Автоматизация | `codport-sp-game`, активна каждые 30 минут в этом чате |

Актуальная вершина определяется Git. Поле последнего принятого коммита относится к состоянию до текущей итерации. Запуск продолжает работу под процессным mutex по [регламенту](AUTOMATION.md).

**Текущая работа**

E0008 завершил конечный FACE ownership baseline на фактических `ActorFaceTagCurrent`, `ActorFaceTagFence`, `ActorGenericReadOwnerCurrent`, GoalBuffers/Lease и реальных GAME types. Resource readiness, clock selector и внешние current services задаются управляемыми fixture preconditions. Производственный ActorFaceTagPrivate включён через узкий ENGINE storage leaf, остальные private subtrees контролируются fixtures. Полные FS/resources, GSC VM и matrix-provider chain сохраняют отдельные границы. [Карта](evidence/iteration-0006/face-owner-boundaries.md)

E0007 отклонён по объявленным до измерений критериям. Совокупная warm-медиана CPU −2,621336996%, победы/равенства/проигрыши 14/2/8 при требовании минимум 16 побед. Unmounted cold +5,55555556% превысил порог +3%, наблюдение соответствует одному кванту CPU counter и не подтверждает достоверную регрессию. Собственное production изменение восстановлено, patch и выборки сохранены. Повтор подхода требует новых значимых доказательств. [Решение](evidence/iteration-0005/decision.json) · [Опыт E0007](EXPERIMENTS.md)

Следующий точный шаг в NGR-0104 — расширить конечный storage scope фактическим `G_Cod1EntityStorageProtected` wrapper и `ActorControllerPrivate` с полной fixed-capacity/NamesPrivate обработкой. Остальные nested Turret/Generic/resource range leaves сохранить явно контролируемыми. Получить функциональные проверки, counters и baseline этой новой границы с прежними внешними FS/current fences. Следующий production кандидат зависит от покрытия и измеренной стоимости.

Четыре раунда по 168 cases, quiet и MSVC x86 ASan прошли с retained allocations 0. 34 post-callback mutations выполнены после первого успешного Current и подтвердили Fence 0 при одном callback. С прежними компонентами получены 11 suites и 48 центральных функциональных процессов. [Компонент](evidence/iteration-0006/face-components.json) · [Quiet/ASan](evidence/iteration-0006/standalone-checks.json)

Baseline завершил 32 процесса по 500000 queries, восемь повторов current/fence при 1/32 actors, всего 16000000 queries. Медианы CPU мкс/query составили 1,109375/2,234375 для 1 actor и 1,6875/2,8125 для 32 actors. Это исходная серия одной принятой реализации с контролируемыми preconditions. [Baseline](evidence/iteration-0006/baseline.json) · [Счётчики](evidence/iteration-0006/counts.json)

Предыдущая итерация 0005 сохранила расширенные 384 cases, quiet/ASan, gated paired tool и отклонённый E0007. Её функциональные процессы, 96 performance-процессов и 48384000 queries документированы отдельно. [Проверки предыдущего этапа](evidence/iteration-0005/components-candidate.json) · [Quiet/ASan](evidence/iteration-0005/standalone-checks.json) · [Парные данные](evidence/iteration-0005/paired.json)

**Принятые результаты и сборка**

Итерация 0002 приняла float query replay и regression/measurement-инфраструктуру, E0003 отклонён. Итерация 0003 приняла GETEYE matrix translation E0005 по компонентным критериям и полной сборке. Подробная история, исходные выборки и ограничения находятся в [журнале опытов](EXPERIMENTS.md), [BENCHMARKS.md](BENCHMARKS.md) и evidence [0002](evidence/iteration-0002/input-manifest.json) и [0003](evidence/iteration-0003/input-manifest.json).

Полная MSVC x86 сборка `WolfSP.exe`, `qagamex86.dll`, `cgamex86.dll`, `uix86.dll` итерации 0003 имеет статус PASS. Её src-tree — `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4`. Локальный архив `CODPORT-SP-native-game-runtime-32f213b-windows-x86.zip` создан в outputs этого чата, SHA-256 `ec8d2b0801f0e1aaca1444e6b317c0d1d576d45b8fd21337986bb66220d96cec`. Актуальность новой полной сборки определяется производственным diff текущей итерации. [Манифест четырёх модулей](evidence/iteration-0003/build-manifest.json) · [Передача сборки](HANDOFF.md)

**Границы и блокеры**

E0004 проверял реальные GETEYE adapters при явно отмеченных matrix/resource/clock/VM fixtures. E0006 расширяет baseline на конкретный GAME bone provider/cache. Реальный полный provider/resource chain, обычный GAME startup и полный активный SV тик требуют отдельных подтверждений. [Текущие границы](HANDOFF.md)

Полный campaign headless остаётся BLOCKED. Обычный campaign owner отклоняет dedicated, продолжение startup ожидает локального игрока, оригинальные PK3 отсутствуют в проверенных Desktop и Downloads. Доступные graph/pose probes сохраняют собственные условия приёмки. Независимая компонентная работа продолжается.

Итерация 0005 опубликована в `f8bd0f5dad02f1305eebc2e66f09c96a1e8b653e`. Итерация 0006 закрыта ограниченной baseline-приёмкой E0008. Production diff пустой, src-tree и существующая полная сборка сохраняют соответствие. Manifest содержит семь dependency records, 11 suite binary entries и timing binary linkage, сохранены 100 raw logs. E0007 остаётся REJECTED. [Manifest](evidence/iteration-0006/input-manifest.json) · [Журналы](evidence/iteration-0006/component-logs.json)

Публикуемый SHA определяется по Git после отправки собственной ветки. Для публикации доступен GitHub connector с `force:false` и `expected_sha`, проверкой идентичности дерева, fetch и soft sync.
