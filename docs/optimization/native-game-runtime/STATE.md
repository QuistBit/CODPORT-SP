# Состояние автономной работы GAME

| Поле | Состояние на 2 декабря 2026 года |
|---|---|
| Рабочая копия | `C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime` |
| Рабочая ветка | `optimization/native-game-runtime` |
| Исходная ветка | `architecture/native-actor-runtime` |
| Base SHA | `be32540c857f6b099eade25f843065263eb19c6b` |
| Последний принятый коммит до итерации | `de60127dcb7c1b229ff76b33a89dcdac0678175c` |
| Итерация | `0005` |
| Этап | P1/P3/P6, warm ready-target plan |
| Текущая подзадача | Итерация 0005 закрыта, E0007 REJECTED, NGR-0104 остаётся IN_PROGRESS |
| Проверки текущего опыта | 384 cases/quiet/ASan PASS, 96 paired-процессов PASS, критерии приёмки не выполнены |
| Производственное состояние | Production восстановлен к принятому HEAD, E0007 исключён, src-tree `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4` |
| Автоматизация | `codport-sp-game`, активна каждые 30 минут в этом чате |

Актуальная вершина определяется Git. Поле последнего принятого коммита относится к состоянию до текущей итерации. Запуск продолжает работу под процессным mutex по [регламенту](AUTOMATION.md).

**Текущая работа**

Создан `actor_bone_provider_test.c` с runner для фактического разреженного GAME bone provider/cache. Его граница охватывает реальные GAME lease/layout structs, `ActorServerBonesFor`, `ActorGroupTagBank/QueryBones`, production bank/nodes/sample/sparse build и world math. Используются синтетические DObj с 55 костями и 84 typed clips. Внешние resource FS, clock selection, provider fences и reentry в текущем компоненте не исполняются. [Карта границ](evidence/iteration-0004/provider-boundaries.md) · [Проверки](evidence/iteration-0004/provider-components.json)

E0007 отклонён по объявленным до измерений критериям. Совокупная warm-медиана CPU −2,621336996%, победы/равенства/проигрыши 14/2/8 при требовании минимум 16 побед. Unmounted cold +5,55555556% превысил порог +3%, наблюдение соответствует одному кванту CPU counter и не подтверждает достоверную регрессию. Собственное production изменение восстановлено, patch и выборки сохранены. Повтор подхода требует новых значимых доказательств. [Решение](evidence/iteration-0005/decision.json) · [Опыт E0007](EXPERIMENTS.md)

Следующий точный шаг — существующий NGR-0104, производственный `ActorFaceTagCurrent/QueryBones` owner-boundary replay с прежними внешними FS/current fences. Использовать текущую карту и архив ownership 0,844 мс внутри geteye на выборочном инструментированном тике. Отдельно воспроизвести захват ресурсов, проверки до/после внешних входов, смену owner/generation и reentry, сохранив численные результаты и исходные отказы. Новый опыт формулируется по этой границе после E0007.

Контроль прошёл четыре центральных раунда нового fixture по 384 cases, кандидат — десять suites по четыре раунда. Всего 48 центральных функциональных процессов, отдельно quiet control/candidate и candidate ASan прошли по 384 cases с retained allocations 0. Полный 55-bone numeric oracle проверен функционально, временные пары проверяют workload receipts и translation checksum. 96 performance-процессов завершили 48384000 queries. Расширенный fixture и gated paired tool приняты как инфраструктура. [Контроль](evidence/iteration-0005/components-control.json) · [Кандидат](evidence/iteration-0005/components-candidate.json) · [Quiet/ASan](evidence/iteration-0005/standalone-checks.json) · [Парные данные](evidence/iteration-0005/paired.json)

**Принятые результаты и сборка**

Итерация 0002 приняла float query replay и regression/measurement-инфраструктуру, E0003 отклонён. Итерация 0003 приняла GETEYE matrix translation E0005 по компонентным критериям и полной сборке. Подробная история, исходные выборки и ограничения находятся в [журнале опытов](EXPERIMENTS.md), [BENCHMARKS.md](BENCHMARKS.md) и evidence [0002](evidence/iteration-0002/input-manifest.json) и [0003](evidence/iteration-0003/input-manifest.json).

Полная MSVC x86 сборка `WolfSP.exe`, `qagamex86.dll`, `cgamex86.dll`, `uix86.dll` итерации 0003 имеет статус PASS. Её src-tree — `71dd23a5739b0fa92ab70769e419c9c3cc7c20d4`. Локальный архив `CODPORT-SP-native-game-runtime-32f213b-windows-x86.zip` создан в outputs этого чата, SHA-256 `ec8d2b0801f0e1aaca1444e6b317c0d1d576d45b8fd21337986bb66220d96cec`. Актуальность новой полной сборки определяется производственным diff текущей итерации. [Манифест четырёх модулей](evidence/iteration-0003/build-manifest.json) · [Передача сборки](HANDOFF.md)

**Границы и блокеры**

E0004 проверял реальные GETEYE adapters при явно отмеченных matrix/resource/clock/VM fixtures. E0006 расширяет baseline на конкретный GAME bone provider/cache. Реальный полный provider/resource chain, обычный GAME startup и полный активный SV тик требуют отдельных подтверждений. [Текущие границы](HANDOFF.md)

Полный campaign headless остаётся BLOCKED. Обычный campaign owner отклоняет dedicated, продолжение startup ожидает локального игрока, оригинальные PK3 отсутствуют в проверенных Desktop и Downloads. Доступные graph/pose probes сохраняют собственные условия приёмки. Независимая компонентная работа продолжается.

Итерация 0004 опубликована в `de60127dcb7c1b229ff76b33a89dcdac0678175c`. Итерация 0005 закрыта с REJECTED production кандидатом и принятием расширенных guard/FP проверок и gated measurement tool. Production diff пустой, девять source hashes контрольного manifest совпадают с текущими файлами. Src-tree соответствует принятой сборке итерации 0003. Manifest сохраняет compile-time production hashes, восемь dependency records, 11 suite binary entries и 179 raw logs. [Восстановление](evidence/iteration-0005/restored-state.json) · [Manifest](evidence/iteration-0005/input-manifest.json) · [Журналы](evidence/iteration-0005/component-logs.json)

Публикуемый SHA определяется по Git после отправки собственной ветки. Для публикации доступен GitHub connector с `force:false` и `expected_sha`, проверкой идентичности дерева, fetch и soft sync.
