# E0306 / итерация0304 — actual ASB query и общая граница чтения/clock

## Результат

Production unchanged:parent `20c1c899147228b287a9e843c283ad6e6408d11f`,src `3ceeb3d9e35de33e46a14e4a81128693cc2e243b`,tools `15230c4472c9f8482d45d826e29322dd9438b0cb`. Actual SourcePoseSelection==0 для original facial1647 ведёт через настоящие ActorScriptedSampleFullRead/ActorScriptedSamplerBank/C1ASB14_NodesFull кdense/native head matrix. Прежний SourcePose PASS этого пути не доказывал. Full60 Scripted Add/Ready иFace resources E0305 переиспользованы;VM/row/resource initialization остаются controlled inputs.

Контроль18,candidate29 perplain+ASan.9late previous-row queries проходят вместоотказа старого TRIGGERS-only producer;controlled current/open rows также дают expected matrix. Матрицы побитно сравниваются с same-tree real-resource cold query,обаnumericactor trees неизменны. Проверены queued/poisoned/pending/resource refusal,3external callback retirements,2actual inner FrameRead/sampler refusals и2unarmed busy provider refusals. При внутренних отказах weights/phases/facial buffers все остаются sentinel,при внешних — весьreply иcache непубликуются. Active workspace list empty,retained idle shell явноочищен,trackedfixturelive0. Plain/ASan stdout identical.

82production bodies compiled/attested вместе сcompiler dependencies иactual workspace header. Не все helper bodies вызваны каждым сценарием. Полные actual NativeStatic/NormalRecord/controller operation/provider gate/animation operation layouts скопированы;никакого сокращённого success record. FrameRead/Fence/ReadCurrent/Leave/Closure иworkspace настоящие. Idle/default provider admission исполняет actual ProviderEnter/AnimationFrameEnter. TrainingCurrentRoute — unselected refusing fixture вместо inherited SameAllocation grant,неподключённые named-role helpers fail-fast;optimized SIMD numeric validator не квалифицирован этим срезом (retained C1AGT numeric validator adapter). Native controller/bootstrap/source permit не произведён и не заявляется.

Input resources:ATR2078,4models/104bones,Face47+Scripted60 clip banks. Reused asset preparer также загружает run166,который ASB path здесь невыбирает.61extra private files удалены вместе сtemporary resources. Commercial bytes/fulllogs/dumps не опубликованы.

[Control](control-receipt.json),[plain](plain-receipt.json),[ASan](asan-receipt.json),[validation](COMPONENT_VALIDATION.json),[source/границы](SOURCE_REVIEW.json). Evidence text hashes — canonical LF Git blobs;binary/resource/compiler input hashes — exact raw bytes.

## Подтверждённая архитектурная граница

Readonly ASB sampling вызывает `ActorFaceFrameRead`,который требует `ActorControllerProviderEnter(C1CP_FRAME_ENTER)` и `ActorControllerAnimationFrameEnter`. Тот же gate обслуживаетclock operations сone-shot ArmFrame. Actual ControllerAnimationStep выдаёт/потребляет grant передStep/Drain,затем приpartial resume устанавливает vm_running вокруг api.run_current. Уbusy controller без permit getter сейчас отказывает,что наблюдалось компонентно. **Этот отказ не принят как оригинальная семантика.** Здесь нет genuine issued busy controller→Session getter replay. SourcePose напрямую читаетsealed graph,поэтому егоPASS не снимает вопрос дляASB.

Следующая часть должна отделить доказательство readonly query отправа изменятьclock,еслиoriginal/actualissuedcall подтверждает расхождение. Нельзя просто разрешить всёприbusy/vm_running илиотключить gate вобщемFrameRead:тотжеreader используют mutating stage/step consumers. Покаproduction не менялся,необоснованного удаления guards нет.

## Проверки и reuse

Initial extraction выбиралаforward declarations вместоопределений;matcherисправлен ивсеfinalbodies проверены подлинными definitions. Добавлены actual NativeStatic type/полныеlayouts,удаленыдублирующиесяhelpers;legacyroute grant заменёнrefusingboundary. Послепервых18/29/29PASS усилена проверкаатомарности всехвыходов;final18/29/29 повторены из-заизменившегосяCtestinput. Это fixture/proof corrections,неproduction regression.

GAME/ABI reuse unchangedE0303:60TUs/2090existingwarnings/noC4013/ABI77-59PASS,internalGAME `3d246f46e4865940b0c7d955d0f17cf669d498b0bcaafa7e6b0cec29a2974ae7`,4079104B. [Reuse](BUILD_REUSE.json). WholeGAMEASan/fullphase/кампания/ускорение не заявляются. GUI/RDP/game/originalprobe/performanceA-B отсутствуют. E0299desktopinput/UIpause blocker persists;logical7000/Look/Training→us_intro pending. UserE0297/frozen/E0298damage untouched.20Гц/50мс/order/partial/resume сохранены,originalENGINE/GAME reference,2мснеacceptance.

## Воспроизведение

Windows/MSVC x86,original local Main PK3;новые build directories:

```powershell
python docs/optimization/native-game-runtime/evidence/iteration-0304/run_asb_query.py --main 'C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/Main' --build-dir build/native-game-runtime/recheck-E0306-control --control-phase af5fd4f7706bbf0dc949d52e4fdb38ff752ae20b
python docs/optimization/native-game-runtime/evidence/iteration-0304/run_asb_query.py --main 'C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/Main' --build-dir build/native-game-runtime/recheck-E0306-plain
python docs/optimization/native-game-runtime/evidence/iteration-0304/run_asb_query.py --main 'C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/Main' --build-dir build/native-game-runtime/recheck-E0306-asan --asan
```

USER-20261210_READONLY_FRAME_VS_CLOCK_AUTHORITY / P1/P2: исследовать shared ActorFaceFrameRead gate,не повторять idle query suites. Actual ASB GetEye→ScriptedSampleFullRead→FrameRead использует C1CP_FRAME_ENTER,тот же one-shot ArmFrame что Step/Drain/prepare. Actual ControllerAnimationStep потребляет grant передclock operation ивpartialresume вызывает api.run_current приvm_running. SourcePose query обходится sealed readonly graph безFrameRead. Квалифицировать synchronous ASB/eye/tag query в этой dynamic extent по actual issued controller/API/Session getter иsaved original1EEB0/GetEye proofs;не задавать busy/vm_running/framePermit как success fixture и не считать unarmed refusal original prohibition. Сопоставить все readonly/mutating FrameRead consumers. При доказанном расхождении отделить readonly borrow lifetime отclock permit ссохранением entity/resource/header/phase/final callback fences,без globalbusy/enumwhitelist/lazytime grant. Changedproduction→GAME/relevantcomponents/ASan/ABI;reuse E0304/E0305/E0306 idle/source/resource proofs поизменённымзависимостям. Native armed/source.claim/closedphase6/MG/Jumper owners остаются отдельными;CanSee/constructed-owner внешние blockers не повторять безданных. После общейсемантики costreview originalENGINE/GAME,2мснеacceptance. Coupledlogical7000/Look/Training/us_intro pendingworkingdesktop/input,no unchangedpaused/RDP/menu retry. Frozen/userE0297/E0298damage сохранить.
