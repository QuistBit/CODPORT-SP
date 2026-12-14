@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0463 || exit /b 1
set "G=candidate-src\src\game"
if "%~1"=="old" set "G=..\iteration-0462\candidate-src\src\game"
set "V=%G%\cod1_gsc"
set "K=%~1"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
set "F=/nologo /Gy /W3 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /I%G% /I%V% /I%G%\gsc_host /I. /MD /sourceDependencies %K%\deps\ /Fo%K%\ "
set "A=/O2"
if "%K%"=="asan" set "A=/O1 /Zi /fsanitize=address /Fdasan\test.pdb"
if "%K%"=="old" set "F=%F% /DBASELINE=1"
set "S=session_probe.c inspect.c %V%\gsc_native_imports.c"
if "%~2"=="host" set "S=%K%\session_probe.obj %K%\inspect.obj %K%\gsc_native_imports.obj"
cl %F% %A% /Fe%K%\test.exe probe.c %S% /link /OPT:REF /STACK:8388608 > %K%\compile%~2.log 2>&1 || exit /b 1
%K%\test.exe > %K%.txt 2>&1 || exit /b 1
type %K%.txt | findstr "PASS compare" || exit /b 1
popd
