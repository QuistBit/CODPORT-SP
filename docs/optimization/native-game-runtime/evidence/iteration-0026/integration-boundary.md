# E0028 — production metadata integration boundary

Read-only source review NGR-0205 на parent `729cf76b2952e41f7abea04a35f13f4ee5983431`, accepted GAME src-tree `f0c1edaf5900c40a11e7094f2b9f03e78fa92554`. Production не изменялся, native jobs reviewer не запускал. Основание — [E0027 certificate audit](../iteration-0025/metadata-certificate-boundaries.md) и [его конечный эксперимент](../iteration-0025/final-audit.md); census/consumer map здесь не повторяются.

## Минимальный private API

Предлагается отдельный static best-effort helper, например:

```c
static int ActorXAnimAcceptLookStateMetadata(
    const C1GARecord *published, uint64_t previous);
```

Его результат означает только «certificate продвинут»; 0 сохраняет прежний stale import и **не** превращает успешный Look в отказ. Допустим и void API с тем же поведением. Существующий `ActorXAnimAcceptMetadata` и его Face callers остаются неизменными.

Разместить helper в [g_cod1_actor_xanim.inc](../../../../../src/game/gsc_host/g_cod1_actor_xanim.inc) сразу после существующего AcceptMetadata:168–172. [Generic host](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc) определяет C1GARecord, published actors, definitions/topology и operation до include XAnim:67, а Core идёт позже. Здесь уже известен C1ActorXAnim и доступны все нужные private globals. Новый shared header, экспорт, public request/reply, Look-host prototype или client/DObj interface не требуются.

Это post-fence current-state predicate, а не перенесённый E0027 descriptor. Он не хранит owner snapshot через Current, не выделяет память, не вызывает Acquire/engine/resource APIs и не создаёт новую private range. Все его локальные указатели живут только в уже закрытом callback-free interval. Существующая защита Look proposal/captured triple не меняется.

## Точный callsite и порядок

Единственный новый callsite — существующий `if(lookState)` commit arm Core, после successful final fence, mapped-MG comparisons, Face guard и ActorXAnimCommitCommand. Сохраняется порядок:

1. Actual Apply подготовил private Look64, full-tree validation и active resources прошли.
2. Последний Current завершился; lease/Actor/Entity/request/cancel/revision перепроверены в прежнем порядке.
3. Прежние post-fence guards завершились.
4. `memcpy(old->lookCells, stage.lookCells, 64)` и `++old->revision`.
5. Best-effort metadata helper получает `old` и Core `revision`, затем прежний `ok=1`.

`revision` захвачен **после callback1**, не до операции и не вычислен из нового record. Previous не передаётся как уже увеличенный `old->revision`. Callback1 revision bump может быть принят Core; новый helper обязан проверять тот previous, который Core реально защитил final fence.

Не размещать update в общем done, до final Current, перед fallible postchecks либо после выхода из Transaction/outer Look: controller/source/final fences могут иметь другие callbacks. Kind2 не создаёт node command, command owner должен оставаться NULL. Это source invariant нового callsite; при его нарушении допустимо пропустить metadata update, а не расширять его на sparse command commit без отдельного proof.

## Predicate без callback-spanning descriptor

Новый helper проверяет **актуальное** состояние после record increment. Рекомендуемый конечный набор guards:

| Граница | Проверка |
|---|---|
| Narrow authority | Вызывает только принятый `lookState` arm: frame0/YAW_LIMITS, existing native-on same-tick unmounted/non-detached record, без изменения nodes/notify/names |
| Published record | Non-NULL, used, actorIndex в пределах, `published == cod1GenericActors + index`; live nodes/notify/names и nameCount≤2078 |
| Revision relation | `previous != UINT64_MAX` **до** проверки `published->revision == previous+1` |
| Current owner | Native сейчас включён; importChecked, closureBaseValid и commandBaseValid истинны; identity nonzero и равен notify ownerIdentity; весь owner lease равен published lease |
| No skipped history | `owner.importedRevision == previous`, строгое равенство, не `<=` |
| Initialized tree | slots non-NULL, defs/topology — текущие immutable GAME instances, count2078 и global topology count2078 |
| Saturation | `owner.tree.revision != UINT64_MAX`; она не отождествляется с record revision |

