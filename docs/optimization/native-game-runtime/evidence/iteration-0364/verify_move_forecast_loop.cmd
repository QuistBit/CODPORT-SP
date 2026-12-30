@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
set "CODPORT_MOVE_ROOT=%CD%"
pushd "build\native-game-runtime\iteration-0364" || exit /b 1
set "CODPORT_REFERENCE=%CODPORT_MOVE_ROOT%\docs\optimization\native-game-runtime\evidence\iteration-0361"
python "%CODPORT_REFERENCE%\compare_forecast_loop.py" "%CODPORT_REFERENCE%\RETAIL_FORECAST_LOOP.json" location_game_probe.exe > FORECAST_PLAIN.txt || exit /b 1
python "%CODPORT_REFERENCE%\compare_forecast_loop.py" "%CODPORT_REFERENCE%\RETAIL_FORECAST_LOOP.json" location_game_probe_asan.exe > FORECAST_ASAN.txt || exit /b 1
fc /b FORECAST_PLAIN.txt FORECAST_ASAN.txt >nul || exit /b 1
type FORECAST_PLAIN.txt
exit /b 0
