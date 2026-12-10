# Допуск анимационных команд по фазам игрового тика

Область расширена по явному указанию пользователя10декабря2026. Общая задача — восстановить оригинальную архитектуру допуска, исполнения и публикации команд в разных фазах. `runanim`/FLAGGED_ALL164 — конкретный регрессионный пример. Исправление одного ordinal, notify имени, метода либо миссии не является критерием завершения.

Статус: **IN_PROGRESS**. Ниже — проверенная начальная карта действующего source и существующих original proofs, а не утверждение о полной поведенческой эквивалентности. Production source7faeac251c455ab6a355a09a85a455e76145f20a на момент карты; published parent0b188be6343b6124027c5d7ebfc0e4a184d32638. Изменение регламента не увеличивает technical/cadence counters и не требует повторной сборки/игры.

## Раздельные основания допуска

1. **Глобальная фаза и право вызвать host.** Session identity, текущая/продвигаемая корзина VM, открытый GAME frame, поколение продолжения и монотонное время. Обычный вызов host из busy VM и рекурсивный вход в уже занятую animation transaction — разные случаи. Проверку одного нельзя использовать как разрешение другого.
2. **Состояние конкретного владельца дерева.** Allocation/map epoch, runtime/catalog/resources, revision, старое/текущее время строки, подготовка кадра, partial cursor, открытый/завершённый frame, queued/delivered notifications, выбранный ordinary/scripted/face/Look/MG provider. Глобальная стадия сама по себе не доказывает одинаковую готовность всех актёров.
3. **Семантика операции и область записи.** Параметры, веса/переходы, намеренный restart фаз, stop/root/ancestor изменения, named registration/cursor/cancellation, чтение текущей позы. Запрет скрытого elapsed-time advance не запрещает изменения фазы, прямо предписанные оригинальной restart-командой. Равенство всей старой строки не является универсальной семантикой всех команд.

## Начальная матрица фаз

| Фаза/граница | Сохранённое оригинальное основание | Действующий путь порта | Что необходимо квалифицировать |
|---|---|---|---|
| До нового кадра, повтор того же physical time | GAME frame открывается один раз, previous/current время различаются | C1NativeThreadFrameDecision и generation/Session проверка в native frame | Начальная команда/повторный вызов не должны создавать второй шаг или заимствовать полномочие нового кадра |
| Стадия1: trigger waves и current VM до анимаций | GAME1F24F/268/2BE, original source audit | NATIVE_TRIGGERS; G_Cod1GscActorReadPhase разрешает receipt именно здесь; ActorPhaseCommandBegin проверяет закрытую предыдущую строку | Полный command contract на предыдущем committed owner, включая named/untagged, actual provider selectors и ресурсные владения |
| Стадия2: подготовка отдельных деревьев | GAME1F31E.., syscall123 | G_Cod1ActorFaceFrameBegin и профильные BEGIN producers; current transaction требует coherent row/face owner | Подготовка строк по очереди: уже подготовленный и ещё не подготовленный актёр в одном глобальном frame; семантика команд и чтений к каждому |
| Стадия3: partial clock step/notetrack | GAME1F3xx..F459, syscall122; VM между шагами, повтор того же слота | FaceFrameStep/Drain, partial cursors, runtime frame owners | Команда после уже потреблённой ноты и до следующего шага; отмена/замена pending по оригинальному контракту; отсутствие повторной доставки |
| Возобновление после budget yield | Стадия/индекс сохраняют тот же либо следующий слот по месту выхода | nativeStage,coursePaused,face frame/notes/frame generation | Receipt предыдущего вызова не переживает смену владельца; committed command не повторяется после resume |
| Стадии4–5: дальнейшая VM и общая работа | GAME1F47B, current/exclusive scheduling | NATIVE_CURRENT/NATIVE_EXCLUSIVE и POST | Допуск на уже продвинутом дереве; mixed row readiness, commands issued by awakened scripts; отсутствие повторного tree advance |
| Стадия6: AI/think/parent-first entity work | GAME1F753..F7C9 и entity frame guard | actor controller/Look publication и общий entity loop | Реальные синхронные script/native callbacks; привязка command state к конкретному владельцу/фазе, а не исключению для Training |
| Завершение/публикация и следующий тик | GAMEstage7, отдельная публикация после догоняющих тиков | frame completion/actor pose publication/SV publication | Какие изменения уже видимы потребителям, какой контекст ещё жив; без изменения клиентского кадрового цикла/общего ABI |
| Удаление/reuse/map restart/reentry | Original handlers могут менять дерево и удалять владельца между шагами | lease/revision/current/resource/final publication fences | Атомарный отказ старой операции, корректная retirement/cancellation, отсутствие эффектов в новом allocation |

Original stage map переиспользован из [ACTOR_ARCHITECTURE_AUDIT](../ACTOR_ARCHITECTURE_AUDIT.md). Для неизвестного допуска конкретной операции нужны её реальные wrapper/kernel/notify proofs; таблица стадий одна этого не доказывает.

## Начальная карта production gates