Если guards проходят, helper вызывает существующий `ActorXAnimAcceptMetadata(published, previous)`. Меняется только importedRevision. Closure/command flags не устанавливаются в true; tree revision, serial, serverPoseRevision, row/registration generations, slots/edges и server/client clocks не переписываются.

Перепроверка ActorGoalLease через ещё один public вызов здесь не нужна: Core только что проверил полный lease, а до helper нет callback. Сравнение owner lease с уже защищённым published lease необходимо, потому что это привязка **sparse certificate**, а не повтор общей Actor admission.

Не нужен проход по2078 generations в runtime predicate. Их соответствие следует из настоящего current imported certificate, неизменности owned data в Look arm и отсутствия callbacks в commit interval; полный semantic oracle проверяет это отдельно. Иначе новая проверка воспроизвела бы стоимость устраняемого import. Инициализированное пустое дерево может иметь rowsNULL/live0 при существующих slots; безусловное требование rows non-NULL не является общим обязательным условием.

Record MAX−1→MAX допустим при обычной tree revision; следующий Look отказывает по прежнему Core gate. Tree MAX при успешном Look должен сохранить последующий Acquire отказ, поэтому certificate не продвигается. Serial/pose MAX не равны tree MAX: empty Apply не меняет эти counters. Cold, stale gap, отрицательные closure/command properties, mismatched identity/lease и любой отказ оставляют настоящий fallback, без нового healing.

## Где область шире E0027

E0027 захватывал owner **до** Look и требовал неизменности всего owner header после него. Новый helper берёт current certificate **после** последнего callback. Поэтому он может корректно продвинуть certificate там, где прежний эксперимент намеренно оставлял import:

- Current выполнил настоящий Acquire и установил current certificate ранее cold/stale owner.
- Current вызвал PublishAnimClocks: client clocks/tree revision изменились, но dense/server correspondence осталась действительной и tree не насыщена.
- Callback1 изменил revision, затем настоящий Acquire согласовал именно новый previous до того, как Core зафиксировал его.

Это новый domain, а не механический перенос E0027 path counters. Нельзя сохранить прежние forwarded/capture pins и объявить любое отличие ошибкой или, наоборот, нормализовать новый outcome. После Look→Acquire semantic state, consumer outputs и refusal должны совпасть с control. При callback publication, доведшей tree revision до MAX, новый predicate всё равно пропускает update.

Предварительно stale certificate без настоящего reconciliation не становится current из-за нескольких metadata calls. Если между capture старого мира и commit случился Retire/Reset/reuse, Core cancellation/lease/revision fence должен остановить путь до helper. Static адрес массива owner не заменяет logical lifetime. Raw private writes без revision/cancel остаются вне разрешённого writer contract.

## Что новый proof должен добавить

Proof-only overlay компилирует exact actual Core плюс новый private helper; production source в этом finite этапе не редактируется. Нужно доказать обратимость overlay и actual helper/Acquire/body provenance, а затем проверить:

- Warm ready0/ready1 и1/32 owners; несколько Look подряд без промежуточного Acquire; один последующий реальный node command и новый Look. Нельзя скрыть import в setup либо всегда вызывать Acquire перед helper.
- Исторический stale gap с numeric/registration изменениями, не только добавочный Look revision. Без callback Acquire forwarding запрещён; после настоящего reconciliation callback — допустим при остальных guards.
- Actual callback Acquire/Publish для cold/stale/current owner, включая изменение client half и tree MAX−1→MAX.
- Record MAX−1/MAX и tree MAX независимо и в смешанных состояниях, Current false1/2, callback revision changes, reset/retire/reuse/foreign owner.
- importChecked0 и closure/command00/01/10/11 как skip/fallback; pending/named notifications и реальные NamedActive/Pending/NotifyDrain before Acquire.
- Никакого metadata update на Look refusal; прежние record/triple/range guards и cleanup сохранены. Успех helper не должен обновлять row/pose generations или пропускать необходимую saturation failure.

