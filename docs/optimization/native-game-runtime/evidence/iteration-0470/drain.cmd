@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0470 || exit /b 1
set "G=..\iteration-0469\candidate-src\src\game"
set "V=%G%\cod1_gsc"
set "K=%~1"
if not exist %K% mkdir %K%
if not exist %K%\coredeps mkdir %K%\coredeps
set "F=/nologo /Gy /W3 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /I%G% /I%V% /I%G%\gsc_host /I. /MD /sourceDependencies %K%\coredeps\ /Fo%K%\ "
set "A=/O2"
if "%K%"=="asan" set "A=/O1 /Zi /fsanitize=address /Fdasan\drain.pdb"
cl %F% %A% /Fe%K%\drain.exe drain.c > %K%\drain.log 2>&1 || exit /b 1
%K%\drain.exe < vectors.txt > %K%-drain.txt 2>&1 || exit /b 1
type %K%-drain.txt
popd
