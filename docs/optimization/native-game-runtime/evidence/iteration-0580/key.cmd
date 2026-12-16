@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0580 || exit /b 1
set "R=candidate-src\src"
set "D=1"
if "%~1"=="base" set "R=..\iteration-0579\candidate-src\src"
if "%~1"=="base" set "D=0"
set "K=key-%~1-%~2"
if not exist %K% mkdir %K%
set "A=/O2"
if "%~2"=="asan" set "A=/O1 /Zi /fsanitize=address /Fd%K%\test.pdb"
cl /nologo /W3 /TC /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /DDIAGNOSTIC=%D% /DSERVER_QUERY=\"%~1.inc\" /I%R% /I%R%\game /I%R%\game\cod1_gsc /MT %A% /sourceDependencies %K%\deps.json /Fo%K%\test.obj /Fe%K%\test.exe key.c > %K%\compile.log 2>&1 || exit /b 1
%K%\test.exe > %K%.txt 2>&1 || exit /b 1
type %K%.txt
popd
