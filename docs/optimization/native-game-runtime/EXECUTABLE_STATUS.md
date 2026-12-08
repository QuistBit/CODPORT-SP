# Native executable status

**E0204/0202 — actual bootstrap data contract, pending native layout/ownership integration.** Qualified actual original UI API negotiation and initialization call order, the shared160-byte renderer metadata copy and16-bit interned client configuration-string references. The port uses a7268-byte renderer record and copied integer-offset gameState strings. These are concrete data/ownership boundaries; no version-only or layout-cast repair was accepted. [evidence/contract/limits](evidence/iteration-0202/README.md) Original complete UI gate/init order, CG0noarg consumer/metadata/configstring2/versioncod-sp statically traced.49groups/config plain+hostASan pass. Native160byte record width132/height136 versus current7268/7236/7240; current copied-state/bounds/2560slots and distinct UI4/state44 compatibility gates retained. Original string16bit ID/current pool+8ID+4 reader is not allocator/refcount/lifetime proof. No source/name/ABI/client frame change; full native module/game acceptance pending. Next actual common configstring producer/ownership; E0202 module hashes/E0185/OFF sound intact.

**E0203/0201 — original loader and entry contract, P9M1A component-qualified.** Qualified the actual original native DLL loader, three dllEntry setters and selected vmMain dispatch arguments. Its core path/export/bind/refusal order matches the tested port loader core; matching export names still do not imply ABI compatibility. Actual original UI query returns6 while current port returns4. No production constant/name/ABI change accepted. [evidence/contract/limits](evidence/iteration-0201/README.md) Actual constructor names game/cgame/ui; path/export/publish/bind/refusal order98cases plain+hostASan. Plain three real setters, originalUI6/port4 and6real dispatch argument groups pass. CG0forwardsnone versus port init2, CG3forwards6 versus port draw/host metadata; UI1forwardsnone versus port boolean. Internal register calling conventions do not alter the external cdecl integer boundary. Full syscall/init/lifecycle/frame semantics/native names/metadata unaccepted; no constant/name/source change. E0202 four-module165dep build and E0185/archives/OFF sound unchanged.

**E0202/0200 — P9M0 prerequisite closed; native names/loader contract next.** Closed the two active CG implicit-declaration boundaries with the exact existing static predicate prototype and unchanged shared sibling-path helper. Current and pinned541A caller graphs now have the real helper body; no snapshot/mapping, numerical algorithm, routing, wire type or actor ownership guard changed. [evidence/limits](evidence/iteration-0200/README.md) Exact static int(const entityState_t*) prototype and original sibling-path signature/body, no exported syscall/wire/layout change. Fresh4module165dep/export build zeroC4013, actual current/pinned callers and routing/R49 plain+ASan PASS. Matching dllEntry/vmMain exports do not prove retail module ABI; P9M1 loader/name/init/unload/argument contract remains IN_PROGRESS. OFF sound already qualified same closure and stays separate; user artifacts unchanged. Full DObj/client/game/Training acceptance pending.

**E0201/0199 — P9 console filename owner.** Actual common owner/failure output now console.log; supported tools use canonical-first/legacy-read fallback and reset polling cursor. [evidence/limits](evidence/iteration-0199/README.md) Native buffering/async/flush/FS base-home-search/flags retained.9groups/config ASan/reader blocks/10Python compile/fresh4modules165deps/exports PASS; two unchanged baseline CG declaration warnings recorded, no full CG/game ABI acceptance. GAME/user archives/OFF sound unchanged; original whole logging/output/config/native module names/GUI/save/campaign still pending.

**E0055 /0053 update.** Own debugdump captured AV/context, notthepriornondebugCPPtype; knownGL_EXTENSIONS spanreaches writableboundary. Evidence-based explicit childMesa year2005 profile leaves GL4.6/requiredchecks active and permits normaloriginal rendererInit/shadersfinish; nextMiles waveOutOpen failure with0outputdevices andWTSDisconnected. Noaudio/display/OSbypass, nooriginalmenu/gamegrant. Production0fe unchanged. [Evidence](evidence/iteration-0053/README.md).

