@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
set "W=build/native-game-runtime/iteration-0437"
set "CODPORT_PROPOSAL_ROOT=%CD%\build\native-game-runtime\iteration-0437\candidate-src"
python docs/optimization/native-game-runtime/evidence/iteration-0101/build_proposal_game.py --output %W%/game-final > %W%/game-final.log 2>&1 || exit /b 1
pushd "build\native-game-runtime\iteration-0437" || exit /b 1
cl /nologo /TC /O2 /W3 /WX /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /Icandidate-src\src\game /Feabi.exe ..\iteration-0386\location_abi_probe.c || exit /b 1
abi.exe "%CD%\game-final\bin\qagamex86.dll" > ABI_CHECKED.txt || exit /b 1
type ABI_CHECKED.txt
cl /nologo /TC /O2 /W3 /std:c11 /DWIN32 /D_CRT_SECURE_NO_WARNINGS /Icandidate-src\src\game /Icandidate-src\src\cgame /Fecheck_abi83.exe ..\iteration-0434\check_abi83.c || exit /b 1
check_abi83.exe "%CD%\game-final\bin\qagamex86.dll" "%CD%\..\iteration-0335\weapon-observer-cgame\bin\cgamex86.dll" > ABI_PAIR.txt || exit /b 1
type ABI_PAIR.txt
popd
