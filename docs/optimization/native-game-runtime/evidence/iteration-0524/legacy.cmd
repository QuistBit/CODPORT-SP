@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0524 || exit /b 1
if not exist legacy mkdir legacy
if not exist legacy\deps mkdir legacy\deps
set "F=/nologo /std:c11 /O2 /Gy /MT /D_CRT_SECURE_NO_WARNINGS /bigobj /Fo:legacy\ /sourceDependencies legacy\deps\"
if "%~1"=="event" goto event
cl %F% native_turret_game_test.c /Fe:legacy\game.exe > legacy\game.log 2>&1 || exit /b 1
legacy\game.exe > legacy-game.txt 2>&1 || exit /b 1
cl %F% /c native_turret_session_bridge_test.c candidate-src\src\game\cod1_gsc\gsc_native_imports.c > legacy\base.log 2>&1 || exit /b 1
:event
cl %F% native_turret_events_test.c legacy\native_turret_session_bridge_test.obj legacy\gsc_native_imports.obj /Fe:legacy\vm.exe /link /OPT:REF /INCREMENTAL:NO /STACK:8388608 > legacy\vm.log 2>&1 || exit /b 1
legacy\vm.exe > legacy-vm.txt 2>&1 || exit /b 1
popd
