@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
set "CODPORT_RETRACE_ROOT=%CD%"
pushd "build\native-game-runtime\iteration-0363" || exit /b 1
location_game_probe.exe --cache > CACHE_PLAIN.txt || exit /b 1
location_game_probe_asan.exe --cache > CACHE_ASAN.txt || exit /b 1
python "%CODPORT_RETRACE_ROOT%\docs\optimization\native-game-runtime\evidence\iteration-0362\compare_forecast_cache.py" "%CODPORT_RETRACE_ROOT%\docs\optimization\native-game-runtime\evidence\iteration-0340\ACTOR_GRENADE_FORECAST.json" CACHE_PLAIN.txt CACHE_ASAN.txt > RETAIL_FORECAST_CACHE.json || exit /b 1
exit /b 0
