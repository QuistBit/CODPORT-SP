@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
set "W=build\native-game-runtime\iteration-0443"
set "CODPORT_PROPOSAL_ROOT=%CD%\%W%\candidate-src"
python -B %W%\makeabi.py || exit /b 1
python -B %W%\build.py --output %W%\matched > %W%\build.log 2>&1 || exit /b 1
pushd "%W%" || exit /b 1
set "F=/nologo /TC /O2 /W3 /std:c11 /DWIN32 /D_CRT_SECURE_NO_WARNINGS /Icandidate-src\src\game /Icandidate-src\src\cgame"
cl %F% /DGAMEDLL /DCOD1_GSC_TEST_WIP=1 /Fenewlayout.exe layout.c || exit /b 1
newlayout.exe >new.txt || exit /b 1
type new.txt
cl %F% /Feabi.exe ..\iteration-0386\location_abi_probe.c || exit /b 1
abi.exe "%CD%\matched\bin\qagamex86.dll" > ABI_GAME.txt || exit /b 1
type ABI_GAME.txt
cl %F% /Fepair.exe abi_pair.c || exit /b 1
pair.exe "%CD%\matched\bin\qagamex86.dll" "%CD%\matched\bin\cgamex86.dll" > ABI_PAIR.txt || exit /b 1
type ABI_PAIR.txt
popd
