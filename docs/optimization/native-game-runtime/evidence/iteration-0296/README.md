# E0298 / итерация0296 — отдельная контактная damage-транзакция

Parent 43602ca0940bf70647c78d655256fde72f15a5ea; source db4f86c3e1b90b110a53de0a06752795fb032b7e→7faeac251c455ab6a355a09a85a455e76145f20a. Изменён только src/game/g_cod1_trigger_damage.inc; внешние ABI/headers/tools/client/renderer не менялись. Общая задача damage→activation разделена на проверяемые части: здесь восстановлена первая транзакция существующего selected bullet/spawnflags0 домена. Полная native активация не объявлена завершённой.

## Основание и реализация

E0290/E0291 уже доказали имя damage и логический порядок [damage,source]. E0073/E0074 содержат готовые filter/think/timer/queue proofs, они переиспользованы; exploratory повторные срезы не считаются новым исследованием. Новый [контракт](TRANSACTION_CONTRACT.json) замыкает два segment producer control-flow: contact проверяется перед немедленным damage, а общий43eb0 вызывается только после него. Cooldown/threshold/mod/accumulation относятся ко второй транзакции. Из actual E0080 API table установлен прежний неизвестный gate39→469a60: WORD13f9d4c!=0, без чтения caller аргумента1. Initializer выделяет type6e root index; retirement store обнуляет его. Это не доказательство busy/VM-current полномочий, никакие такие guards не сняты.5spans/4closed functions pinned; исходные байты/disassembly приватны.

Контроль на настоящем production include воспроизводит: первое попадание даёт только trigger2, cooldown отсекает trace и damage. Кандидат отправляет damage[integer-value,source] после контакта, включая cooldown; только затем проверяет activation deadline. После notify повторно проверяются map/time/selection/source/receiver generation, brush model/origin/angles; при отказе notify или изменении владельца activation не коммитится. Payload сохраняет публичный logical порядок, глобального reversal нет. Legacy trigger2/ceil deadline остаются прежними и явно не соответствуют полной native activation. Grenade/blast/новые flags/mod/world/busy lanes не расширялись. Это полезная самостоятельная первая часть, не переименование fused event вместо реконструкции.

## Проверки

Контроль15cases/config и кандидат23cases/config plain+ASan PASS: контакт/miss/cooldown boundary, retained activation, source/receiver reuse/map/time/model/pose/selection после trace,8faults после damage notify, отказ notify без deadline commit. Включён реальный production файл целиком; engine/Session/collision сервисы — наблюдаемые fixtures, не настоящий GAME/VM authority. Неподдерживаемые negative-wait проверки доказывают локальный порядок производителя, не новый spawn grant. Воспроизводимый запуск:

```text
python docs/optimization/native-game-runtime/evidence/iteration-0296/run_bullet_trigger_frontier.py --root . --build-dir <fresh-scratch>
```

ASan: --asan; контроль: --control-ref 43602ca0940bf70647c78d655256fde72f15a5ea в другом scratch. Initial13case diagnostic superseded финальным15/23fixture. Первый final control не собрался из-за унаследованного GIT_CONFIG после VS environment; git show перенесён до изменения environment, production не менялся. Финальные control/candidate fixtures одинаковы. Новые suites не запускаются ради количества: они воспроизводят реальное архитектурное расхождение и изменённую reentry границу.

GAME60TUs/2090existing warnings/noC4013 PASS, compiled snapshot exact,paired ABI GAME77/CGAME59/player1544/usercmd40/4bad sizes/0syscalls PASS. GAME4076544B SHA44c676f4c6b730ec178e65d7b80ea7b358720e163448b5efb0fdf158b395f01d,внутренний/не выданный; whole GAME ASan нет. Native binary/source identity verifier PASS. [Build](GAME-build.json),[validation](validation-summary.json),[manifest](SOURCE_MANIFEST.json).

```text
python docs/optimization/native-game-runtime/evidence/iteration-0296/verify_transaction_source.py --root . --game <original-gamex86.dll> --image <private-ENGINE-image.bin> --api-table <actual-captured-408B-table.bin>
```

Игра не запускалась: изменённый ранний producer и after-notify owner boundary покрыты компонентами; coupled queue/actual campaign требует поздней batch приёмки. Новых A/B/CPU/FPS/performance утверждений нет; пропущенное необходимое damage событие восстанавливает поведение, а не экономит его.

## Новый пользовательский лог — приоритет следующего этапа

[Санитизированный diagnostic](USER_LOG_DIAGNOSTIC.json):567087B/4147lines/SHAcce032e2c9bfb8210d1c4dfc33a3b424b7bd2f8d2ff5087b8493a4217d1d46f5. В одном console два Training initializations: первое VM origin750, отказhost7750; второе origin16200,отказhost23200. Оба отказывают **ровно на logical7000**: method12 FLAGGED_ALL,ordinal164,notify runanim,animscripts/run main2480/source317,GenericCore494. Это не прежний KNOB_ALL4300 отказ: actual current/exclusive VM/actor steps продолжаются после4300, повторяющийся376 marker сам по себе не ошибка. Пользователь сообщает два засчитанных плаката, machine objective count в логе не подтверждён.

Core494 означает selected face clock при stage.tick!=now после отсутствия admitted command prephase. Actual classifier сейчас принимает named FLAGGED_RESTART/FLAGGED_KNOB; FLAGGED_ALL не входит. Это source-correlated cause boundary, не доказательство достаточности простого добавления enum. Нужен весь named family/resource/cursor/notify ownership, а не очередная method whitelist. Бинарный GAME hash лог не пишет; E0297 bundle source correlation сохраняется без ложного exact-loaded claim. Новое damage исправление не могло повлиять на присланный запуск и пользователю пока не выдавалось.

Look4300 frontier имеет bounded user progress, но eyes finish/Stop/notify/numerical pose/full family не приняты. Три save refusals/unsupported FX отдельно. Последующий failed0 после frame failed не означает живой VM. Нет full Training/us_intro. Идентичный VPS420s load/RDP/menu run не повторялся, старые ZIP/download и frozen предложения не менялись.

Technical296/count232/fullattempt69/passnull/frontier86/reject236/geometry118/review206. Следующий шаг: USER-20261210_RUNANIM_FLAGGED_PHASE_FAMILY / P1/P2: новый user log SHAcce032e2c9bfb8210d1c4dfc33a3b424b7bd2f8d2ff5087b8493a4217d1d46f5 содержит два Training initializations: origin750→host7750 и origin16200→host23200, обе logical7000. Actual method12 FLAGGED_ALL/ordinal164/notify runanim из animscripts/run main2480 отказывает в GenericCore494 до mutator: selected face clock и stage.tick!=now; prephase classifier разрешает named только FLAGGED_RESTART/FLAGGED_KNOB, не ALL variants. Воспроизвести реальную GenericInvoke→locomotion/named transaction на original run resources/phase state; проверить связанное семейство FLAGGED_ALL/ALL_RESTART/RESTART/KNOB и stop/root/notify/cursor ownership. Квалифицировать общий command-only prephase без lazy clock advance, удаления494guard, раннего snap или method/actor/mission whitelist. Сохранить phase lease,deep clone,resources,current/final owner,existing named ancestors/notify и refusal atomicity. Changed GAME+relevant plain/ASan, затем одна batch acceptance; не повторять неизменный VPS420s/RDP/menu. E0298 contact damage принят отдельно, legacy trigger2/ceil/native queue-timer integration остаётся pending; не выдавать эту внутреннюю DLL пользователю до исправления его runanim frontier.
