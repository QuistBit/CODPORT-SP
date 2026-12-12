@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
set "W=build/native-game-runtime/iteration-0407"
set "CODPORT_PROPOSAL_ROOT=%CD%\build\native-game-runtime\iteration-0407\candidate-src"
python docs/optimization/native-game-runtime/evidence/iteration-0101/build_proposal_game.py --output %W%/game-final > %W%/game.log 2>&1 || exit /b 1
python build/native-game-runtime/iteration-0386/build_proposal_engine.py --output %W%/engine-paired > %W%/engine.log 2>&1 || exit /b 1
pushd "build\native-game-runtime\iteration-0407" || exit /b 1
cl /nologo /TC /O2 /W3 /WX /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /Icandidate-src\src\game /Feabi.exe ..\iteration-0386\location_abi_probe.c || exit /b 1
abi.exe "%CD%\game-final\bin\qagamex86.dll" > ABI_CHECKED.txt || exit /b 1
type ABI_CHECKED.txt
popd
