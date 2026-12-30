@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
set "CODPORT_MOVE_ROOT=%CD%"
pushd "build\native-game-runtime\iteration-0364" || exit /b 1
cl /nologo /TC /O2 /W4 /WX /wd4505 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /I"candidate-src\src\game" /Felocation_game_probe.exe location_game_probe.c || exit /b 1
cl /nologo /TC /O1 /W4 /WX /wd4505 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /fsanitize=address /Zi /I"candidate-src\src\game" /Folocation_game_probe_asan.obj /Felocation_game_probe_asan.exe location_game_probe.c || exit /b 1
location_game_probe.exe --move > MOVE_PLAIN.txt || exit /b 1
location_game_probe_asan.exe --move > MOVE_ASAN.txt || exit /b 1
fc /b MOVE_PLAIN.txt MOVE_ASAN.txt >nul || exit /b 1
findstr /c:"PASS native movement refusal, same-rocket reentry, support restoration and link replacement" MOVE_PLAIN.txt >nul || exit /b 1
location_game_probe.exe > GAME_PLAIN.txt || exit /b 1
location_game_probe_asan.exe > GAME_ASAN.txt || exit /b 1
fc /b GAME_PLAIN.txt GAME_ASAN.txt >nul || exit /b 1
location_game_probe.exe --cache > CACHE_PLAIN.txt || exit /b 1
location_game_probe_asan.exe --cache > CACHE_ASAN.txt || exit /b 1
fc /b CACHE_PLAIN.txt CACHE_ASAN.txt >nul || exit /b 1
python "%CODPORT_MOVE_ROOT%\docs\optimization\native-game-runtime\evidence\iteration-0362\compare_forecast_cache.py" "%CODPORT_MOVE_ROOT%\docs\optimization\native-game-runtime\evidence\iteration-0340\ACTOR_GRENADE_FORECAST.json" CACHE_PLAIN.txt CACHE_ASAN.txt > CACHE_MOVE_RECHECK.json || exit /b 1
type GAME_PLAIN.txt
findstr /c:"PASS native movement refusal" MOVE_PLAIN.txt
exit /b 0
