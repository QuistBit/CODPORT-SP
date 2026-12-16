@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
set "W=build\native-game-runtime\iteration-0576"
set "CODPORT_PROPOSAL_ROOT=%CD%\%W%\candidate-src"
python -B docs\optimization\native-game-runtime\evidence\iteration-0101\build_proposal_game.py --output %W%\game-fields > %W%\game-fields.log 2>&1 || exit /b 1
pushd "%W%" || exit /b 1
..\iteration-0458\abi.exe "%CD%\game-fields\bin\qagamex86.dll" > ABI_GAME.txt || exit /b 1
type ABI_GAME.txt
..\iteration-0458\pair.exe "%CD%\game-fields\bin\qagamex86.dll" "%CD%\..\iteration-0548\game-fields\bin\cgamex86.dll" > ABI_PAIR.txt || exit /b 1
type ABI_PAIR.txt
popd
