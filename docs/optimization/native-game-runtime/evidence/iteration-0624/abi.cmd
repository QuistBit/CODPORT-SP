@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0624 || exit /b 1
set "G=candidate-src\src\game"
set "F=/nologo /TC /O2 /W3 /std:c11 /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I%G% /Icandidate-src\src\cgame"
cl %F% /Feabi.exe location_abi_probe.c > probe-abi.log 2>&1 || exit /b 1
cl %F% /Fepair.exe abi_pair.c > probe-pair.log 2>&1 || exit /b 1
popd
