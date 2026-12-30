@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0390 || exit /b 1
set "F=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /Icandidate-src\src\game /I."
if not exist plain mkdir plain
if not exist asan mkdir asan
cl %F% /O2 /MD /Foplain\ /Feplain\reserve.exe reserve_probe.c /link /OPT:REF > plain\compile.log || exit /b 1
plain\reserve.exe > PLAIN.txt || exit /b 1
cl %F% /O1 /MD /Zi /fsanitize=address /Fdasan\reserve.pdb /Foasan\ /Feasan\reserve.exe reserve_probe.c /link /OPT:REF > asan\compile.log || exit /b 1
asan\reserve.exe > ASAN.txt || exit /b 1
fc /b PLAIN.txt ASAN.txt >nul || exit /b 1
type PLAIN.txt
popd
exit /b 0
