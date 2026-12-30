@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0446 || exit /b 1
set "G=..\iteration-0445\candidate-src\src\game"
set "Q=..\iteration-0445\candidate-src\src\qcommon"
set "K=prior"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
set "A=/O2"
if "%K%"=="test-asan" set "A=/O1 /Zi /fsanitize=address /Fdtest-asan\test.pdb"
cl /nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /I%G% /I%Q% /I..\iteration-0445\candidate-src\src\client /I..\iteration-0445\candidate-src\src\cgame %A% /MD /sourceDependencies %K%\deps\ /Fo%K%\ /Fe%K%\test.exe baseline.c /link /OPT:REF /STACK:8388608 >%K%\compile.log 2>&1 || exit /b 1
%K%\test.exe > %K%.txt 2>&1 || exit /b 1
type %K%.txt
popd
