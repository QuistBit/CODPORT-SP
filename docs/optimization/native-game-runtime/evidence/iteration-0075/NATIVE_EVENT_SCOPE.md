# Контракт следующего native-shot изменения

Это проект server-private интерфейса по E0077, не реализованный API и не разрешение обходить существующие guards. Он нужен конкретному уже существующему R234 `TurretShotInvoke → G_Damage`, не гипотетическому magicbullet handler.

## Границы владения

Текущий VM `R232TurretLease` требует живой вызывающий Task. Session оборачивает его своей lease; GAME добавляет преобразование logical/physical clock. Эти current/context пары нельзя подменять одной проверкой busy. `endon` может законно отменить Task во время native damage/death, пока C-операция ещё обязана закончить свой подтверждённый tail.

Имеющийся R204 delete transaction уже разделяет Task container identity и срок native операции: сохраняет map certificate, Task pointer/serial, active scope и отдельно проверяет точную receiver allocation после отмены caller. Это подходящий исходный механизм. Сам R204 receipt не является разрешением на turret события.

## Минимальный интерфейс

| Участок | Что передаётся / проверяется |
|---|---|
| VM → Session | Собственная operation lease: Runtime identity/time-root/frame/clock, Task container+serial, copied map certificate, точный request SHOOT и неизменяемые private services |
| Session → GAME | Та же выделенная authority с проверкой Session/id/runtime/typed host/request; без повторного session_enter. Старые invoke signatures/конструкторы сохраняют прежний путь либо получают отдельную явную селекцию |
| GAME clock adapter | Сохраняет обе временные области и оригинальную current/context пару. Перевод now_ms не создаёт новой authority |
| TurretShot перед G_Damage | Открывает только реальный commit span, фиксирует ожидаемые victim/attacker refs. Центральный CombatCapture привязывает адрес ticket до чужих callbacks; вложенный G_Damage не может занять эту operation по совпадению слота |
| GAME damage/death hooks | Передают фактические committed take/order и copied refs через services данной операции. Не исходный weapon damage, не fake world/entity, не произвольное имя/поток |
| VM notification | Независимо проверяет map/operation и точные allocations, использует настоящий payload/end-on/ready-queue primitive без нового scheduler entry и без исполнения готовых потоков внутри callback |
| Возврат | Собственная endon-отмена caller допустима только внутри этой native операции. Не писать в уничтоженные frames/results. Ошибки владения, чужая отмена, неверный reply или reentry сохраняют refusal; committed C-эффекты не откатываются |

Первый production scope ограничен уже допущенным R234 одиночным victim; damage и death — реальные hooks этого G_Damage, а не произвольно воспроизводимый список. Payload projection сохраняет действующий combat контракт; новая числовая семантика требует отдельного обоснования. Мировой attacker, actor-hit domain и generic penetration этим интерфейсом не разрешаются.

Services должны иметь непродляемую identity/nonce, защиту изменения borrowed request/services, запрет рекурсивного emit и точную привязку к handler/operation phase. Независимая allocation validation после endon повторяет принцип R204; она не отключает проверку вызывающего Task для остальных операций. Late refusal/slot reuse/map retirement остаются terminal для старой операции, cleanup не затрагивает новый owner.

## Самостоятельная проверяемая часть

Следующий patch должен одновременно содержать private VM lease/services, защищённый Session/clock transport и действующий GAME producer/consumer вокруг R234 G_Damage. Не публиковать неиспользуемый helper как завершение этапа. Сохранять отдельный reviewable server interface diff; клиентский ABI не менять.

Компонентная приёмка: реальные VM control/stack, certified caller и карта, damage→death, endon caller между ними, отдельный surviving waiter, поздняя смена владельца/повторное создание слота, map reset, nested/unrelated producer и изменённые services, нулевой damage, уже committed effect при позднем отказе. Существующий public reentry и invalid-reply диагностический baseline должен сохраняться. Затем build затронутых GAME/VM/Session consumers. Адресная игра нужна для непокрытого настоящего hit/trigger поведения; full Training остаётся отдельной интеграционной приёмкой.
