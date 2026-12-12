@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
python build\native-game-runtime\iteration-0382\extract_actor_bounce_route.py || exit /b 1
pushd build\native-game-runtime\iteration-0382 || exit /b 1
set "CODPORT_ACTOR_BOUNCE_ROUTE_FLAGS=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /Icandidate-src\src\game /I."
if not exist turn-plain\dependencies mkdir turn-plain\dependencies
if not exist turn-asan\dependencies mkdir turn-asan\dependencies
cl %CODPORT_ACTOR_BOUNCE_ROUTE_FLAGS% /O2 /MD /Foturn-plain\turn.obj /Feturn-plain\turn.exe /sourceDependencies turn-plain\dependencies actor_bounce_route_probe.c /link /OPT:REF > turn-plain\compile.log || exit /b 1
turn-plain\turn.exe > ACTOR_BOUNCE_ROUTE_PLAIN.txt || exit /b 1
cl %CODPORT_ACTOR_BOUNCE_ROUTE_FLAGS% /O1 /MD /Zi /fsanitize=address /Fdturn-asan\turn.pdb /Foturn-asan\turn.obj /Feturn-asan\turn.exe /sourceDependencies turn-asan\dependencies actor_bounce_route_probe.c /link /OPT:REF > turn-asan\compile.log || exit /b 1
turn-asan\turn.exe > ACTOR_BOUNCE_ROUTE_ASAN.txt || exit /b 1
fc /b ACTOR_BOUNCE_ROUTE_PLAIN.txt ACTOR_BOUNCE_ROUTE_ASAN.txt >nul || exit /b 1
findstr /c:"PASS native actor bounce route cases=14" ACTOR_BOUNCE_ROUTE_PLAIN.txt || exit /b 1
exit /b 0
