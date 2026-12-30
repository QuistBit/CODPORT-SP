@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0461 || exit /b 1
set "G=..\iteration-0460\candidate-src\src\game"
set "K=%~1"
if not exist %K% mkdir %K%
set "F=/nologo /Gy /W3 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /I%G% /I%G%\cod1_gsc /I%G%\gsc_host /I. /MD /sourceDependencies %K%\deps.json /Fo%K%\ "
set "A=/O2"
if "%K%"=="asan" set "A=/O1 /Zi /fsanitize=address /Fdasan\test.pdb"
cl %F% %A% /Fe%K%\test.exe probe.c /link /OPT:REF /STACK:8388608 > %K%\compile.log 2>&1 || exit /b 1
%K%\test.exe > %K%.txt 2>&1 || exit /b 1
type %K%.txt | findstr "PASS damage" || exit /b 1
popd