**E0054 /0052 update.** Пара app-local PE32MesaDLL проверена поarchive/PE/imports и фактическимloadedhashes. Bothoriginal/port reached llvmpipeOpenGL4.6; original thenE06D7363 beforemenu, throwingcallerunknown. Portmainmenu capturedafterforegroundactivation; Down/clicks didnottransition, no reliableinput/gameplay grant. WTSActive/capture succeeded thistrial. Production0fe unchanged, no systemdriver/source/Steam/GSC changes. [Results](evidence/iteration-0052/README.md).

**E0053 /0051 update.** Child-only Steam directory PATH снял Failed to find Steam; actual Steam.dll hash+unchanged inputs подтверждены. Retail system GDI Generic1.1 rejected required graphics features доmenu. Current display session WTSDisconnected, screenshots CreateForMonitor0x80070057; новых визуальных/input checkpoints нет. Source0fe unchanged. [Evidence](evidence/iteration-0051/README.md).

Дата:4 декабря2026; E0052 / iteration0050. Parent `ac040d6976a21f0e5a161455aca7eb6d6a22317c`, производственный src-tree `0fe962e5eb7495f8727f177ddc42b0a228895658` без изменений. Это baseline/карта оставшейся работы, не приёмка P9.

Цель — собственный `CoDSP.exe` с оригинально согласованной загрузкой модулей, метаданными, конфигурацией и поведением. Переименование не является реализацией. Retail-подписи не копировать; порт явно идентифицировать как reconstructed build.

| Область | Статус | Подтверждённое состояние / проверка |
|---|---|---|
| EXE/target | MISMATCH | `tools/windows-x86.json:724` выдаёт `WolfSP.exe`; целевой `CoDSP.exe` ещё не реализован |
| GAME target | MISMATCH | `tools/windows-x86.json:1336`: `qagamex86.dll`; server `VM_Create("qagame",...)` в `src/server/sv_game.c:1160`; целевой `gamex86.dll` требует loader/ABI этапа |
| CGAME/UI names | PARTIAL | `cgamex86.dll`/`uix86.dll` совпадают именами; это не подтверждает ABI |
| Game window title | PARTIAL | `src/win32/resource.h:33` / `win_glimp.c:618`: Call of Duty; окно наблюдалось E0051; retail window/metadata parity не проверена |
| Icon | MISMATCH | `src/win32/winquake.rc:56` использует `qe3.ico`; оригинальная иконка/права распространения не исследованы |
| PE metadata/version | UNVERIFIED | Сохранены disk PE metadata/hashes обеих сборок; полный version resources/подписи/manifest не сопоставлены |
| Version strings / user text | PARTIAL | В consumer diagnostics ещё встречается WolfSP.exe; единый аудит пользовательских строк открыт |
| Packaging / clean installation | UNVERIFIED | E0051 использовал отдельные runtime/profile paths; запуск порта из original directory не принимался |

[PE metadata](evidence/iteration-0050/compatibility-pe-metadata.json) фиксирует x86 PE32 и экспорты без коммерческих бинарников. [ABI](MODULE_ABI_STATUS.md), [конфигурация](CONFIG_STATUS.md), [VFS](FILESYSTEM_STATUS.md) имеют самостоятельные критерии.

- [ ] CoDSP target + loader module naming согласованы с оригинальными точками входа.
- [ ] Экспорты, syscall ABI, arguments/results, init/shutdown/unload сопоставлены.
- [ ] Иконка, version/PE metadata и пользовательские строки проверены; retail подписи не имитируются.
- [ ] Сборка и все инструменты используют новые пути без потери ранее принятых оптимизаций.
- [ ] console.log, чистый original default.cfg, сохранение настроек и оригинальные menu consumers работают.
- [ ] Training полностью завершён с переходом в us_intro; остальные отличия документированы.

Изменения ENGINE/loader/renderer/client выполняются отдельной клиентской/интеграционной веткой после устойчивого server checkpoint. Автоматического merge/rebase нет. Следующий шаг P9: сравнить реальный retail module entry/syscall contract с текущим `VM_Create`/`Sys_LoadDll`, составить связный патч целевого naming и инструментов; cosmetic rename не принимать.
