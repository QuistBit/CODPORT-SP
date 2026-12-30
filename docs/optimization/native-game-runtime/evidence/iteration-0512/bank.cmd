@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0512 || exit /b 1
set "G=..\iteration-0511\candidate-src\src\qcommon"
set "V=%G%\cod1_gsc"
set "K=bank-%~1"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
set "F=/nologo /Gy /W3 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /I%G% /I%V% /I%G%\gsc_host /I. /MD /sourceDependencies %K%\deps\ /Fo%K%\ "
set "A=/O2"
if "%~1"=="asan" set "A=/O1 /Zi /fsanitize=address /Fd%K%\test.pdb"
cl %F% %A% /Fe%K%\bank.exe ..\..\..\tools\tests\xanim_commands_test.c /link /OPT:REF /STACK:8388608 > %K%\compile.log 2>&1 || exit /b 1
python -B bank.py %K% > %K%.txt 2>&1 || exit /b 1
type %K%.txt | findstr "PASS" || exit /b 1
popd
