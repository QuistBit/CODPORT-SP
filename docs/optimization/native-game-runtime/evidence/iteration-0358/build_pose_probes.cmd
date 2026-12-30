@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul
if errorlevel 1 exit /b %errorlevel%
pushd "build\native-game-runtime\iteration-0358"
cl /nologo /TC /O2 /W4 /WX /wd4505 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I"candidate-src\src\server" /Fe"dobj_pose_bridge_probe.exe" "dobj_pose_bridge_probe.c"
if errorlevel 1 exit /b %errorlevel%
cl /nologo /TC /O1 /W4 /WX /wd4505 /std:c11 /fp:precise /fsanitize=address /Zi /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I"candidate-src\src\server" /Fo"dobj_pose_bridge_probe_asan.obj" /Fe"dobj_pose_bridge_probe_asan.exe" "dobj_pose_bridge_probe.c"
if errorlevel 1 exit /b %errorlevel%
dobj_pose_bridge_probe.exe > POSE_BRIDGE_PLAIN.txt
if errorlevel 1 exit /b %errorlevel%
dobj_pose_bridge_probe_asan.exe > POSE_BRIDGE_ASAN.txt
if errorlevel 1 exit /b %errorlevel%
cl /nologo /TC /O2 /W3 /WX /wd4505 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I"candidate-src\src\game" /Fe"dobj_pose_abi_probe.exe" "dobj_pose_abi_probe.c"
if errorlevel 1 exit /b %errorlevel%
dobj_pose_abi_probe.exe "%CD%\game-final\bin\qagamex86.dll" > POSE_ABI.txt
if errorlevel 1 exit /b %errorlevel%
exit /b 0
