# E0307 / итерация0305 — GetEye из выданного контроллером API

Подтверждена достижимость synchronous GetEye из настоящего API контроллера: R243ControllerStep → API.notify → payload scheduler → API.run_current → current bucket → возобновление waittill в GSC → spatial_native_invoke → session_spatial_native → диагностический backend. Backend намеренно возвращает отказ, чтобы не подменять отсутствующее доказательство успешным GAME-чтением.

Исходный HEAD `a06448ed37b349294e3d1c48325d044383d5149b`, src `3ceeb3d9e35de33e46a14e4a81128693cc2e243b`, tools `15230c4472c9f8482d45d826e29322dd9438b0cb`; production не менялся. Реальные VM/Session definitions скопированы без изменений. Закрытый frame/time-root/map/certificate и начальный Session — управляемые входы существующего owned-MAIN компонента. GSC диагностический, коммерческие сценарии не изменены. Авторские select/animation callbacks не являются настоящим GAME ActorControllerAnimationStep; его INIT/entered/source producer не квалифицирован.

По8 случаев в plain и ASan:4 контроля без notify сохраняют ожидание и не вызывают getter;4 после notify доходят до GetEye и корректно распространяют явный диагностический отказ. Проверены получатель, VM time1 при предыдущем bucket0, настоящий executing Task/current, созданный VM controller step/API и spatial dispatch. Classic/stack VM × pointer/owned Session adapters. [Plain](plain-receipt.json), [ASan](asan-receipt.json), [validation](COMPONENT_VALIDATION.json). Это8 уникальных сочетаний, повторённых под ASan; не16 независимых сценариев. Нет успешного GetEye, native GAME busy borrow, полного bootstrap, кампании или whole-GAME ASan.

Составлена карта всех11 прямых потребителей ActorFaceFrameRead. Pure sampler/output paths разделены с frame selection/begin/step/drain, record update, Actor rate write и staging clone. Общий gate нельзя снять: его используют mutating consumers. ActorSourcePoseSample (публикация пакета) тоже использует FrameRead; прямой SourcePose head/tag branch читает sealed graph другим путём. [Карта/границы](SOURCE_REVIEW.json).

Наличие entity_method_busy или vm_running само по себе не доказывает происхождение запроса: динамическая область включает foreign certificate/current callbacks. Следующая часть — отдельный request-bound readonly borrow lifetime и его issuer/consumer fences; clock ArmFrame/Step/Drain сохраняют собственный допуск. Не задавать entered/source/framePermit вручную для положительного native доказательства. Сохранены original GetEye GAME-time XYZ cache и bounded original 1EEB0 ordering; нового original execution нет. Полный original synchronous query в1EEB0 остаётся непроверенным.

GAME/ABI [переиспользованы](BUILD_REUSE.json):60TUs/2090 существующих warnings/noC4013, ABI77/59PASS. Internal DLL `3d246f46e4865940b0c7d955d0f17cf669d498b0bcaafa7e6b0cec29a2974ae7`,4079104B, не выдана пользователю. Нет GUI/RDP/game/original/performance rerun; E0299 input blocker сохраняется, logical7000/Look/Training→us_intro pending. User E0297/frozen/E0298 damage сохранены.20Гц/50мс/order/partial/resume без изменений; original ENGINE/GAME — performance reference,2мс не критерий. CPU/wall/scaling здесь не измерялись.

Первый diagnostic assertion ошибочно ожидал request time0; настоящий VM сохраняет now1 при queue base0, assertion исправлен без изменения production. Все8 final plain/ASan cases прошли; последующая Git metadata collection упала из-за пустого injected config value. Receipts восстановлены по тем же binaries/logs/exact snapshots, без повторного запуска. Извлечение fixed callback outputs не заменяет полную игровую приёмку.

Воспроизведение (MSVC x86 выбирается runner, нужны новые build directories; игровые ресурсы не требуются):

```powershell
python docs/optimization/native-game-runtime/evidence/iteration-0305/run_controller_eye.py --build-dir build/native-game-runtime/recheck-E0307-plain
python docs/optimization/native-game-runtime/evidence/iteration-0305/run_controller_eye.py --build-dir build/native-game-runtime/recheck-E0307-asan --asan
```

Evidence text manifest hashes относятся к canonical LF Git blobs; compiler snapshots/binary hashes — к точным raw bytes. Production/check dependencies сравниваются с compiler includes. Следующий шаг: USER-20261210_QUERY_BORROW_PROVENANCE, без повторения этого или прежних idle suites при неизменных зависимостях.
