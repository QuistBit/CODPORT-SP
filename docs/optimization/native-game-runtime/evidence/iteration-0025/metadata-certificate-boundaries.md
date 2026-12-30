# E0027 — metadata certificate после Look64-only commit

Source-only аудит NGR-0204 на parent `2bd1c3f3ede2678336942ecbb159e3c69820be59`, accepted GAME src-tree `f0c1edaf5900c40a11e7094f2b9f03e78fa92554`. Reviewer не меняет production, не запускает сборки, native children или CPU jobs. Здесь исследуется новая certificate boundary; [E0026 transfer proof](../iteration-0024/production-source-body-proof.json) не повторяется и не доказывает стоимость либо безопасность устранения import автоматически.

## Что подтверждает каждая revision

В [C1ActorXAnim](../../../../../src/game/gsc_host/g_cod1_actor_xanim.inc):5–10 `importedRevision` относится к `C1GARecord.revision`, а `importChecked` означает завершённый import. Identity и полный lease привязывают certificate к конкретному logical owner. `closureBaseValid` и `commandBaseValid` — отдельные свойства импортированного состояния, а не синонимы `importChecked`.

[Tree](../../../../../src/qcommon/cod1_xanim_instance.h):23–31 имеет независимые `revision`, `serial` и `serverPoseRevision`. Tree revision меняется при реальном sparse edit и при изменении client half в Publish; serial различает физические поколения rows; pose revision относится к видимой server pose. Ни одну из них нельзя присваивать из record revision или требовать равной ей. Look64-only commit не меняет sparse clock rows, topology, flags, registrations или pose и не должен увеличивать эти counters.

`ActorXAnimAcquire`:92–164 сначала проверяет native/record/notify/nodes/actorIndex и global topology count, затем published header equality. При identity/lease mismatch он retire/init owner. Только после этого quick return допускается при `importChecked && importedRevision == record.revision`. При stale certificate выполняется импорт всех2078 ordinals и пересчитываются closure/command properties. Успешный import устанавливает certificate, но не делает ранее несовместимый профиль совместимым произвольным флагом.

## Что в действительности делает AcceptMetadata

Существующий `ActorXAnimAcceptMetadata`:168–172 вычисляет owner по `r->lease.actorIndex`; при native-on, равном identity и `owner.importedRevision == previous` присваивает ему `r->revision`. Он **не** проверяет сам:

- NULL/published/used record, actorIndex bounds, notify lifetime и nonzero identity;
- `importChecked`, full lease, slots/topology или overflow policy tree;
- связь previous/new revision и неизменность numeric/notify/name data;
- closure/command свойства, row generations и отсутствие внешнего callback.

Это внутренний helper с caller obligations, а не функция самостоятельного восстановления certificate. В новых callsites нельзя выдавать его короткий predicate за полную проверку владения.

Нынешние callers находятся в [Face frame](../../../../../src/game/gsc_host/g_cod1_actor_face_frame.inc):411–416 и483–496. Metadata commit предварительно проходит ReadCurrent и closure, публикует frame/record revision, затем вызывает helper без callback между этими действиями. Sparse frame commit сначала применяет настоящий transaction и sidecars, затем публикует revision и принимает metadata. Эти два основания различны: одно сохраняет представление, другое уже выполнило реальное sparse edit. Добавлять Look call путём механического копирования строки из Face недостаточно.

## Когда новый Look commit сохраняет предыдущий certificate

Принятый [Look64 branch Core](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc):409–547 меняет Look cells и record revision; nodes/notify/names/owned triple остаются прежними. Если непосредственно перед этим sparse owner уже точно представлял **предыдущую** record revision, такое изменение не инвалидирует его clock projection. В обычном warm case следующий control Acquire создаёт пустой transaction: все rows совпадают, count0, C1XAnimApply ничего не публикует. После успешного control import owner metadata и tree bytes должны совпасть с вариантом безопасного certificate forwarding.

Нужные obligations для отдельного предложения:

