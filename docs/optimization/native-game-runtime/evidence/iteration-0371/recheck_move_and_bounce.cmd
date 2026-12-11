@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
set "CODPORT_TERMINAL_EVIDENCE=%CD%\docs\optimization\native-game-runtime\evidence"
pushd "build\native-game-runtime\iteration-0371" || exit /b 1
terminal_probe.exe --move > MOVE_TERMINAL_PLAIN.txt || exit /b 1
terminal_probe_asan.exe --move > MOVE_TERMINAL_ASAN.txt || exit /b 1
terminal_probe.exe --bounce > BOUNCE_TERMINAL_PLAIN.txt || exit /b 1
terminal_probe_asan.exe --bounce > BOUNCE_TERMINAL_ASAN.txt || exit /b 1
python "%CODPORT_TERMINAL_EVIDENCE%\iteration-0364\compare_native_grenade_move.py" "%CODPORT_TERMINAL_EVIDENCE%\iteration-0352\RETAIL_LIVE_GRENADE.json" "%CODPORT_TERMINAL_EVIDENCE%\iteration-0363\RETAIL_WATER_IMPACT_ARGS.json" MOVE_TERMINAL_PLAIN.txt MOVE_TERMINAL_ASAN.txt > MOVE_RECHECK.json || exit /b 1
python "%CODPORT_TERMINAL_EVIDENCE%\iteration-0369\compare_native_bounce.py" "%CODPORT_TERMINAL_EVIDENCE%\iteration-0369\RETAIL_LIVE_BOUNCE.json" BOUNCE_TERMINAL_PLAIN.txt BOUNCE_TERMINAL_ASAN.txt > BOUNCE_RECHECK.json || exit /b 1
exit /b 0
