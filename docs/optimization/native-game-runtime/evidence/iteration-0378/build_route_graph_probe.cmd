@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
python build\native-game-runtime\iteration-0378\extract_route_graph_probe.py || exit /b 1
pushd build\native-game-runtime\iteration-0378 || exit /b 1
set "CODPORT_ROUTE_GRAPH_FLAGS=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /Icandidate-src\src\game /I."
if not exist owner-plain\dependencies mkdir owner-plain\dependencies
if not exist owner-asan\dependencies mkdir owner-asan\dependencies
cl %CODPORT_ROUTE_GRAPH_FLAGS% /O2 /MD /Foowner-plain\owner.obj /Feowner-plain\owner.exe /sourceDependencies owner-plain\dependencies route_graph_owner_probe.c /link /OPT:REF > owner-plain\compile.log || exit /b 1
owner-plain\owner.exe > ROUTE_GRAPH_PLAIN.txt || exit /b 1
cl %CODPORT_ROUTE_GRAPH_FLAGS% /O1 /MD /Zi /fsanitize=address /Fdowner-asan\owner.pdb /Foowner-asan\owner.obj /Feowner-asan\owner.exe /sourceDependencies owner-asan\dependencies route_graph_owner_probe.c /link /OPT:REF > owner-asan\compile.log || exit /b 1
owner-asan\owner.exe > ROUTE_GRAPH_ASAN.txt || exit /b 1
fc /b ROUTE_GRAPH_PLAIN.txt ROUTE_GRAPH_ASAN.txt >nul || exit /b 1
findstr /c:"PASS navigation graph owner cases=17" ROUTE_GRAPH_PLAIN.txt || exit /b 1
exit /b 0