1. Принят именно narrow `lookState`, без node command/sparse commit и без изменения clock/notify/name state. Это не разрешение на frame advance, STOP/NODES/TARGET, MG/detached, arbitrary metadata или старый dense replacement.
2. Используется актуальный published `old`, действительный actorIndex/полный lease и живой notify с nonzero ownerIdentity после последнего Core fence. Helper не получает private `stage` как будто это published owner.
3. Последний owner имеет `importChecked`, тот же nonzero identity и весь lease, `importedRevision == revision`, где `revision` — Core snapshot **после callback1**, до Look commit. Stale/unknown certificates не продвигаются через пропущенные revisions.
4. Tree и immutable topology принадлежат этому owner и остаются initialized. Для bounded proof разумно закрепить slots, defs/topology/count и структуру row ownership явно; caller не может полагаться на один совпавший integer при разорванном lifetime.
5. Сохраняется tree saturation refusal ниже. `tree.revision == UINT64_MAX` не считается допустимым empty-import hit.
6. После record increment выполнено `old->revision == revision + 1`; старый revision не MAX. Core уже запрещает переполнение. Новый record revision **может** быть MAX после прежнего MAX−1: это не равно насыщению независимого tree revision.
7. Между финальной проверкой certificate, Look commit и helper нет Current, engine/resource callback, Acquire, allocation или другого действия, способного сменить owner. Closure/command flags и row/pose generations не меняются helper'ом.

Это obligations для обоснованного callsite, а не требование удалить защиту из Acquire. Если какой-либо пункт не доказан, остаётся прежний stale certificate и обычный reconciliation. Пропущенный fast-forward не должен превращать успешный Look в отказ; его результат и последующая fallback policy сохраняются.

## Реальный overflow counterexample

[C1XAnimApply](../../../../../src/qcommon/cod1_xanim_instance.h):394–460 отказывает при `tree.revision == UINT64_MAX` **даже для count0**. Поэтому возможен следующий конечный counterexample:

| Состояние | Контроль E0026 | Blind AcceptMetadata |
|---|---|---|
| Owner current/importChecked, tree revision MAX; успешный Look-only record increment | Следующий Acquire не проходит quick return, Start создаёт empty tx, Apply отказывает MAX; Acquire возвращает NULL | Certificate становится новым record revision; Acquire проходит quick return и возвращает owner |

Такой forward меняет реальный refusal outcome, даже когда numeric rows одинаковы. Нельзя объявить его безусловно эквивалентным или назвать saturation только raw-write проблемой. Новый путь должен пропустить certificate update при MAX и сохранить control fallback/refusal. Иное правило для насыщенного readonly дерева потребовало бы самостоятельного изменения политики и приёмки.

Это obligation нового Look callsite, а не разрешение попутно ужесточить существующий helper для всех Face callers: у них уже действует отдельная metadata/sparse-commit policy. Глобальное изменение helper потребовало бы проверки и этих прежних границ.

При tree revision MAX−1 пустой import не увеличивает revision и может быть допустим. Publish во время callback может довести её до MAX — проверяется **актуальное** значение после callback. Сам по себе serverPoseRevision MAX либо serial MAX не вызывает отказ пустого Apply: changedPose/adds равны0. Нельзя путать эти cases с tree revision MAX; более узкий эксперимент может консервативно оставить fallback, но обязан назвать ограничение.

## Ранее stale и negative certificates

Если owner импортировал revision R, а live record уже R+K, `AcceptMetadata(live, previous)` не имеет права перепрыгнуть неизвестные numeric/notify changes. Условие — точное равенство previous, не `<=` и не равенство snapshot до callback1. Несколько последовательных Look-only calls не должны «вылечить» этот gap: без нового успешного Acquire certificate остаётся stale.

Retire очищает identity/importedRevision/importChecked/closure/command и lease, уничтожает tree. Fresh record получает новый nonzero [notify identity](../../../../../src/game/gsc_host/g_cod1_actor_generic_host.inc):237–249, monotonic counter не обнуляется map Reset, wrap запрещён. В разрешённом lifecycle совпадение старого identity с новым owner не допускается. Тем не менее будущая типизированная граница должна закреплять полный lease, а не только полагаться на глобальную уникальность integer. Unimported/failed-init/cold owner должен идти в настоящий Acquire, без fabricated warm state.

`closureBaseValid == 0` или `commandBaseValid == 0` не обязательно означает отсутствие завершённого import. Например, pending receipts или несогласованный registration/name profile могут дать отрицательное свойство при `importChecked == 1`. Их нельзя превращать в true только потому, что Look не изменил дерево. Для точной эквивалентности нужно также доказать, что контрольный повторный import пересчитает те же значения: предыдущий sparse commit мог сохранить консервативный false cache через существующий AcceptMetadata. Из одного importedRevision равенства это не следует. Первый finite эксперимент должен ограничиться both-valid owners и проверять negative-property cases как fallback, пока не доказана более широкая область. Это более узкий domain, а не полный контракт helper.

## Callback может изменить sparse owner без dense revision

[PublishAnimClocks](../../../../../src/game/gsc_host/g_cod1_actor_xanim.inc):176–189 не имеет generic busy gate. Он вызывает Acquire, затем [C1XAnimPublish](../../../../../src/qcommon/cod1_xanim_instance.h):341–369 копирует server clocks в client context и при изменении увеличивает tree revision. Record revision при этом не меняется. Такой легальный public путь может выполниться из Current и не нарушает dense writer contract E0025.

