# E0308 / итерация0306 — отдельный патч происхождения spatial request

Подготовлен [неприменённый патч](query_provenance.patch) private VM/Session interface. Он подтверждает конкретный активный spatial dispatch и **не выдаёт GAME право читать или менять AnimTree**. Active src `3ceeb3d9e35de33e46a14e4a81128693cc2e243b`, tools `15230c4472c9f8482d45d826e29322dd9438b0cb`, исходный commit `27585f40da13dcea5f2275713eeca615cc8d5786` неизменны. Предыдущий E0307 успешно опубликован в рабочую ветку после восстановления update_ref; повторная сборка/проверка E0307 не выполнялась.

VM создаёт stack-local dispatch после проверки аргументов/получателя. Receipt связывает monotonic dispatch, runtime identity, Task serial и точный исходный request; pure APIs дополнительно требуют реальный callback/context. Обёртка current запрещает подтверждение во время foreign certificate callbacks. При возврате host active dispatch сразу снимается. Session принимает receipt до передачи своей копии запроса и перепроверяет перед публикацией успешного результата. Старый request/result/host ABI не меняется; новый header — отдельный private port interface, не реконструированный retail-layout.

Изменения предложения: `gsc_fixture.c` (private Runtime/storage guard), `gsc_vm_spatial_natives.inc` (issuer/current/receipt), `gsc_session.c` (adoption/final fence), новый `gsc_spatial_borrow.h`. Патч проходит git apply --check на принятом HEAD. [Generator](proposal_sources.py) фиксирует точный текст, [review](SOURCE_REVIEW.json) — границы. В production checkout патч не применён.

По16 диагностических групп в plain и ASan:4 контроля без notify,4 явных отказа backend,4 успешные передачи авторского finite vector через настоящий Session final fence и4 отказа после возврата host при изменении поколения controlled certificate. Это одни и те же16 сочетаний executor/adapter/scenario, повторённые под ASan. Авторский вектор (123,456,789) проверяет только транспорт VM/Session, не GAME eye/pose. После поздней смены сертификата настоящий VM entity_task_retire отменяет выполнение; реальная GAME allocation deletion/reuse не заявляется. В каждой из12 реальных issued query/config подтверждены receipt/current для оригинального VM request и отказ для равной Session-копии, неверного размера/callback/context, изменённого dispatch, private-output alias, вложенного certificate callback и истёкшего receipt после api.run_current. Output sentinel сохраняется при отказах. [Plain](plain-receipt.json), [ASan](asan-receipt.json), [validation](COMPONENT_VALIDATION.json).

Настоящие VM/Session definitions с предложением компилируются вместе,322 локальных compiler dependencies сверены с baseline либо exact proposal. Existing controlled MAIN/map/certificate/time-root/Session init и authored animation service наследуются от E0307; source/ABI подменены только в private build copies. Реальный GAME AnimationStep/native INIT/entered/source producer и успешное GetEye/ASB-чтение при busy по-прежнему не квалифицированы. Новых игровых GSC/коммерческих данных нет.

Следующая граница — Session lease → actual GscTestTurretSpatialInvoke logical/physical time → ActorEyeInvoke. Патч пока не передаёт этот receipt в GAME и не отделяет FrameRead gate. Нельзя считать его готовым исправлением logical7000, активировать по одному busy/vm_running либо вручную задавать native entered/source/framePermit. Исходные full/partial/callback/resource/owner/clock гарантии сохраняются. Original GAME-time eye XYZ cache не менялся; saved GetEye/1EEB0 proofs переиспользованы в их прежних пределах.

Цена прототипа ещё не принята: дополнительные stack/receipt copies и task_member scans подлежат review перед активацией. В issuer/checker нет heap allocation, но это source-level observation, не benchmark всего вызова. CPU/wall/memory/copy/actor scaling не измерялись; ускорение не заявляется. Original ENGINE/GAME — эталон,2мс не критерий;20Гц/50мс/order/partial/resume неизменны.

Active GAME/ABI [reused E0303](BUILD_REUSE.json):60TUs/2090existingwarnings/noC4013/77-59PASS; DLL3d246f46e4865940b0c7d955d0f17cf669d498b0bcaafa7e6b0cec29a2974ae7,4079104B, не выдана. Whole GAME с предложением не компилировалась и не принимается. Нет GUI/RDP/game/original/performance rerun; logical7000/Look/Training→us_intro pending E0299 input. User E0297/frozen/E0298 damage сохранены.

Воспроизведение (не применяет патч к checkout; новые build directories, MSVC x86):

```powershell
python docs/optimization/native-game-runtime/evidence/iteration-0306/proposal_sources.py
git apply --check docs/optimization/native-game-runtime/evidence/iteration-0306/query_provenance.patch
python docs/optimization/native-game-runtime/evidence/iteration-0306/run_query_offer.py --build-dir build/native-game-runtime/recheck-E0308-plain
python docs/optimization/native-game-runtime/evidence/iteration-0306/run_query_offer.py --build-dir build/native-game-runtime/recheck-E0308-asan --asan
```

Evidence text manifest hashes — canonical LF Git blobs; compiler snapshots/binaries — exact raw bytes. Next USER-20261210_SESSION_SPATIAL_BORROW_BRIDGE; не повторять неизменные issuer/idle suites.

Начальные8 all-refusing/control cases не исполняли успешный Session final receipt fence. После изменения диагностических входов добавлены vector-transport success и post-host certificate retirement; final16 plain/ASan заменяют initial8. Последняя правка docstring runner не меняет скомпилированный C и не требует rerun. Прочие spatial profiles/whole GAME остаются отдельной приёмкой.
