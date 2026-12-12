@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
python build\native-game-runtime\iteration-0384\extract_actor_bounce_route.py || exit /b 1
pushd build\native-game-runtime\iteration-0384 || exit /b 1
set "CODPORT_ACTOR_BOUNCE_ROUTE_FLAGS=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /Icandidate-src\src\game /I."
if not exist bounce-plain\dependencies mkdir bounce-plain\dependencies
if not exist bounce-asan\dependencies mkdir bounce-asan\dependencies
cl %CODPORT_ACTOR_BOUNCE_ROUTE_FLAGS% /O2 /MD /Fobounce-plain\turn.obj /Febounce-plain\turn.exe /sourceDependencies bounce-plain\dependencies actor_bounce_route_probe.c /link /OPT:REF > bounce-plain\compile.log || exit /b 1
bounce-plain\turn.exe > ACTOR_BOUNCE_ROUTE_PLAIN.txt || exit /b 1
cl %CODPORT_ACTOR_BOUNCE_ROUTE_FLAGS% /O1 /MD /Zi /fsanitize=address /Fdbounce-asan\turn.pdb /Fobounce-asan\turn.obj /Febounce-asan\turn.exe /sourceDependencies bounce-asan\dependencies actor_bounce_route_probe.c /link /OPT:REF > bounce-asan\compile.log || exit /b 1
bounce-asan\turn.exe > ACTOR_BOUNCE_ROUTE_ASAN.txt || exit /b 1
fc /b ACTOR_BOUNCE_ROUTE_PLAIN.txt ACTOR_BOUNCE_ROUTE_ASAN.txt >nul || exit /b 1
findstr /c:"PASS native actor bounce route cases=14" ACTOR_BOUNCE_ROUTE_PLAIN.txt || exit /b 1
exit /b 0
