# Client Runtime — состояние восстановления

E0065 / итерация0063: generic mouse actuator позволил естественно продвинуть port Training через три задачи без правок VM/CoD/GSC. Последовательность numeric receipts: objective1 done3/cmd576 → objective2 current4/cmd577 (org4051,−4636,−70); ON/OFF movement → objective2 done3/cmd832 → objective3 current4/cmd834 (org4479,−3434,−50); нормальный подход к воротам → objective3 done3/cmd1570 → objective4 current4/cmd1572 (org4772,−5868,−60). Это не новый original run или полный UserCmd/retail parity. [Доказательства](evidence/iteration-0063/README.md).

Для всех пяти табличек использованы zero-scroll requests `sky.scroll(x,y,scrollX=0,scrollY=0)` без запроса MOUSE1. Actual camera yaw−82→−65 при неизменных integer XYZ4283,−4612,−30 и отсутствии forward markers подтверждает bounded look actuator; отсутствие внутренних button/attack событий или physical hold не измерено. Explicit wheel OFF остаётся обязательным, focus-loss autorelease не заявлен. Следующий шаг — общие jump/posture bindings и нормальная полоса препятствий; повтор первых gates в fresh процессе нужен только для доступа. Prone/jump/weapon, полный Training, save-load, услышанное аудио, original parity, performance и исправление keyboard scan path остаются открытыми.

E0064 / итерация0062: принят только opt-in generic controls-actuator через фиксированный `--test-mouse-controls`, не исправление клавиатуры. Штатный `+exec codport_test_controls.cfg` в fresh private profile/main задаёт wheelup `echo CODPORT_TEST_FORWARD_ON; +forward` как ручную защёлку, wheeldown явный `-forward`, MOUSE3 `viewpos`, MOUSE2 `vstr` toggle `+scores/-scores`. Actual original и port выполнили движение, OFF и открытие/закрытие Mission Objectives. Default без флага сохранён, arbitrary CFG input не добавлен. [Доказательства](evidence/iteration-0062/README.md).

Camera-only integer receipts: original `(4281 -4616 -30):-82`, port `(4283 -4612 -30):-82`; во время ON оба дали `(4346 -4852 -27):-82`. После OFF и трёх dx300 mouse turns по два fresh отсчёта каждого процесса остались `(4346 -4852 -27):179`. Это не body/server position и не полный UserCmd/retail parity; physical hold или focus-loss autorelease не заявлены, explicit OFF обязателен. Два fresh E0064 Training-прогона намеренно не завершали первую задачу; E0063 first-objective evidence сохраняется отдельно. Keyboard scan path, полный Training, услышанное аудио и performance остаются открыты. Mouse-capture source checkpoint948386ad/EXEe406fbfc…8b7f7 и production CoD unchanged; Изменения T launcher отделены как tooling; src merge не выполнялся.

E0063 / итерация0061: реальный mouse-only port Training-прогон прошёл пять табличек и завершил первую look-at задачу. Numeric-only log collector связал native epoch1/GSCstarted750ms и checkpoint `objectives-look-006.json`: command766/index1/state3(done), command767/index2/state4(current). Подтверждено продвижение задачи после реальных Sky drags, не полный keyboard/UserCmd replay или original live parity. Источники CoD/GSC не менялись; mouse-capture test branch948386ad и ENGINE e406fbfc…8b7f7 остаются отдельными без интеграции. [Доказательства](evidence/iteration-0061/README.md).

Проверенный OSK UIA-click W потерял foreground/focus собственной fixture и не дал W receipt; это scoped failure этого пути, не доказательство отсутствия W во всех OSK/input вариантах. OSK закрыта нормально, W fixture300s/exit0. Scan-preserving keyboard input и сопоставимое игровое движение остаются открытыми. Полный Training, услышанное аудио, original live parity и performance этим результатом не принимаются.

E0062 / итерация0060: оригинал и порт прошли NewGame→Regular→дневник→Training3D/Foley/указатели/HUD. В порте сохранены3принятыеDLL и E0060 testEXE `e406fbfc…8b7f7` из отдельной branch948386ad, без merge и изменений production src0fe. Menu observer завершил160samples, затем WinError299 при выгрузке UI DLL: это конец квалифицированного scope, не игровой отказ. Свежий diary observer завершил172samples: первый post-load sample после действия dy+235 показал UI(0,235); reset X подтверждён, Y=0 до действия лишь выведен, не наблюдался. Corrected relative318,230 и zero-delta click закрыли дневник обычным путём `g_playerstart1/cg_norender0/g_playerstart0`. [Доказательства](evidence/iteration-0060/README.md).

