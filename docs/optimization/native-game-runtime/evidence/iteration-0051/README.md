# E0053 / iteration0051 — Steam discovery and input environment

Принят child-only Steam discovery fix без изменения production кода. Parent1d3e382, src-tree0fe962e5eb7495f8727f177ddc42b0a228895658 unchanged; accepted optimizations preserved. [План](acceptance-plan.json), [итог](runtime-result.json), [original](original-executed.json), [port](port-executed.json).

Текущий launcher --steam-dir принимает только originalcase, pins Steam.exe/Steam.dll, допускает clientx64 с bridge/gamex86, prefix PATH передаёт толькоchild. Полный env/account data не сериализуются. Actual installed Steam.dll loaded, прежний Failed to find Steam снят; original далее rejected GDI Generic1.1 requiredfeatures доmenu. Exact missing extension gate не установлен. Own stop/reap послеdiagnosis, originalselectedfiles/16PK3/runtimecopies/Steam inputs unchanged. Retail privateconsole.log создаётся, userconfigs отсутствуют на этойраннейгранице; fullVFS/config/save parity этим не доказана.

```powershell
python tools/automation/native_campaign_runtime.py --go --experiment E0053 --case original --steam-dir 'C:\Program Files (x86)\Steam' --menu --seconds 240 --out build/native-campaign-runtime/NEW-original-steam-menu
python tools/automation/native_campaign_runtime.py --go --experiment E0053 --case port --map training --seconds 900 --out build/native-campaign-runtime/NEW-port-training
```

Output must be fresh. Launches sequential under mutex. Применённые точныеcommands/+set иbuildbinary/sourcepins внутриreceipts; port env не получает Steam prefix. Wholeprocess CPU/wall/memory не GAMEtick/rendererFPS benchmark. Повторная production сборка не нужна; exactE0050fourmodules reused. Source/API audit не является выполненной input regression.

Port создал window/загрузил3modules+GL. Screenshotfailed CreateForMonitor0x80070057; read-only WTSConnectState query: ownsession2, WTSDisconnected. Ни один key/mouse input не отправлен, нового кадра/checkpoint/campaign принятия нет. [Input route audit](input-route-audit.json): Sky autoactivates targets, отдельное activate не доказано исправлением; press_key не даёт hold/down/up API. При active display следующий bounded keyboard proof — observed scene/Escape/menu/Escape/scene; не подменять движение teleport/skip/editGSC.

[Steam audit](steam-discovery-audit.json), [environment validation/probe](runtime-environment-validation.json), exactpreviousV2 и ошибочный preflightcandidate сохранены. Первый новый preflight ошибочно требовал PE32 Steam.exe и отказал доoutput/launch. Исправлен client/bridge contract, current readonlyplans и benign-child envpolicy PASS; actual game receipts относятся к текущемуtoolSHA. [Port QGL diagnostic path boundary](driver-load-boundary.json) отличает printedlibName от actualLoadLibraryarg; actualDLL inventory обязателен.

Обоснование child PATH: [Microsoft DLL search order](https://learn.microsoft.com/en-us/windows/win32/dlls/dynamic-link-library-search-order) включает PATH в стандартный поиск непакетного приложения; точный dynamic site packedretailstub не установлен. Успех именно текущего runtime подтверждён actualSteamDLL и последующим GLlog, не современнымSteamAPI описанием.

Следующий NCR-010D: [первичный portable CPU WGL candidate](software-gl-next-step.json), x86MSVCMesa, publishedrelease digest ещё не localdownload verification. Архив НЕ скачан/исполнен, системные драйверы НЕ заменялись. Проверить guestISA/dependencies/app-local load и фактическуюretailcapability. Для visual/input требуется пригодный activeRDP/display; независимуюenvironment/сервернуюработу продолжать. CAMPAIGN/P9/Training→us_intro открыты.

Rawlogs/resources/privatecopies не публикуются, only metadata/hashes и authored tools. AutomationACTIVE30мин.
