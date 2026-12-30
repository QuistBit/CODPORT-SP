@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
set "W=build\native-game-runtime\iteration-0460"
set "CODPORT_PROPOSAL_ROOT=%CD%\%W%\candidate-src"
python -B %W%\pair.py --output %W%\pair > %W%\game.log 2>&1 || exit /b 1
pushd "%W%" || exit /b 1
..\iteration-0458\abi.exe "%CD%\pair\bin\qagamex86.dll" > ABI_GAME.txt || exit /b 1
type ABI_GAME.txt
..\iteration-0458\pair.exe "%CD%\pair\bin\qagamex86.dll" "%CD%\pair\bin\cgamex86.dll" > ABI_PAIR.txt || exit /b 1
type ABI_PAIR.txt
popd
