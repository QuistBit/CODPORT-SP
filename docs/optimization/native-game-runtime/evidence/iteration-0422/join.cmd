@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0422 || exit /b 1
set "G=candidate-src\src\game"
set "V=%G%\cod1_gsc"
set "F=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /DCHECK_COMMIT /D_CRT_SECURE_NO_WARNINGS /I%G% /I%G%\..\server /I%G%\..\qcommon /I%V% /I%G%\gsc_host /I. /wd4102"
set "S=integrate.c physical.c inspectB.c %V%\gsc_native_imports.c"
set "K=joined-%~1"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
set "A=/O2"
set "X="
if "%K%"=="joined-asan" set "A=/O1 /Zi /fsanitize=address /Fdjoined-asan\test.pdb"
cl %F% %A% /MD /sourceDependencies %K%\deps\ /Fo%K%\ /Fe%K%\test.exe %S% /link %X% /OPT:REF /STACK:8388608 > %K%\compile.log 2>&1 || exit /b 1
%K%\test.exe > %K%.txt || exit /b 1
type %K%.txt
popd
