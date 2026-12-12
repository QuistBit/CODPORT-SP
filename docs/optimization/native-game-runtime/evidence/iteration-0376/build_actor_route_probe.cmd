@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0376 || exit /b 1
set "CODPORT_ACTOR_ROUTE_FLAGS=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /Icandidate-src\src\game"
if not exist route-plain\dependencies mkdir route-plain\dependencies
if not exist route-asan\dependencies mkdir route-asan\dependencies
cl %CODPORT_ACTOR_ROUTE_FLAGS% /O2 /MD /Foroute-plain\actor_route.obj /Feroute-plain\actor_route.exe /sourceDependencies route-plain\dependencies actor_route_probe.c /link /OPT:REF > route-plain\compile.log || exit /b 1
route-plain\actor_route.exe > ACTOR_ROUTE_PLAIN.txt || exit /b 1
cl %CODPORT_ACTOR_ROUTE_FLAGS% /O1 /MD /Zi /fsanitize=address /Fdroute-asan\route.pdb /Foroute-asan\actor_route.obj /Feroute-asan\actor_route.exe /sourceDependencies route-asan\dependencies actor_route_probe.c /link /OPT:REF > route-asan\compile.log || exit /b 1
route-asan\actor_route.exe > ACTOR_ROUTE_ASAN.txt || exit /b 1
fc /b ACTOR_ROUTE_PLAIN.txt ACTOR_ROUTE_ASAN.txt >nul || exit /b 1
findstr /c:"PASS native Actor navigation cases=26" ACTOR_ROUTE_PLAIN.txt || exit /b 1
exit /b 0
