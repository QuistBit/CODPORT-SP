@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
set "W=build\native-game-runtime\iteration-0402"
set "MODE=%~1"
set "CODPORT_PROPOSAL_ROOT=%CD%\%W%\%MODE%-src"
if not "%~2"=="run" (
 python docs/optimization/native-game-runtime/evidence/iteration-0101/build_proposal_game.py --output "%W%\%MODE%" || exit /b 1
)
pushd "%W%" || exit /b 1
set "A="
if "%MODE%"=="asan" set "A=/fsanitize=address /Zi /Fdasan\driver.pdb"
cl /nologo /TC /O1 /MD /W3 /std:c11 /DWIN32 /DNDEBUG /D_CRT_SECURE_NO_WARNINGS /I"candidate-src\src\game" %A% /Fo%MODE%\driver.obj /Fe%MODE%\driver.exe driver.c /link /STACK:8388608 >%MODE%\driver.log || exit /b 1
set "IN=..\iteration-0349\fraggrenade"
%MODE%\driver.exe "%CD%\%MODE%\bin\qagamex86.dll" "%IN%" "%IN%" "%IN%" > %MODE%.txt || exit /b 1
type %MODE%.txt
popd
exit /b 0
