@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0447 || exit /b 1
set "G=candidate-src\src\game"
set "Q=candidate-src\src\qcommon"
set "K=test-%~1"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
set "A=/O2"
if "%K%"=="test-asan" set "A=/O1 /Zi /fsanitize=address /Fdtest-asan\test.pdb"
cl /nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /I%G% /I%Q% /Icandidate-src\src\client /Icandidate-src\src\cgame %A% /MD /sourceDependencies %K%\deps\ /Fo%K%\ /Fe%K%\test.exe wire.c engine.c predict.c main.c %Q%\huffman.c /link /OPT:REF /STACK:8388608 >%K%\compile.log 2>&1 || exit /b 1
%K%\test.exe > %K%.txt 2>&1 || exit /b 1
type %K%.txt | findstr /C:"events "
popd
