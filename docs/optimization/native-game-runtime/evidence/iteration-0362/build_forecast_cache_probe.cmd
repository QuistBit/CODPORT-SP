@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul
if errorlevel 1 exit /b %errorlevel%
pushd "build\native-game-runtime\iteration-0362"
cl /nologo /TC /O2 /W4 /WX /wd4505 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /I"candidate-src\src\game" /Felocation_game_probe.exe location_game_probe.c
if errorlevel 1 exit /b 1
cl /nologo /TC /O1 /W4 /WX /wd4505 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /fsanitize=address /Zi /I"candidate-src\src\game" /Folocation_game_probe_asan.obj /Felocation_game_probe_asan.exe location_game_probe.c
if errorlevel 1 exit /b 1
location_game_probe.exe --cache > CACHE_PLAIN.txt || exit /b 1
location_game_probe_asan.exe --cache > CACHE_ASAN.txt || exit /b 1
fc /b CACHE_PLAIN.txt CACHE_ASAN.txt >nul || exit /b 1
type CACHE_PLAIN.txt
exit /b 0
