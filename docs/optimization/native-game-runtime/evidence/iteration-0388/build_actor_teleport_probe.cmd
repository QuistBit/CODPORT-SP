@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
python build\native-game-runtime\iteration-0388\extract_actor_teleport.py || exit /b 1
pushd build\native-game-runtime\iteration-0388 || exit /b 1
set "CODPORT_TELEPORT=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /Icandidate-src\src\game /I."
if not exist teleport-plain mkdir teleport-plain
if not exist teleport-asan mkdir teleport-asan
cl %CODPORT_TELEPORT% /O2 /MD /Foteleport-plain\ /Feteleport-plain\teleport.exe actor_teleport_probe.c /link /OPT:REF > teleport-plain\compile.log || exit /b 1
teleport-plain\teleport.exe > ACTOR_TELEPORT_PLAIN.txt || exit /b 1
cl %CODPORT_TELEPORT% /O1 /MD /Zi /fsanitize=address /Fdteleport-asan\teleport.pdb /Foteleport-asan\ /Feteleport-asan\teleport.exe actor_teleport_probe.c /link /OPT:REF > teleport-asan\compile.log || exit /b 1
teleport-asan\teleport.exe > ACTOR_TELEPORT_ASAN.txt || exit /b 1
fc /b ACTOR_TELEPORT_PLAIN.txt ACTOR_TELEPORT_ASAN.txt >nul || exit /b 1
type ACTOR_TELEPORT_PLAIN.txt
exit /b 0
