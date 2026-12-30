# E0303 / итерация0301 — контекст VM и готовность отдельного актёра

## Результат

Принято ограниченное исправление producer для GAME-private phase receipt. Контроль `af5fd4f7706bbf0dc949d52e4fdb38ff752ae20b`, src-tree кандидата `3ceeb3d9e35de33e46a14e4a81128693cc2e243b`, tools-tree `15230c4472c9f8482d45d826e29322dd9438b0cb`. Полный phase audit остаётся IN_PROGRESS, игровой результат не принят.

Сохранённое исходное исследование [порядка GAME](../../../ACTOR_ARCHITECTURE_AUDIT.md#cycle) устанавливает current VM между partial animation steps (`GAME2001F31E..F459`) и поздние VM phases (`GAME2001F47B`). Один host time содержит предыдущие, подготовленные и частично обработанные деревья. Старый producer выдавал receipt только в NATIVE_TRIGGERS. Поэтому последующий VM callback не мог получить право на закрытое предыдущее дерево другого актёра, хотя row/resource/notification validator его подтверждал.

Producer теперь подтверждает открытый native frame после BEGIN до завершения EXCLUSIVE: exact Session/epoch/id/generation/physical/logical time, RUNNING/busy VM, frame_open. Native stage входит в receipt: смена стадии внутри внешнего callback лишает старое доказательство силы. Сам receipt не разрешает методы и не объявляет дерево текущим. Command/query consumers по-прежнему проверяют свой lease/header, previousTime, frame, scripted cadence, ресурсы и notify owner. POST/AI, закрытый frame и один ambient busy bit не дают этого права.

Изменены `g_cod1_actor_read_phase.h`, `g_cod1_native_thread_frame.inc` и комментарий в `g_cod1_actor_phase_command.inc`. Внутренний layout receipt изменился; обе реальные GAME translation units перекомпилированы. Публичный DLL ABI, VM order, synchronous controller/source.claim,20Гц/50мс, clock Begin/Step/Drain/continuation не менялись. Новых аллокаций, шагов времени или копирований AnimTree в producer нет.

## Проверка

Контроль24 сценария; кандидат26 на plain и ASan. В трёх новых контекстах (partial course, current, exclusive VM) команда KNOB_ALL к закрытой предыдущей строке проходит вместо отказа. Команда не продвигает tick, phases или weights сверх своей исходной семантики и не изменяет второго подготовленного актёра. Проверены query receipt, prepared/open row, отказ для stale open/queued/poisoned/time rows, BEGIN/POST/ACTORS, idle Session, closed frame, чужая generation/Session/logical time, stale receipt и атомарный отказ после смены native stage в callback. Actual pose matrix sampling этим тестом не выполняется.

Исполнены точные production bodies: context producer, Generic transaction, command Resources/Begin/Current, pose Begin/Allowed. Compiler dependencies и source equality проверены. Контроль заменяет только producer исходной функцией при нынешнем private layout, не является сборкой всего старого GAME. Session snapshot/view/selection и внешние controller/resource/closure services — явно заданные fixture leaves; full scheduler/VM не исполняется. Actual mutator/ATR/clip paths переиспользованы из E0299. Семантика прочих методов/Scripted/Face остаётся в пределах прежних сохранённых proofs, а не новых blanket claims.

Хеши и byte counts в итоговых receipts/manifest относятся к canonical LF Git blobs, а не к преобразованной Windows working copy. После публикации исправлены исходные CRLF хеши; production source и executions не менялись.

Финальные результаты: [контроль](control-receipt.json), [кандидат](candidate-receipt.json), [ASan](candidate-asan-receipt.json), [валидация](COMPONENT_VALIDATION.json), [source scope](SOURCE_REVIEW.json). Plain/ASan stdout одинаков. В подготовке fixture удалена дублирующая реализация epoch helper, затем source verifier выявил profiling wrappers в унаследованном Core generator. Финальный runner компилирует точный production Core; прежние попытки сохранены приватно, в итог не включены.

Сохранённые E0300 sparse clock/Drain и E0301/E0302 continuation proofs переиспользованы по неизменным helpers/actual NativeFrameAdvance. Не повторялись original probes, уже успешные suites, GUI/RDP/game или performance A/B.

## Сборка

GAME60TUs,2090 существующих warnings,0C4013, compile/link PASS. Снимки всех трёх изменённых inputs равны исходникам. Header потребляется только GAME `g_cod1_entity_host.c` и `g_cod1_gsc_test.c`. Paired ABI PASS: GAME77/CGAME59,player1544/usercmd40,4 bad-size checks,0syscalls; GAME init/audio не выполняются. [Build receipt](GAME-build.json).

Внутренняя `qagamex86.dll`: 4079104B,SHA256 `3d246f46e4865940b0c7d955d0f17cf669d498b0bcaafa7e6b0cec29a2974ae7`. Сборка не распространялась, пользовательский E0297 bundle и старые архивы не заменены. Whole GAME ASan не заявляется. Wall сборки 67.264s — служебная характеристика,не runtime benchmark; CPU supervisor не включает весь compiler child workload.

## Воспроизведение

Windows/MSVC x86 и локально установленные original Main PK3; коммерческие данные временно извлекаются существующим helper и удаляются после теста. Использовать новые build directories:

```powershell
python docs/optimization/native-game-runtime/evidence/iteration-0301/run_mixed_phase.py --main 'C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/Main' --build-dir build/native-game-runtime/recheck-E0303-control --control-phase af5fd4f7706bbf0dc949d52e4fdb38ff752ae20b
python docs/optimization/native-game-runtime/evidence/iteration-0301/run_mixed_phase.py --main 'C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/Main' --build-dir build/native-game-runtime/recheck-E0303-plain
python docs/optimization/native-game-runtime/evidence/iteration-0301/run_mixed_phase.py --main 'C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/Main' --build-dir build/native-game-runtime/recheck-E0303-asan --asan
```

## Ограничения и следующий шаг

E0299 desktop/input/UI-pause blocker сохраняется, новой игры/полного Training нет. Logical7000,полный Look и естественный Training→us_intro остаются pending; component PASS не заменяет необходимую coupled приёмку. Raw ресурсы/логи/дампы не опубликованы. Нет измерения ускорения всей игры, эквивалентности оригиналу или hardware FPS. Original ENGINE/GAME — performance reference;2мс не критерий, cost review после семантики.

USER-20261210_LATER_VM_QUERY_PROVIDER_COMPOSITION / P1/P2: связать actual G_Cod1GscActorReadPhase с ActorLookPrepareQuery → ActorPoseReadBegin → ActorFaceTagMatrixRead/ScriptedSampleFullRead/FaceUnmountedSampleRead при previous/partial/current rows и native current/exclusive callbacks. Новый E0303 квалифицирует producer/row receipt и actual Generic command, но не реальное получение матрицы/eye. Переиспользовать прежние original tag/pose/Look witnesses и E0300 sparse clock/Drain; проверить достаточный реальный provider состав и callbacks, без нового authored success leaf. Отдельно сопоставить closed-frame POST/AI source.claim и mounted/detached MG authority: busy VM receipt не является их заменой; не расширять закрытый контекст без original proof. При доказанном общем пробеле реализовать механизм с actual components/GAME/ASan/ABI. Logical7000/Look/Training/us_intro остаются обязательной coupled приёмкой при working desktop/input; не повторять неизменный paused run. Cost review после общей семантики, original ENGINE/GAME reference,2мс не критерий. E0298 damage/E0297 user archive/frozen proposals сохранять.
