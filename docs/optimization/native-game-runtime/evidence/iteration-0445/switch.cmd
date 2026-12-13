@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0445 || exit /b 1
set "G=candidate-src\src\game"
set "Q=candidate-src\src\qcommon"
set "K=switch-%~1"
set "D=/DGAMEDLL"
if "%~1"=="cgame" set "D=/DCGAMEDLL"
if "%~1"=="prior" set "G=..\iteration-0443\candidate-src\src\game"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
set "A=/O2"
if "%K%"=="switch-asan" set "A=/O1 /Zi /fsanitize=address /Fdswitch-asan\test.pdb"
cl /nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS %D% /I%G% /I%Q% %A% /MD /sourceDependencies %K%\deps\ /Fo%K%\ /Fe%K%\test.exe switch.c /link /OPT:REF /STACK:8388608 >%K%\compile.log 2>&1 || exit /b 1
%K%\test.exe > %K%.txt 2>&1 || exit /b 1
echo %K%
popd
