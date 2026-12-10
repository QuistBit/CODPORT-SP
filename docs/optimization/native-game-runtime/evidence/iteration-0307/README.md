# E0309 / итерация0307 — Session → физический запрос GAME

Отдельный [неприменённый патч](query_provenance.patch) продолжает E0308. Session теперь хранит активную запись исходного и переданного запроса, реальный VM receipt, runtime/Task и host time. Настоящий GscTestTurretSpatialInvoke связывает её с точным физическим запросом и callback/context. Новая pure функция G_Cod1GscSpatialRequestCurrent доступна будущему GAME-потребителю. **ActorEyeInvoke, PoseRead, FrameRead и анимационные часы ещё не используют это право.**

Parent `e2a5d63d6d0f2be7e56afe71ea48f802ae3a75c6`, active src `3ceeb3d9e35de33e46a14e4a81128693cc2e243b`, tools `15230c4472c9f8482d45d826e29322dd9438b0cb` неизменны. Предложение затрагивает7 файлов: прежние VM/Session issuer, новый private header, Session storage fence и GAME clock adapter/private header. [Generator](proposal_sources.py), [actual-body composition](bridge_fixture.py), [review](SOURCE_REVIEW.json). Патч проходит git apply --check; к рабочему движку не применён.

Final32 случая в plain и ASan: classic/compact × pointer/owned ×4 сценария ×2 origins. Для origin750 и16200 реальный VMlogical1 становится physical751 и16201. По8 контролей без notify,8 явных отказов backend,8 успешных передач авторского вектора и8 отмен после позднего изменения поколения controlled certificate. Это32 уникальных сочетания, повторённые под ASan, не64 независимых сценария. [Plain](plain-receipt.json), [ASan](asan-receipt.json), [validation](COMPONENT_VALIDATION.json).

В настоящем issued API.notify/run_current→waittill→VM→Session→GAME clock adapter проверены обе записи запроса, разные адреса копий, session id, callback/context, изменённый receipt, private-output alias, physical time/epoch и прекращение действия после возврата. Callback сертификата проходит настоящий VM entity_task_retire; callbacks профиля/сертификата не получают proof в своей вложенной области. Sentinel pure-output не меняется при отказах. Успешный вектор (123,456,789) проверяет транспорт, **не матрицу головы GAME**.

Компилируются actual level_locals_t и полные gscTestTurret/TrainingRunner layouts. Девять actual clock/bridge/current bodies и actual CAR_Overlap включены в component. 343 local compiler dependencies сверены с baseline/точным предложением либо помеченной generated composition. Начальные Session/map/certificate/frame/time-root и Game epoch/time/profile — controlled inputs. Developer/Carbine current и range-provider dependencies — явные авторские проверки выбранного fixture; native bootstrap/реальная регистрация оружия не принимаются. CRT assertion expressions найдены в actual binaries как UTF16; отсутствие _wassert import связано со static CRT, не отключёнными assertions.

Предложение не изменяет Actor/AnimTree. Native GAME AnimationStep/INIT/entered/source ownership, GetEye/ASB при busy и полный игровой phase contract ещё не квалифицированы. Receipt VM/Session не заменяет allocation/resource/header/time/phase fences. Следующий шаг — typed synchronous pose read и отдельный readonly вход FrameRead, сохраняя one-shot ArmFrame/Step/Drain; общий gate мутаций снимать нельзя. Original same-GAME-tick eye XYZ cache не меняется, saved original GetEye/1EEB0 proofs переиспользуются в прежних границах.

При проверке состава удалены только введённые в черновик второй logical snapshot и второй reply stage: выданный receipt уже хранит snapshot, а Session владеет staging и окончательной публикацией результата. Поэтому final plain повторён после изменённого candidate, ASan проверил final. Final32 заменяют initial32; обе серии не складываются в независимое покрытие. Измерений ускорения нет. Остальные stack/receipt copies/task scans и масштабирование требуют cost review после семантики, original ENGINE/GAME — эталон,2мс не критерий.20Гц/50мс/order/partial/resume без изменений.

GAME/ABI [reused E0303](BUILD_REUSE.json):60TUs/2090existingwarnings/noC4013/77-59PASS; DLL3d246f46e4865940b0c7d955d0f17cf669d498b0bcaafa7e6b0cec29a2974ae7,4079104B, не выдана. Whole GAME с предложением не компилировалась и не принимается. Нет GUI/RDP/game/original/performance rerun; logical7000/Look/Training→us_intro pending E0299 input. User E0297/frozen/E0298 damage сохранены.

Воспроизведение (MSVC x86,новые build directories; нет игровых ресурсов):

```powershell
python docs/optimization/native-game-runtime/evidence/iteration-0307/proposal_sources.py
git apply --check docs/optimization/native-game-runtime/evidence/iteration-0307/query_provenance.patch
python docs/optimization/native-game-runtime/evidence/iteration-0307/run_session_bridge.py --build-dir build/native-game-runtime/recheck-E0309-plain
python docs/optimization/native-game-runtime/evidence/iteration-0307/run_session_bridge.py --build-dir build/native-game-runtime/recheck-E0309-asan --asan
```

Evidence text manifest hashes — canonical LF Git blobs; compiler snapshots/binaries — exact raw bytes. Next USER-20261210_PHYSICAL_QUERY_POSE_ADMISSION; unchanged transport/idle suites не повторять.

Existing selected-profile adapter остаётся bounded WIP-путём. До активации нужен общий механизм для разрешённых spatial/GSC profiles и карт, без новых mission/role whitelists; campaign-wide доступность этим компонентом не доказана.
