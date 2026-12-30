# E0304 / итерация0302 — реальный ordinary GetEye provider в поздней VM

## Результат и исходное основание

Production не менялся:parent `40d131d761ec3b17333499f5eef51e2f8d2cf218`,src `3ceeb3d9e35de33e46a14e4a81128693cc2e243b`,tools `15230c4472c9f8482d45d826e29322dd9438b0cb`. Эта часть закрывает разрыв между E0303 actual context/row receipt и существующим resource-backed ordinary query. До неё эти пути были квалифицированы отдельно;повтор вызван новым контекстом,а не числом итераций.

Сохранённые original [world-space eye cache](../iteration-0095/README.md) и [prephase pose](../iteration-0096/component-validation.json) proofs переиспользованы. Native getter Actor4FAA0/sentient732F0 сохраняет XYZ по GAME time,поэтому изменение дерева или placement в том же тике само по себе не инвалидирует eye cache. Ревизионный DObj bone cache имеет другое время жизни. Новый original execution не выполнялся.

## Что действительно исполнено

Actual G_Cod1GscActorReadPhase → ActorEyeInvoke → ActorLookPrepareQuery/ActorPoseReadBegin → ActorLookTagMatrix → ActorFaceTagMatrixRead → ActorFaceUnmountedSampleRead → resource loader/current/real model/clip bank → dense или native DObj bone plan/sample → head world matrix → ActorEyeMatrixOrigin/final snapshots/publication.

Контроль использует только старый TRIGGERS-only producer из `af5fd4f7706bbf0dc949d52e4fdb38ff752ae20b` при нынешнем private layout. Остальные functions/resources current. Это не полный старый GAME.22control cases,34candidate cases на plain и ASan.9late previous-tree reads (COURSE/CURRENT/EXCLUSIVE × supported configs0/0,1/0,1/1) отказаны контролем и реально получают expected head matrix в кандидате. Matrix/reply сравниваются побитно с same-tree original-resource cold query,а fingerprint всех двух входных actor trees остаётся прежним. Второй actor имеет controlled prepared/current row при том же host time.

Проверены controlled current/open target rows,3per-tick eye cache hits после смены фазы/placement и явный cold refresh,видящий новое размещение.3callback retirements (allocation generation,nativeStage,frame_open) не публикуют ни caller output,ни новый eye cache. Fresh previous query отказывает в POST/closed frame/old open or queued row. Tracked allocations после cleanup0.

Фикстура загружает реальные ATR2078,4models/8parts files,47clips и104bones. Это входные ресурсы;не утверждается,что все клипы одновременно влияют на каждое чтение.39current production bodies скомпилированы/сверены вместе с direct pose-read include и compiler dependencies. Не все helper bodies обязаны вызываться в каждом сценарии;selected query path выше исполняется реально. Существующие spies считают вызовы/снимают матрицу;матрица не подменяется.

Session snapshot/frame/selection,outer FS transport/current и clock row inputs — controlled fixture leaves. Actual Session/VM scheduler,public clock Begin/Step иfull GAME не исполняются. Previous/current/open rows задаются как входное состояние,не выдаются за live replay. Scripted/sourcePose/MG branches остаются fail-fast leaves и не дают success. Per-tick cache hit использует прежний actual caller/lease/current fence;его семантика не расширена новой фазовой политикой.

[Control](control-receipt.json),[plain](plain-receipt.json),[ASan](asan-receipt.json),[validation](COMPONENT_VALIDATION.json),[source/remaining paths](SOURCE_REVIEW.json). Plain/ASan output identical. Evidence hashes иbyte counts относятся к canonical LF Git blobs;compiler/resource/binary hashes — к точным исходным байтам.

## Сборка и ограничение

GAME/ABI повторно не запускались:src/tools/toolchain неизменны. Переиспользован [E0303 build](../iteration-0301/GAME-build.json):60TUs/2090existingwarnings/noC4013/ABI77-59PASS;internalGAME `3d246f46e4865940b0c7d955d0f17cf669d498b0bcaafa7e6b0cec29a2974ae7`,4079104B. [Reuse receipt](BUILD_REUSE.json). Whole GAME ASan,полный phase matrix,кампания иускорение игры не приняты. Промежуточный linker отказал на helper,отсутствовавшем в старом resource generator;final runner добавляет exact current NodeCommandProposal/PreservesNamed иexact Core,без production change/нового success stub. Failed private logs retained.

GUI/RDP/game не запускались. E0299 desktop/input/UI-pause blocker сохраняется;logical7000,полный Look и естественный Training→us_intro остаются pending. Нет новых runtime A/B/performance измерений,commercial bytes в репозитории или новой пользовательской сборки.20Гц/50мс/order/partial/resume сохранены,original ENGINE/GAME — performance reference;2мс не критерий.

## Воспроизведение

Windows/MSVC x86,локальная original Main. Нужны новые build directories;existing helper удаляет временные commercial payloads:

```powershell
python docs/optimization/native-game-runtime/evidence/iteration-0302/run_query_provider.py --main 'C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/Main' --build-dir build/native-game-runtime/recheck-E0304-control --control-phase af5fd4f7706bbf0dc949d52e4fdb38ff752ae20b
python docs/optimization/native-game-runtime/evidence/iteration-0302/run_query_provider.py --main 'C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/Main' --build-dir build/native-game-runtime/recheck-E0304-plain
python docs/optimization/native-game-runtime/evidence/iteration-0302/run_query_provider.py --main 'C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/Main' --build-dir build/native-game-runtime/recheck-E0304-asan --asan
```

## Следующая архитектурная часть

Source map различает actual scripted SourcePoseCollect/LocomotionBody/SourceTagChannels иASB FrameRead/Closure/ReadCurrent branches;они не становятся квалифицированными из-за ordinary PASS. Closed phase6 явно требует !r237_frame_open иgenuine execution certificate,sourceLook.claim связывает AIM_AT_POS dispatch/task/runtime/catalog owner;purefinish не заменяется ambient busy bit. Это отдельные владельцы,а не blanket prohibition оригинальных команд.

USER-20261210_SOURCE_POSE_QUERY_CONTEXT / P1/P2: продолжить actual query composition через scripted selector,а не repeating ordinary Face tests. ActorFaceTagMatrixRead выбирает SourcePose через ActorGeneralClockActive/ActorSourcePoseSelection либо actual Scripted bank при proven0. Сопоставить existing real ATR/source clips/LocomotionBody resources с ActorSourcePoseCollect→ActorSourceTagChannels→реальная dense/native head matrix при previous/partial/current rows и phase callback invalidation. Переиспользовать E0300 clip166 и E0304 ordinaryquery/resource/eye-cache proofs; без true selector/пустого sampler/поддельного model-space результата. При достаточном составе квалифицировать actual source path и исправлять только доказанный общий пробел. ASB fallback требует actual FrameRead/Closure/ReadCurrent/ScriptedReady,не считать его покрытым source path. Closed-frame phase6/source.claim/AIM_AT_POS/purefinish и MG сохраняют отдельные полномочия; не расширять open-frame receipt на них. Source/map у внешних CanSee/constructed-owner blockers без новых данных не повторять. Coupled logical7000/Look/Training/us_intro pending workingdesktop/input;без неизменного paused/RDP/menu retry. После общей семантики costreview originalENGINE/GAME,2мснеacceptance. Frozen/userE0297/E0298damage сохранить.
