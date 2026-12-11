@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd "build\native-game-runtime\iteration-0369" || exit /b 1
cl /nologo /TC /O2 /W4 /WX /wd4505 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /I"candidate-src\src\game" /Fenative_bounce_probe.exe location_game_probe.c || exit /b 1
cl /nologo /TC /O1 /W4 /WX /wd4505 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /fsanitize=address /Zi /I"candidate-src\src\game" /Fonative_bounce_probe_asan.obj /Fenative_bounce_probe_asan.exe location_game_probe.c || exit /b 1
native_bounce_probe.exe --bounce > BOUNCE_PLAIN.txt || exit /b 1
native_bounce_probe_asan.exe --bounce > BOUNCE_ASAN.txt || exit /b 1
fc /b BOUNCE_PLAIN.txt BOUNCE_ASAN.txt >nul || exit /b 1
findstr /c:"PASS native bounce RNG, stale target, physical clock and same-missile reentry" BOUNCE_PLAIN.txt || exit /b 1
exit /b 0
