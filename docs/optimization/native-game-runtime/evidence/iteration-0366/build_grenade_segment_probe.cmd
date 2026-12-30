@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd "build\native-game-runtime\iteration-0366" || exit /b 1
cl /nologo /TC /O2 /W4 /WX /wd4505 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /I"candidate-src\src\game" /Fegrenade_segment_probe.exe grenade_segment_probe.c || exit /b 1
cl /nologo /TC /O1 /W4 /WX /wd4505 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /fsanitize=address /Zi /I"candidate-src\src\game" /Fogrenade_segment_probe_asan.obj /Fegrenade_segment_probe_asan.exe grenade_segment_probe.c || exit /b 1
grenade_segment_probe.exe > SEGMENT_PLAIN.txt || exit /b 1
grenade_segment_probe_asan.exe > SEGMENT_ASAN.txt || exit /b 1
fc /b SEGMENT_PLAIN.txt SEGMENT_ASAN.txt >nul || exit /b 1
findstr /c:"PASS native segment lifetime refusals, integer deadline, expiry and rearm" SEGMENT_PLAIN.txt || exit /b 1
exit /b 0