Настоящее одиночное Sky W в каждой игре не дало явного displacement, результат INCONCLUSIVE. Отдельный W-only fixture (`CODPORT_FIXTURE_W_WITNESS`, x64/W4/O2,0warnings,8refusals PASS) получил VK87, lParam1/0xC0000001, scan0 наdown/up, queuedmask4→0/async0, receiptgap26340µs, dropped0 при foreground/focus/active. Это подтверждает несовместимость данного input path с port MapKey scan0→key0, но не физическое время удержания, retail internals или все клавиши: раньше измерялся F8, теперь также W. Старый fixture неизменён.

Следующий шаг — штатная Windows OSK через Sky с проверкой на том же W fixture; homemade SendInput и production VK fallback не вводить. Затем продолжить mouse-only objective с пятью указателями после вступления; последующий этап зависит от случайной movement target. Клавиатурный UserCmd и сопоставимое движение остаются открытыми. Повтор menu/audio/lifetime нейтральных тестов не нужен.

E0061/0059: bounded localRDP lifetime60..7200/default180 implemented and actual240s trial PASS (freshSky counter210 at225.688s; selfexit241.3196s/jobclose/reap, no userlogoff). Legacy180/225 and privacy/session guards retained. Helper-only change; server0fe and client948386ad unchanged, no new CoD/Training/speed grant. Next longer paired original/port input and Training checkpoints. [Evidence](evidence/iteration-0059/README.md).

