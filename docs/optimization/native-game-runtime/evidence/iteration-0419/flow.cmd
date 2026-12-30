@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0419 || exit /b 1
set "G=candidate-src\src\game"
set "V=%G%\cod1_gsc"
set "F=/nologo /TC /Gy /W3 /wd4102 /std:c11 /fp:precise /DWIN32 /DCHECK_COMMIT /D_CRT_SECURE_NO_WARNINGS /I%G% /I%G%\..\server /I%G%\..\qcommon /I%V% /I%G%\gsc_host /I."
set "K=flow"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
cl %F% /Od /MD /sourceDependencies %K%\deps\ /Fo%K%\ /Fe%K%\test.exe flow.c /link paired-plain\gsc_fixture.obj paired-plain\gsc_native_imports.obj /OPT:REF /STACK:8388608 > %K%\compile.log 2>&1 || exit /b 1
%K%\test.exe > flow.txt || exit /b 1
type flow.txt
popd
