@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
python build\native-game-runtime\iteration-0379\extract_actor_route_owner.py || exit /b 1
pushd build\native-game-runtime\iteration-0379 || exit /b 1
set "CODPORT_ACTOR_OWNER_FLAGS=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /Icandidate-src\src\game /I."
if not exist actor-plain\dependencies mkdir actor-plain\dependencies
if not exist actor-asan\dependencies mkdir actor-asan\dependencies
cl %CODPORT_ACTOR_OWNER_FLAGS% /O2 /MD /Foactor-plain\owner.obj /Feactor-plain\owner.exe /sourceDependencies actor-plain\dependencies actor_route_owner_probe.c /link /OPT:REF > actor-plain\compile.log || exit /b 1
actor-plain\owner.exe > ROUTE_ACTOR_PLAIN.txt || exit /b 1
cl %CODPORT_ACTOR_OWNER_FLAGS% /O1 /MD /Zi /fsanitize=address /Fdactor-asan\owner.pdb /Foactor-asan\owner.obj /Feactor-asan\owner.exe /sourceDependencies actor-asan\dependencies actor_route_owner_probe.c /link /OPT:REF > actor-asan\compile.log || exit /b 1
actor-asan\owner.exe > ROUTE_ACTOR_ASAN.txt || exit /b 1
fc /b ROUTE_ACTOR_PLAIN.txt ROUTE_ACTOR_ASAN.txt >nul || exit /b 1
findstr /c:"PASS native actor route storage cases=12" ROUTE_ACTOR_PLAIN.txt || exit /b 1
exit /b 0
