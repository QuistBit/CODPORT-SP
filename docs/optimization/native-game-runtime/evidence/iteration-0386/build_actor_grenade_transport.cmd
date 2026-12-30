@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0386 || exit /b 1
set "CODPORT_ROUTED_VM=candidate-src\src\game\cod1_gsc"
set "CODPORT_ROUTED_PROBE=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I%CODPORT_ROUTED_VM% /Icandidate-src\src\game"
if not exist routed-plain mkdir routed-plain
if not exist routed-asan mkdir routed-asan
cl %CODPORT_ROUTED_PROBE% /O2 /MD /Forouted-plain\ /Ferouted-plain\transport.exe actor_grenade_transport_probe.c "%CODPORT_ROUTED_VM%\gsc_fixture.c" "%CODPORT_ROUTED_VM%\gsc_native_imports.c" /link /OPT:REF /STACK:8388608 > routed-plain\compile.log || exit /b 1
routed-plain\transport.exe > ACTOR_GRENADE_TRANSPORT_PLAIN.txt || exit /b 1
cl %CODPORT_ROUTED_PROBE% /O1 /MD /Zi /fsanitize=address /Fdrouted-asan\transport.pdb /Forouted-asan\ /Ferouted-asan\transport.exe actor_grenade_transport_probe.c "%CODPORT_ROUTED_VM%\gsc_fixture.c" "%CODPORT_ROUTED_VM%\gsc_native_imports.c" /link /OPT:REF /STACK:8388608 > routed-asan\compile.log || exit /b 1
routed-asan\transport.exe > ACTOR_GRENADE_TRANSPORT_ASAN.txt || exit /b 1
fc /b ACTOR_GRENADE_TRANSPORT_PLAIN.txt ACTOR_GRENADE_TRANSPORT_ASAN.txt >nul || exit /b 1
type ACTOR_GRENADE_TRANSPORT_PLAIN.txt
exit /b 0
