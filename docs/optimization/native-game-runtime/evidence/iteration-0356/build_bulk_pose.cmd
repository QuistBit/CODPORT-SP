@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul
if errorlevel 1 exit /b %errorlevel%
pushd "build\native-game-runtime\iteration-0356"
if /i "%~1"=="components" goto components
cl @GAME_COMPILE.rsp > GAME_COMPILE.txt 2>&1
if errorlevel 1 (
  type GAME_COMPILE.txt
  exit /b 1
)
:components
cl /nologo /TC /O2 /W4 /WX /wd4505 /wd4244 /std:c11 /fp:precise /DWIN32 /DNDEBUG /D_CRT_SECURE_NO_WARNINGS /Fe"bulk_bone_probe.exe" "bulk_bone_probe.c" /link /STACK:4194304
if errorlevel 1 exit /b %errorlevel%
cl /nologo /TC /O1 /W4 /WX /wd4505 /wd4244 /std:c11 /fp:precise /fsanitize=address /Zi /DWIN32 /DNDEBUG /D_CRT_SECURE_NO_WARNINGS /Fo"bulk_bone_probe_asan.obj" /Fe"bulk_bone_probe_asan.exe" "bulk_bone_probe.c" /link /STACK:4194304
if errorlevel 1 exit /b %errorlevel%
pushd witness
..\bulk_bone_probe.exe --witness > ..\BULK_POSE_PLAIN.txt
if errorlevel 1 exit /b %errorlevel%
..\bulk_bone_probe_asan.exe --witness > ..\BULK_POSE_ASAN.txt
exit /b %errorlevel%
