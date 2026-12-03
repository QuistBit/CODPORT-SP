# E0035 — review isolated ENGINE / observer launcher

Read-only review для parent `6cf792c2a629955c5f2fb43f70b947c186f3d9b2`, production src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a`. В этом review не запускались ENGINE, сборка или native tests. Ниже — проект и source-derived ограничения, не runtime acceptance. [Pre-native protocol](acceptance.md)

## Изолированная загрузка DLL

[Sys_LoadDll](../../../../../src/win32/win_main.c#L539) сначала безусловно вызывает `LoadLibrary("qagamex86.dll")`. Только при неудаче пробует `fs_basepath/fs_game`, затем `fs_cdpath/fs_game`; `fs_homepath` не является отдельным DLL search branch. Поэтому DLL только в `profile/main` не гарантирует выбор observer, если application directory уже содержит accepted GAME. Нужен новый private runtime directory с копией verified `WolfSP.exe` и observer под точным именем `qagamex86.dll`, а также `cwd` в этом runtime directory. Accepted bin и retail installation не меняются.

Отдельный новый `profile/main` содержит только generated CFG/logs. Задаются `dedicated=1`, `vm_game=0`, `fs_basepath=profile`, `fs_homepath=profile`, `fs_game=main`, `fs_cdpath` равен retail installation **над** `Main`, не самому `Main`. PK3 остаются read-only в Steam. В existing launcher output обязан быть вне runtime и retail; fresh output создаётся с `exist_ok=False`. Все command arguments передаются списком, ANSI command line без EXE должна быть меньше 1024 bytes. [Existing launcher](../../../../../tools/tests/run_native_game_probe.py#L69) · [Existing private-copy precedent](../../../../../tools/tests/actor_owner_observer/capture.py#L205)

E0029 binary readback выполнен статическим Python PE parsing, без запуска бинарных файлов. PE32 machine обоих modules — `0x14c`.

| E0029 input | Bytes | SHA256 | Import DLLs |
|---|---:|---|---|
| WolfSP.exe | 1985536 | `aaefc5c664582f00ec45a274bbf694e73d73eb4d925a4e2fac20c1b9d14ea75e` | WINMM, WSOCK32, KERNEL32, USER32, GDI32, ADVAPI32, SHELL32, ole32 |
| qagamex86.dll control | 3973120 | `003b66342c7d230549c16b6f8d50f580402c354c64a76b173c143b5c8b14799d` | KERNEL32 |

Observer получит собственный raw SHA, map и import/export readback. Accepted E0029 DLL экспортирует только `dllEntry` и `vmMain`. [Build pins](../iteration-0027/build-manifest.json) · [Executed graph receipt](../iteration-0027/graph-smoke.json)

`OpenAL32.dll` отсутствует в import tables. Client audio динамически загружает именно `soft_oal.dll` из EXE directory через [snd_al_lab.cpp](../../../../../src/client/snd_al_lab.cpp#L76). При `dedicated=1` [Com_Init](../../../../../src/qcommon/common.c#L2215) пропускает CL_Init; [CL_StartHunkUsers](../../../../../src/client/cl_main.c#L2339) возвращается без active client. E0029 graph runtime действительно не содержал `soft_oal.dll` и завершил accepted bounded graph. Для этого domain достаточно EXE + intended GAME DLL; cgame/UI/audio не являются новой обязательной dependency. Это не вывод о graphical/client launch. System DLL bytes и implicit CRT нельзя считать individually pinned только по именам imports.

## ABI и normal forwarding

[VM_Create](../../../../../src/qcommon/vm.c#L496) выбирает native DLL при `vm_game=0`; неудача loader может перейти к QVM. Следовательно, exit 0 или graph text без уникального observer receipt не доказывают запуск intended DLL. Отдельно проверяются staged DLL SHA, PE exports и observer build identity в console.

Original [vmMain](../../../../../src/game/g_main.c#L310) имеет command плюс семь int arguments, x86 default C calling convention. Без изменения 60 GAME objects можно link observer с test-only DEF alias `vmMain=ObserverVmMain`, оставив original `vmMain` внутренним вызываемым symbol. Original [dllEntry](../../../../../src/game/g_syscalls.c#L43) и настоящий syscall gateway сохраняются. Link map должен связать observer export, original vmMain с `g_main.obj` и dllEntry с `g_syscalls.obj`; две экспортированные функции и все reused object hashes проверяются. Это design option, фактическое имя wrapper/DEF задаёт frozen build recipe. [Original export list](../../../../../src/game/game.def)

Wrapper передаёт original command, все семь arguments и return value ровно один раз для normal calls. Особенно важны `GAME_COD1_STATE_ABI` и обычные initialization/shutdown/frame calls. [ENGINE ABI handshake](../../../../../src/server/sv_game.c#L1064) сам отвергает несовместимый GAME. Observer не заменяет эти ответы и не создаёт Ready/lease/provider state.

Для private console command нужна проверка имени через actual `trap_Argv`. Это добавляет read-only trap перед normal ConsoleCommand и не даёт обещать идентичный syscall trace. У normal console route проверяются forwarding arguments/return, отсутствие state writes и ровно один вызов original body. Дополнительный Argv read явно допустим протоколом. ENGINE вызывает GAME console route только при `SS_GAME`, предварительно выполняя `SV_FinishFrameSlice`; sampling не следует считать произвольной mid-frame остановкой. [SV_GameCommand](../../../../../src/server/sv_game.c#L1176) · [Production console dispatch](../../../../../src/game/g_svcmds.c#L445)

## General pre-spmap profile и Training carryover

Нельзя просто выполнить [training_player.cfg](../../../../../main/training_player.cfg) и заменить root. Он включает Carbine/Grenades/Opening/Finale/Turret/Moody/Rigs. В dedicated lane [campaign owner admission](../../../../../src/game/gsc_host/g_cod1_campaign_owner47.h#L38) не выдаёт normal native campaign profile, поэтому legacy feature reads видят реальные cvars. В [GscTestInitPhase](../../../../../src/game/gsc_host/g_cod1_gsc_test.c#L1324) Carbine=1 допускает ограниченный перечень Training/test roots. `maps/burnville.gsc` туда не входит и получает ранний `R222 carbine requires explicit entry...`.

Для одинакового general attempt обеих карт предлагается отдельный generated CFG, без `exec training_player.cfg`. Все 23 features заданы явно до `spmap`; root отдельно равен `maps/<map>.gsc`.

| Группа | Exact settings |
|---|---|
| Direct graph gates | `g_cod1GscTest=1`, `g_cod1GscEntityTest=43`, `g_cod1GscActorPrefix=1`, `g_cod1GscBspConstruct=1`, `g_cod1GscGraphStartup=2`, `g_cod1GscClientStartup=0` |
| Existing placed-constructor scope | `g_cod1GscNativeThreads=1`, `g_cod1GscPlacedInit=1`, `g_cod1GscPlacedCurrentState=1`, `g_cod1GscPlacedCohort=1` |
| General public capabilities | `g_cod1GscAiArrays=1`, `g_cod1GscDeleteTransactions=1`, `g_cod1GscScriptSound=1`, `g_cod1GscStreamedVoice=1`, `g_cod1GscSoundNotify=1`, `g_cod1GscLoadedCaptions=1` |
| Explicit Training-only off | `g_cod1GscTrainingOpening=0`, `g_cod1GscTrainingFinale=0`, `g_cod1GscTrainingGrenades=0`, `g_cod1GscTrainingCarbine=0`, `g_cod1GscR232Turret=0`, `g_cod1GscMoodyCharacter=0`, `g_cod1GscTrainingRigs=0` |

Также явно задаются `dedicated=1`, `g_cod1CampaignProfile=0`, `developer_script=0`, `sv_fps=20`; native animation/DObj selectors, если нужны наблюдателю, фиксируются отдельно как входы, не выводятся из E0029 defaults. Не изменяются simulation cadence или private flags.

Direct graph requirements следуют из [graph selection](../../../../../src/game/gsc_host/g_cod1_gsc_test.c#L1884). Четыре placed selectors сохраняют существующий constructor scope, а не являются доказанным минимальным набором для всех карт. [Bootstrap host](../../../../../src/game/gsc_host/g_cod1_actor_bootstrap_host.inc#L723) связывает placed-init/state/cohort; [placed resource boundary](../../../../../src/game/gsc_host/g_cod1_gsc_test.c#L2123) требует NativeThreads+PlacedInit при PlacedCurrentState. AI array admission следует из ActorPrefix даже без отдельного selector; Delete и sound/caption settings — явные general extensions, не обязательные bare graph gates. TrainingRigs=0 отключает специальную namespace/rig branch, не заменяет её fake resources.

Это source-justified attempt, **не гарантия**, что original Training или Burnville root пройдёт full preflight с выключенными Training capabilities. Все фактические refusals сохраняются без скрытого возврата Training-only flags. [Early capture](../../../../../src/game/gsc_host/g_cod1_early_program_handoff.inc#L2) удерживает map/root/features; изменение их после `spmap` нарушает configuration owner. Fresh process на каждую карту исключает cvar carryover между runs, но не доказывает настоящий переход карты.

## Конечные проверки и допустимый результат

До runtime проверяются PE32/export/DEF/link-symbol owners, все reused GAME object/source/header bindings, новый observer source/recipe/DLL и intended runtime copies. Отрицательные input checks должны отвергать wrong-architecture, altered EXE/DLL, missing export/build identity, missing PK3/root и output внутри input directories. Невалидный payload не считается загруженным нужным модулем только из-за естественного exit 0.

Для receipt validator нужны missing/duplicate/reordered/wrong-type fields, wrong map/build/schema, inconsistent counts и ложный positive lease/provider при отказавшем public API. Malformed private command не должен стать success receipt. Unknown normal console command обязан пройти в original GAME, с оговорённым extra Argv read. Никакой fake player, Reserve/initializer/model loader или private state write ради положительного observation не допускается.

Каждый actual run сохраняет exact command/cwd/config, hashes runtime copies, оригинальных PK3, stdout/stderr/console, native exit, watchdog status и process CPU/wall/WS/pagefile. Watchdog обязан kill/reap только owned child; forced completion не accepted bootstrap. Read/query state проверяется в заявленном extent before/after, а не объявляется whole GAME memory equality.

E0029 Training reference дал graph receipt 1 / 199 nodes / 2234 links / 20 BeginRefs и target_status 2, затем прежний `maps/_load:51` continuation refusal. Это reference одного profile, не обязательные числа Burnville или нового general profile. `cod1_graph_check` ищет literal target `auto504`; его status не является общей оценкой произвольной карты. Exit 0, commands_completed, observer loaded, public allocation validity, graph publication и Session start — отдельные признаки. Нельзя объявлять graph успех при одном присутствии command marker. [Graph command source](../../../../../src/game/gsc_host/g_cod1_gsc_test.c#L2094)

First-map verified observer плюс exact unsupported second-map path может дать bounded boundary proof по pre-native protocol. Но этот launcher review сам ничего не принимает. Warm provider/cost, full campaign/player lifecycle, started Session, full active tick и gameplay остаются отдельными задачами. Process metrics включают startup/loading/observation/shutdown и не являются handler CPU или ускорением.
