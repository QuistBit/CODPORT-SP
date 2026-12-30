@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0520 || exit /b 1
set "G=candidate-src\src\game"
set "Q=candidate-src\src\qcommon"
set "C=candidate-src\src\cgame"
set "K=wire-%~1"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
set "A=/O2"
if "%K%"=="wire-asan" set "A=/O1 /Zi /fsanitize=address /Fdwire-asan\test.pdb"
set "F=/nologo /Gy /W3 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /I%G% /I%Q% /I%C% /MD /sourceDependencies %K%\deps\ /Fo%K%\ "
if "%~3"=="view" goto view
cl %F% %A% /c wire.c %Q%\huffman.c >%K%\compile.log 2>&1 || exit /b 1
:view
cl %F% %A% /DCGAMEDLL /Fe%K%\test.exe view.c %K%\wire.obj %K%\huffman.obj /link /OPT:REF /STACK:8388608 >>%K%\compile.log 2>&1 || exit /b 1
python -B receive.py %K% "%~2" >%K%.txt 2>&1 || exit /b 1
type %K%.txt
popd
