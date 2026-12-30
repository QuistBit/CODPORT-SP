@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd "build\native-game-runtime\iteration-0368" || exit /b 1
cl /nologo /TC /O2 /W4 /WX /wd4505 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /I"candidate-src\src\game" /Feterminal_brush_probe.exe terminal_brush_probe.c || exit /b 1
cl /nologo /TC /O1 /W4 /WX /wd4505 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /fsanitize=address /Zi /I"candidate-src\src\game" /Foterminal_brush_probe_asan.obj /Feterminal_brush_probe_asan.exe terminal_brush_probe.c || exit /b 1
terminal_brush_probe.exe > SEGMENT_PLAIN.txt || exit /b 1
terminal_brush_probe_asan.exe > SEGMENT_ASAN.txt || exit /b 1
fc /b SEGMENT_PLAIN.txt SEGMENT_ASAN.txt >nul || exit /b 1
terminal_brush_probe.exe --impact > BRUSH_PLAIN.txt || exit /b 1
terminal_brush_probe_asan.exe --impact > BRUSH_ASAN.txt || exit /b 1
fc /b BRUSH_PLAIN.txt BRUSH_ASAN.txt >nul || exit /b 1
findstr /c:"PASS terminal brush launcher, adjusted origin, cause, zero damage and lifetime" BRUSH_PLAIN.txt || exit /b 1
exit /b 0
