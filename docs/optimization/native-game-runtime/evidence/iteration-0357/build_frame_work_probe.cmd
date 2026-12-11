@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul
if errorlevel 1 exit /b %errorlevel%
pushd "build\native-game-runtime\iteration-0357"
if /i "%~1"=="components" goto components
cl @ENGINE_COMPILE.rsp > ENGINE_COMPILE.txt 2>&1
if errorlevel 1 (
  type ENGINE_COMPILE.txt
  exit /b 1
)
:components
cl /nologo /TC /O2 /W4 /WX /wd4505 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /Fe"frame_work_probe.exe" "candidate-src\tools\tests\dobj_frame_work_probe.c"
if errorlevel 1 exit /b %errorlevel%
cl /nologo /TC /O1 /W4 /WX /wd4505 /std:c11 /fp:precise /fsanitize=address /Zi /DWIN32 /D_CRT_SECURE_NO_WARNINGS /Fo"frame_work_probe_asan.obj" /Fe"frame_work_probe_asan.exe" "candidate-src\tools\tests\dobj_frame_work_probe.c"
if errorlevel 1 exit /b %errorlevel%
frame_work_probe.exe > FRAME_WORK_PLAIN.txt
if errorlevel 1 exit /b %errorlevel%
frame_work_probe_asan.exe > FRAME_WORK_ASAN.txt
exit /b %errorlevel%
