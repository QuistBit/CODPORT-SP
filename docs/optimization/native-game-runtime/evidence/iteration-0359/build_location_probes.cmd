@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul
if errorlevel 1 exit /b %errorlevel%
pushd "build\native-game-runtime\iteration-0359"
cl /nologo /TC /O2 /W4 /WX /wd4505 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I"candidate-src\src\server" /Felocation_probe.exe location_probe.c
if errorlevel 1 exit /b %errorlevel%
cl /nologo /TC /O1 /W4 /WX /wd4505 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /fsanitize=address /Zi /I"candidate-src\src\server" /Folocation_probe_asan.obj /Felocation_probe_asan.exe location_probe.c
if errorlevel 1 exit /b %errorlevel%
location_probe.exe
if errorlevel 1 exit /b %errorlevel%
location_probe_asan.exe
exit /b %errorlevel%