Поэтому нельзя переносить captured owner/tree revision из начала Look через callback и затем использовать его без проверки. Static адрес массива owner не гарантирует прежнее содержимое. После final fence нужно прочитать текущие identity/lease/import certificate и saturation state. Изменённый client half сам по себе не доказывает повреждение server/dense correspondence: консервативный proof может оставить fallback при любом изменении tree snapshot, но не должен объявлять client publication недопустимым writer.

Reset/Retire/reuse могут уничтожить slots/rows и создать новый logical owner. Старый tree pointer, importedRevision или одинаковый record slot не продлевают certificate. Все прежние cancellation/epoch/lease fences выполняются прежде любого post-callback notify/tree dereference; отрицательный Core outcome вообще не вызывает нового helper. Полная уже принятая lifetime защита Look proposal здесь сохраняется, а не реконструируется заново.

## Где размещать будущее принятие metadata

Точное безопасное место для production предложения — внутри существующего `if(lookState)` commit arm, **после** последнего Current/lease/revision fence, MG comparisons, Face guard и успешного ActorXAnimCommitCommand, непосредственно рядом с Look64 copy и `++old->revision`, до `ok=1` и выхода из Core. Передаётся `old` и захваченный Core `revision`, не stage.revision и не уже увеличенный old->revision как previous.

Текущий kind2 не создаёт command owner; это отдельный invariant, который proof должен закрепить. После повышения record revision следует применять только заранее обоснованный certificate predicate и существующий helper, не выполнять новый Acquire ради получения права fast-forward. Нельзя продвигать certificate до final Current или в общем done для отказов. Вызов после outer Look/Transaction может пересечь дополнительные controller/source/final fences; безопасность такого более позднего места отдельно не доказана. Proof-only experiment вне Core допустим в явно закрытом controlled seam с повторной lifetime проверкой, но не заменяет обоснование production callsite.

## Наблюдаемые последствия и конечные проверки

Это не только изменение счётчика imports. До первого Acquire forwarded certificate делает `ActorXAnimClosureView` и `ActorXAnimReadRevision` доступными раньше. [NamedActive/Pending/NotifyDrain](../../../../../src/game/gsc_host/g_cod1_actor_named_notify.inc):4–11/30–33/60–80, controller expected-tree ownership, Face/Locomotion closure и sampling могут выбрать sparse вместо dense path. NotifyDrain пропускает delivery при ненулевом ReadRevision: это допустимо только при прежнем настоящем closure certificate без pending receipts. Нельзя нормализовать такие branch differences, не сравнив смысл результата.

Новый finite proof должен отдельно проверить:

- Current valid owner: helper меняет только importedRevision; следующий Acquire возвращает того же owner без import; present rows/flags/registration generations, slots topology, tree counters, client clocks и pose остаются точными control values после Acquire.
- Cold, importChecked0/failed import, stale gap, неверные identity/lease/index/published record: никакого нового доверия; прежние reconciliation/refusal outcomes.
- Record MAX−1→MAX отдельно от tree MAX−1/MAX; serial/pose saturation без ложного отождествления counters.
- Callback1/2 revision изменения, callback Acquire/Publish, Retire/Reset/reuse/foreign owner и отказ: повторное владение после callback, отсутствие updates на неуспехе, корректный fallback.
- Closure/command flags00/01/10/11, pending/named sentinels, readonly sparse consumers и notify/drain outcomes; отрицательные свойства не повышаются.
- Current owner уже был stale до Look, многократные metadata calls и последующий настоящий node command: skipped updates не маскируют более раннюю numeric mutation.

Сравниваются все semantic owned rows и sidecars; неинициализированные capacity tails не становятся oracle. Нужно сохранить точный return/отказ Acquire и consumer outputs, а не только hash Look64. Frequency/cost последующих consumers и изолированное CPU измерение требуют отдельных actual measurements; E0026 post-loop reconciliation сам по себе не задаёт частоту реального gameplay.

## Source verdict

Существующий helper применим к Look64-only publication **условно**, если caller доказывает перечисленные ownership/current-certificate/no-clock-change/no-callback и saturation conditions. Безусловное добавление строки после revision increment не принято: tree MAX даёт конкретное различие, stale certificate нельзя исцелять, а derived consumers получают более раннюю sparse authority. Этот документ разрешает подготовку bounded proof, не production patch, performance claim, изменение shared/client ABI или игровую приёмку.