| Граница | Наблюдаемый source contract | Ограничение вывода |
|---|---|---|
| G_Cod1GscActorReadPhase, native frame | Только NATIVE_TRIGGERS, открытый current R237 frame, busy RUNNING Session, Session/logical/physical/generation совпадают | Receipt чтения переиспользуется командным lease; это не универсальное разрешение всех фаз или вложенных операций |
| ActorPhaseCommandCurrent | Предыдущий committed tick, закрытый/unpoisoned face owner без queued notes, generation/resource/header identity; scripted cadence отдельно | Допуск раннего command-only stage; нельзя механически расширить его на уже открытый partial frame |
| ActorGenericCore: direct/same-tick | Direct sparse transaction только при tick==now и действительном provider/closure; fallback deep clone сохраняет полные owner/final fences | Совпадение времени не заменяет ресурсное/notify полномочие |
| ActorGenericCore: previous-tick | Look state-only; explicit command stage с ActorPhaseCommand lease; затем selected-clock guard494 | Named phase classifier сейчас ограничен RESTART/KNOB; это реализация порта, не доказанный полный original перечень |
| ActorFaceFrameCanMutateProposal | Проверяет ресурсы, mount exclusion, poisoned/count/tick/runtime/catalog/identity/lease и scripted closure | Не требует closed frame во всех same-tick случаях; нельзя заменить его универсальным запретом open либо универсальным допуском при count0 |
| FaceFrameDrain | Принятая note receipt потребляется сразу; packet/current/owner fence; invalid callback может poison только старого владельца | Глобальное сохранение/очистка всех notify не заменяет точную семантику command cancellation |
| Generic currentFence | Проверка phase до и после внешнего current callback, immutable request/owner snapshots, actor/entity/revision; staged publish | Guard494 относится к выбору пути до этого fence; его удаление не восстанавливает недостающие права команд |
| Scripted/Generic/locomotion/face selectors | Разные mutator function pointers/resource domains, специализация может перехватить один и тот же ordinal | Тест одного pure helper либо искусственный Generic fallback не доказывает фактическую production dispatch цепочку |

Источники: [native frame](../../../src/game/gsc_host/g_cod1_native_thread_frame.inc), [phase lease](../../../src/game/gsc_host/g_cod1_actor_phase_command.inc), [classifiers](../../../src/game/gsc_host/g_cod1_actor_phase_command.h), [Generic transaction](../../../src/game/gsc_host/g_cod1_actor_generic_host.inc), [frame/notes](../../../src/game/gsc_host/g_cod1_actor_face_frame.inc), [pose read](../../../src/game/gsc_host/g_cod1_actor_pose_read.inc).

## Охват семейств

Проверять CLEAR/SET/KNOB/KNOB_ALL/restart и все FLAGGED варианты; не только команды с notify runanim. Добавить фактические Scripted/locomotion/general/face/eye/Look consumers, изменение параметров и узлов, повторное назначение/остановку цели, mounted/detached MG и общий current-pose/query контракт. Отдельно установить, какая часть каждого setter действительно меняет веса/phase/скорость/cursor/ancestors и какая часть требует обращения к ресурсам/внешнему коду.

Для каждого семейства фиксировать actual VM descriptor→Session/provider→mutator/kernel, требуемые ресурсы, допустимую фазу/состояние строки, reads/writes, notify/cancellation owner и исходное доказательство. Использовать covered/fixed/BLOCKED/UNVERIFIED; registered descriptor или текущее return0 не означают оригинальный допуск/запрет. Пересекающиеся команды могут иметь полноценную оригинальную семантику: текущий disjoint-only допуск не объявлять окончательным original contract. До квалификации необходимые guards сохраняются.

## Проверки и результат следующей части

Первый рабочий срез: сопоставить общие gates с фактическими семействами и сохранёнными оригинальными command/clock/notify proofs; использовать user logical7000 failure как обязательный исходный контроль. Далее реализовать достаточное общее правило через проверенные phase/row/operation права, если доказательства позволяют. Не ограничиваться добавлением FLAGGED_ALL в перечисление и не переставлять VM после актёров ради допуска.

Компоненты должны исполнять реальные dispatch/transaction/kernel пути с реальными ресурсными witnesses. Покрывать смысловые границы: ранняя команда, same-tick, mixed ready actors, partial/notetrack resume, before/after callback invalidation, notification replacement/cancellation, deletion/reuse/map reset и атомарный отказ. Не создавать формальный полный декартов набор ради количества. Сохранять существующие удачные suites, расширять только по изменённым зависимостям. После production change — GAME compile и релевантные plain/ASan/ABI проверки; после совместимых изменений — одна batch игровая приёмка. Полное Training по действующей политике.

Повторно использовать E0094 ранний state-only Look, E0185 actual Scripted route, E0292–E0296 связанные mutation proofs и E0298 user diagnostic. Их ограниченные domains не превращать в доказательство всех фаз. Не повторять неизменные VPS420s/RDP/menu или успешные suites. Original GSC,50мс/20Гц,Pathfinder,client camera/render и frozen proposals сохраняются.
