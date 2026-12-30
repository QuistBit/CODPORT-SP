@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0448 || exit /b 1
set "G=..\iteration-0447\candidate-src\src\game"
set "F=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I. /I%G%"
set "K=%~1"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
set "A=/O2"
if "%K%"=="asan" set "A=/O1 /Zi /fsanitize=address /Fdasan\test.pdb"
set "D=/DGAMEDLL"
if "%K%"=="cgame" set "D=/DCGAMEDLL"
cl %F% %D% %A% /MD /sourceDependencies %K%\deps\ /Fo%K%\ /Fe%K%\test.exe probe.c /link /OPT:REF /STACK:8388608 > %K%\compile.log 2>&1 || exit /b 1
%K%\test.exe > %K%.txt 2>&1 || exit /b 1
popd