E0060/0058: user-authorized separate client-test [948386ad](https://github.com/QuistBit/CODPORT-SP/commit/948386ad057908868f8ffc695abd0283ed21c415) compiled one ENGINE TU/LINK0diagnostics. Actual capture/clientclip and relative drags drove UI0,0→200,150→429,222 and NewGame skill dialog. Focus-loss/reacquire413samples and nativeAPI4checks PASS. Combined temporary test path only; original input parity, Training/campaign and performance remain open. Server0fe unchanged/no merge. Next boundedRDP lifetime then paired original/port Training checkpoints. [Evidence](evidence/iteration-0058/README.md).

E0059/0057: qualified read-only UI418samples, catcher2/DCmatches/menu37; post-NewGame cursor0,0, late305,0, no item focus/transition. Both journal queues REFUSED truncated, no absence proof. Existing Win32 capture/recenter gates need live diagnosis. Explicit user authorizes separate temporary test branch `test/native-window-mouse-capture` at ae049dd; no integration/campaign/speed grant. [Evidence](evidence/iteration-0057/README.md).

E0058/iteration0056: measured actual owned-window mousemask1→0/48.831ms and F8VK119/scancode0/14.808ms. Port source uses scan bits, index0→key0; original semantics unknown. Native UI DLL path/hash confirmed; simple centerclick didnotactivate menu. Next live engine/UI dispatch/focus/cursor witness, no blindclick or production workaround. Src0fe unchanged, no campaign/inputreplay/performance grant. [Evidence](evidence/iteration-0056/README.md).

E0057/iteration0055: ordinary local headlessRDP maintained existing session2, actual Sky frames and original menu/Miles worked without externalRDP; real CABLE PCM remained available after disconnect. Native job/privacy guards8cases PASS, all production/resource pins unchanged. One quickNewGame click had no transition; rawRDP exporter0BMP remains UNVERIFIED. No Training/campaign/input/performance grant. [Evidence](evidence/iteration-0055/README.md).

E0056/iteration0054: signed VB-CABLE installed/Started, actual retail menu and Miles sound init observed under active RDP/Remote Audio. After parent disconnect, WinMM0/capture0x80070057 remain; persistent desktop/audio acceptance withheld. VDD signed package only inspected; loopback TCP and disabled child-session API preflight accepted, no new RDP session created. Next bounded documented child-session/framebuffer/server-audio trial; no production client/renderer changes or gameplay/speed grant. [Evidence](evidence/iteration-0054/README.md).

**E0055 /0053 update.** Own debugdump captured AV/context, notthepriornondebugCPPtype; knownGL_EXTENSIONS spanreaches writableboundary. Evidence-based explicit childMesa year2005 profile leaves GL4.6/requiredchecks active and permits normaloriginal rendererInit/shadersfinish; nextMiles waveOutOpen failure with0outputdevices andWTSDisconnected. Noaudio/display/OSbypass, nooriginalmenu/gamegrant. Production0fe unchanged. [Evidence](evidence/iteration-0053/README.md).

**E0054 /0052 update.** Пара app-local PE32MesaDLL проверена поarchive/PE/imports и фактическимloadedhashes. Bothoriginal/port reached llvmpipeOpenGL4.6; original thenE06D7363 beforemenu, throwingcallerunknown. Portmainmenu capturedafterforegroundactivation; Down/clicks didnottransition, no reliableinput/gameplay grant. WTSActive/capture succeeded thistrial. Production0fe unchanged, no systemdriver/source/Steam/GSC changes. [Results](evidence/iteration-0052/README.md).

**E0053 /0051 update.** Child-only Steam directory PATH снял Failed to find Steam; actual Steam.dll hash+unchanged inputs подтверждены. Retail system GDI Generic1.1 rejected required graphics features доmenu. Current display session WTSDisconnected, screenshots CreateForMonitor0x80070057; новых визуальных/input checkpoints нет. Source0fe unchanged. [Evidence](evidence/iteration-0051/README.md).

E0052 /итерация0050, parent `ac040d6976a21f0e5a161455aca7eb6d6a22317c`. Базовая source identity этой рабочей копии `0fe962e5eb7495f8727f177ddc42b0a228895658`. Производственных клиентских изменений в этой итерации нет. Это индекс существующих результатов и открытых проверок, не новый аудит и не описание актуальной независимой ветки Steam Deck.

Перед первой production правкой создать отдельную собственную клиентскую branch/worktree, записать согласованный base SHA, актуальный источник клиентской реконструкции и пересечения интерфейсов. Текущую `optimization/native-game-runtime` использовать для сервера, документации и независимого стенда. Чужую клиентскую ветку не менять/не объединять. Совместные ENGINE/CGAME/DObj изменения — отдельный интеграционный патч. [Регламент](CAMPAIGN_RESTORATION.md).

Существующие исследования: [NATIVE_CLIENT_RUNTIME](../NATIVE_CLIENT_RUNTIME.md), [CLIENT_ARCHITECTURE_AUDIT](../CLIENT_ARCHITECTURE_AUDIT.md), [pacing experiment](../evidence/native-client-runtime/pacing/README.md), [clock evidence](../evidence/native-client-runtime/clock/README.md). Они уже содержат original x86 clock/partial-frame witnesses, rejected/experimental pacing и условия epoch/snapshot integration. Не считать их заново выполненными и не повторять rejected scheduler без новых доказательств. Полное исходное прохождение в архиве не является свежим подтверждением нынешней сборки.

| Направление | Текущая опора в порте | Статус нового этапа / условие приёмки |
|---|---|---|
| Кадровый цикл | `src/client/cl_main.c:1967`, CL_Frame | PARTIAL: есть предыдущее исследование; актуальная paired original/port sequence не снята |
| Client/server clocks | существующий clock audit, `src/server/sv_main.c` | PARTIAL: epoch/first snapshot/reliable/pause/restart требуют совместной проверки |
| UserCmd | `src/client/cl_input.c:623`, CL_CreateCmd; :913 CL_SendCmd | UNVERIFIED parity: зафиксировать input→command time/buttons/angles/origin |
| Мышь/клавиатура | `src/client/cl_input.c:485`, `src/win32/win_input.c` | PARTIAL: E0062 bounded menu/diary mouse path принят; W/F8 Sky scan0 несовместим с MapKey, keyboard/UserCmd parity открыта |
| Prediction | `src/cgame/cg_predict.c:547` | PARTIAL: существующая реализация; численная paired проверка epoch/collision/stances открыта |
| PlayerState interpolation | `src/cgame/cg_predict.c` | UNVERIFIED original parity; контролировать command/snapshot A/B и teleport/restart |
| Entity snapshots | `src/client/cl_parse.c`, CG snapshot consumers | UNVERIFIED: времена/поколения/animation order, не только изображение |
| Камера/углы | `src/cgame/cg_view.c:1182`, CG_CalcViewValues | PARTIAL source: сравнить coordinate/angle sequences, interpolation и stances |
| Sway/bob оружия/камеры | `src/cgame/cg_cod1_sway.h`, cg_view | UNVERIFIED полного original behavior, существующие механизмы сохранять |
| Смена стоек | player movement + cg_view | UNVERIFIED timeline/collision/viewheight parity |
| Client/server animation sync | CG frame, snapshots, DObj contracts | UNVERIFIED: native pose/time/events/reentry и owner boundaries |
| Регулярные микрорывки | существующие pacing/clock traces | OPEN: rejected варианты не принимать по average FPS |
| FPS limits | существующие pacing experiments | UNVERIFIED для текущей сборки/оборудования; software FPS не hardware acceptance |

- [x] Ограниченный original/port mouse menu/diary→Training3D path и capture E0062; это не полный input replay.
- [ ] Scan-preserving keyboard input и сопоставимое движение original/port.
- [ ] Координаты/углы/timestamps/state sequences для одинаковых checkpoints.
- [ ] Restart/load/pause/reliable/epoch и первый snapshot.
- [ ] Стоя/пригнувшись/лёжа, движение/поворот, weapon bob/idle и transitions.
- [ ] Разные frame limits на соответствующем устройстве; сохранять server50мс/20Гц.
- [ ] Compile + затронутые regression suites + gameplay перед интеграцией.

Ближайшая зависимость — scan-preserving P0 keyboard input и первые Training objectives. Этот документ не блокирует независимую серверную работу. E0062 расширяет наблюдение до настоящего menu/diary/startup path, но не закрывает correctness клиента или всей кампании.
