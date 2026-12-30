# E0301 / iteration0299 — private prepared-owner continuation

**Принято в ограниченной component области,actual game pending.** Parent `f11976c5dfe9a4c7b02f92a140d1507474e70633`;src `41230b990769cbe03fd7843ed08dfa1b430f5c3d`;tools `15230c4472c9f8482d45d826e29322dd9438b0cb`. Изменён один private GAME include `g_cod1_turret_host.inc`,shared headers/ABI/client/renderer/Pathfinder/GSC не менялись.

## Восстановленный механизм

E0300 установил расхождение:original GAME2001F41F/F42A проверяет deadline после partial step/currentVM и сохраняет тот же слот,current dispatch завершал актёра целиком. Новый private C1ActorClockContinuation хранит lease,epoch/time/previousTime/gameFrame/frame,runtime/catalog/ownerIdentity/catalog receipt,5resource revisions и current-provider/context identity. Дерево и старый C stack в receipt не копируются;информация не даёт нового method/source/notify допуска.

SliceCore исполняет прежние step→Drain→currentVM и owner fences. Затем до внешнего deadline callback сохраняет receipt,после callback/current проверяет его снова. При исчерпанном сроке возвращает2. Следующий вызов заново проверяет текущий allocation/frame/resources и продолжает существующее prepared tree. Revision может законно меняться из-за команд GSC;замораживать его как весь tree нельзя. Свежий step видит актуальное состояние.

Course cursor теперь выделяет instructor phase3 и speaking phase4. При yield текущий speaking index не увеличивается. Begin/weights/oldPhase повторно не вызываются;DONE/committed retirement двигает индекс. Refusal/DONE очищают continuation,новый проход сбрасывает header/receipt,не очищая неиспользуемый lease array. Существующий synchronous dispatcher передаётNULLcontinuation/deadline и сохраняет прежний контракт. Source/controller service иone-shot source.claim не изменены.

[Исходный контракт и оставшиеся границы](SOURCE_REVIEW.json). G_OpenFrame сохраняет previousTime/framenum при resume открытого тика,поэтому receipt проверяет их без нового clock advance.20Гц/50мс/order/notify,оригинальныеGSC и необходимые owner/resource guards сохранены.

## Проверка

Точный production dispatch/cursor исполняется с authored clock/VM/deadline/lease/role services и minimal record layouts. Контроль — actual f11976c functions с superset private cursor layout;extra fields не используются старым алгоритмом. Это не ABI/GAME/полныйclock test. Источник каждой извлечённой функции и compiler dependency fragments проверены;исходники реально прочитанных actual GAME inputs совпали с окончательной рабочей копией.

Контроль2cases:до первого yield выполняет2currentVM buckets инструктора и закрывает его frame. Кандидат35cases/config plain+ASan:yield после1bucket,повторные yields того же инструктора/говорящего actor,переход к следующему толькопослеDONE,3actors/поодномуBegin/всего5VM buckets за законченный проход. Полный шаг снотой не вводит дополнительную текущую VM. Deadline не прерывает step/Drain/VM callback.

23independent invalidations проверяют время/previousTime/framenum,epoch/genericEpoch/catalog receipt,5resources,allocation serial,notify identity,frame/pending/poisoned/open/runtime,map restart/entity readiness иcurrent-provider/context identity. Refusal происходит до следующего clockstep и очищает receipt. Отдельно проверена смена generation. Ещё3deadline callback faults:resource/time/session invalidation. Изменение revision при том же owner допустимо,следующий step читает live marker. Подготовка соседних деревьев,static slice wrapper reset/resume,committed instructor retirement внутри VM и отказ при его исчезновении между suspended calls проверены. [Control](control-receipt.json) · [Candidate](candidate-receipt.json) · [ASan](candidate-asan-receipt.json) · [Validation](COMPONENT_VALIDATION.json).

Actual sparse clock/Drain→command→same-tree next step E0300 переиспользован:эти production функции не изменились. Старые R43–R57/ownership/notify proofs и original budget probe не запускались заново. Новый риск — сохранение owner/cursor через cooperative return,его покрывает новый component. Числа отражают необходимые семантические границы,не полную декартову матрицу.

GAME60TUs/2090existing warnings/noC4013,compile/link PASS. Final ABI77/59,player1544/usercmd40,4bad sizes/0syscalls PASS с actual fa1 consumers;GAME init/audio не запускались. InternalGAME4078592B,SHA256 `d103c3b869aafbbb375a5ef8875aa0913864a259f44582fc70e860ea0a02f53b`,пользователю не выдан. [Build/snapshot](GAME-build.json).

## Ограничения и следующая часть

Подтверждён только существующий sliced course coordinator плюс generic continuation contract. Роли/селекция/VM/clock leaf services в новом компоненте authored. Full outer Session/native frame/campaign/deletion/reuse/save не объявляются принятыми;сохранён прежний same-bucket retirement domain. Runtime cursor не сериализован,старый запрет rawSAVE с GSC сохранён.

NATIVE_MOODY_END/NATIVE_JUMPER_END пока используют synchronous wrappers без partial deadline. Это оставшаяся часть USER-20261210_PARTIAL_COMMAND_YIELD_CURSOR,не причина объявлять весь phase audit завершённым. Следующий этап:проверить prepare/end/resume и владение этих actual callers,протянуть существующий generic receipt/return2 только через реально sliced native boundary;сохранить синхронный controller/source contract. Затем mixed readiness/laterVM/POST/AI/publication/MG/pose и cost review.

Coupled logical7000/Look/Training/us_intro остаются pending. Новый GUI/RDP/game не запускался:desktop/input blocker E0299 не изменился. E0297user archive,oldfa1/E0185 иfrozen proposals сохранены.

## Производительность

Нового A/B/ускорения нет.1против2VM buckets доyield — различие гранулярности возврата,не уменьшение суммарной GAME работы;законченный witness делает те же5buckets. Receipt содержит только ownership metadata;стоимость его новых проверок/копирований должна войти в общий cost review после семантики. Оригинальные ENGINE/GAME — эталон,2мс не критерий. CPU/wall compilation receipts не являются runtime benchmark,build supervisor CPU не охватывает всеcl/link descendants.

## Воспроизведение

Из корня репозитория,MSVC x86 установлен,каждый build-dir новый:

```powershell
python docs/optimization/native-game-runtime/evidence/iteration-0299/run_course_slice.py --build-dir build/native-game-runtime/e0301-control --control
python docs/optimization/native-game-runtime/evidence/iteration-0299/run_course_slice.py --build-dir build/native-game-runtime/e0301-candidate
python docs/optimization/native-game-runtime/evidence/iteration-0299/run_course_slice.py --build-dir build/native-game-runtime/e0301-asan --asan
```

Это команды воспроизведения,не требование повторять неизменные successful suites.

Подготовительные исправления:очищены искажённые VS set-output GIT_CONFIG_* в child;distinct current fixture сначаласливался ICF со старым callback и заменён наблюдаемо иной функцией. Initial reset целого cursor с неиспользуемым lease array заменён инициализацией только header/receipt до финальной сборки иповторной релевантной проверки. Первоначальный ABI attempt до готовности finalDLL завершился80 иотброшен;ABI принят только после завершения сборки/проверки окончательного binary. Все промежуточные outputs приватны;публичные receipts относятся к final source.
