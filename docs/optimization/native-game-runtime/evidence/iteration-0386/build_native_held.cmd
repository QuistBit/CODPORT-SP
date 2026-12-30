@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
python build\native-game-runtime\iteration-0386\extract_native_held.py || exit /b 1
pushd build\native-game-runtime\iteration-0386 || exit /b 1
set "CODPORT_NATIVE_HELD_FLAGS=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /Icandidate-src\src\game /I."
if not exist turn-plain\dependencies mkdir turn-plain\dependencies
if not exist turn-asan\dependencies mkdir turn-asan\dependencies
cl %CODPORT_NATIVE_HELD_FLAGS% /O2 /MD /Foturn-plain\turn.obj /Feturn-plain\turn.exe /sourceDependencies turn-plain\dependencies native_held_probe.c /link /OPT:REF > turn-plain\compile.log || exit /b 1
turn-plain\turn.exe > NATIVE_HELD_PLAIN.txt || exit /b 1
cl %CODPORT_NATIVE_HELD_FLAGS% /O1 /MD /Zi /fsanitize=address /Fdturn-asan\turn.pdb /Foturn-asan\turn.obj /Feturn-asan\turn.exe /sourceDependencies turn-asan\dependencies native_held_probe.c /link /OPT:REF > turn-asan\compile.log || exit /b 1
turn-asan\turn.exe > NATIVE_HELD_ASAN.txt || exit /b 1
fc /b NATIVE_HELD_PLAIN.txt NATIVE_HELD_ASAN.txt >nul || exit /b 1
findstr /c:"PASS native held/Actor grenade cases=13" NATIVE_HELD_PLAIN.txt || exit /b 1
exit /b 0
