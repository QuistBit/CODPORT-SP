@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
set "CODPORT_BOUNCE_EVIDENCE=%CD%\docs\optimization\native-game-runtime\evidence"
pushd "build\native-game-runtime\iteration-0369" || exit /b 1
native_bounce_probe.exe --cache > CACHE_PLAIN.txt || exit /b 1
native_bounce_probe_asan.exe --cache > CACHE_ASAN.txt || exit /b 1
native_bounce_probe.exe --move > MOVE_PLAIN.txt || exit /b 1
native_bounce_probe_asan.exe --move > MOVE_ASAN.txt || exit /b 1
python "%CODPORT_BOUNCE_EVIDENCE%\iteration-0362\compare_forecast_cache.py" "%CODPORT_BOUNCE_EVIDENCE%\iteration-0340\ACTOR_GRENADE_FORECAST.json" CACHE_PLAIN.txt CACHE_ASAN.txt > CACHE_RECHECK.json || exit /b 1
python "%CODPORT_BOUNCE_EVIDENCE%\iteration-0364\compare_native_grenade_move.py" "%CODPORT_BOUNCE_EVIDENCE%\iteration-0352\RETAIL_LIVE_GRENADE.json" "%CODPORT_BOUNCE_EVIDENCE%\iteration-0363\RETAIL_WATER_IMPACT_ARGS.json" MOVE_PLAIN.txt MOVE_ASAN.txt > MOVE_RECHECK.json || exit /b 1
exit /b 0