Полный outer/source-broker/controller/pose orchestration E0027 не исполнял. Теперь certificate становится доступным раньше, **до выхода Core**, а не во внешней обёртке; это отдельный integration timing boundary. Actual-Core semantic proof должен сохранять прежние callbacks и returns, а full GAME build/integration проверка будущего production patch остаётся обязательной.

Замер E0027 включал внешний header capture/postvalidation и один Acquire на каждый Look. Он не измеряет новый production helper, реальную частоту consumers или полный тик. Для production принятия нужны отдельные actual-source regression/performance критерии; старое ускорение wrapper не является их заменой.

## Source verdict

Post-fence helper с двумя private аргументами позволяет обойти callback-spanning descriptor и не требует shared/client interface. Source design допустим для отдельного generated proof при сохранении приведённых guards и явном расширении domain относительно E0027. Это не готовый production patch и не разрешение безусловно принимать metadata либо менять старую Face policy.

## Review точного proposal и positive flags

Проверен новый proof-only [actor_look_core_metadata_proposal.inc](../../../../../tools/tests/actor_look_core_metadata_proposal.inc). Его predicate соответствует описанной области: проверяет actual published record, full lease/identity, previous→new revision, current imported certificate, обе true properties, ожидаемую topology и tree MAX. Затем вызывает существующий AcceptMetadata. Он не вызывает Acquire, callback или allocator и не меняет clocks/rows/generations. По review исправлен порядок guard: actorIndex bounds и published pointer отвергают чужой shallow header **до** чтения `notify->nameCount`. Core передаёт уже защищённый live record; standalone origin test также не должен читать освобождённый notify ради заведомо чужого header.

Для true flags проверены все существующие production callsites AcceptMetadata: только Face CommitMetadata:411–416 и native FrameCommit:469–497 в [Face frame](../../../../../src/game/gsc_host/g_cod1_actor_face_frame.inc). Первый меняет только frame/revision; его drain редактирует очередь принадлежащих frame packets, не generic pending. Второй применяет проверенные clocks и зеркалит nodes/flags. Native Begin/Step не создаёт generic pending: события складываются в отдельный packet. Retired row проходит pending==0 gate, затем синхронно теряет name/generation/pendingTick. Retained rows сохраняют token/registration/name pairing. Проверка changed clocks при Apply сохраняет истинность closure property.

Sparse command Publish/Project в XAnim синхронно обновляет row/flag/generation, удаляет names и pending при снятии token либо устанавливает named registration; при отказе projection восстанавливается. Их исходная eligibility требует true properties, а закрытый commit interval не допускает callback. Dense Generic, Face tree replacement и legacy ClockCommit увеличивают record revision без metadata acceptance: даже если изменённые данные перестали удовлетворять property, exact importedRevision==previous нового helper не проходит. NotifyDrain также не продвигает certificate после изменения generic pending/revision. Publish меняет client clocks и tree revision, не серверные clock/notify/name properties.

В этих просмотренных writers не найден legal переход из truthful current certificate в stale **true** closure/command при current importedRevision. False properties не «лечатся» новым helper. Это source induction для текущего набора sanctioned writers, а не проверка произвольной порчи private памяти или всех будущих writers. Новый helper лишь сохраняет уже истинные properties через Look64; early Named/Notify consumer не должен получать новый pending или другой name pairing. Runtime finite cases, фактическое размещение generated call и full orchestration остаются отдельными obligations.
