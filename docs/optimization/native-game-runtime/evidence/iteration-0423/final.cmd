@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
set "W=build/native-game-runtime/iteration-0423"
set "CODPORT_PROPOSAL_ROOT=%CD%\build\native-game-runtime\iteration-0423\candidate-src"
python docs/optimization/native-game-runtime/evidence/iteration-0101/build_proposal_game.py --output %W%/game-record > %W%/game-record.log 2>&1 || exit /b 1
pushd "build\native-game-runtime\iteration-0423" || exit /b 1
cl /nologo /TC /O2 /W3 /WX /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /Icandidate-src\src\game /Feabi.exe ..\iteration-0386\location_abi_probe.c || exit /b 1
abi.exe "%CD%\game-record\bin\qagamex86.dll" > ABI_CHECKED.txt || exit /b 1
type ABI_CHECKED.txt
..\iteration-0417\check_abi82.exe "%CD%\game-record\bin\qagamex86.dll" "%CD%\..\iteration-0335\weapon-observer-cgame\bin\cgamex86.dll" > ABI_PAIR.txt || exit /b 1
type ABI_PAIR.txt
popd
