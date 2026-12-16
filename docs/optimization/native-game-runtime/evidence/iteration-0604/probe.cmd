@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0602\owner-study\integration\sample-loop || exit /b 1
set "R=candidate-src\src"
set "K=%~1"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
set "A=/O2"
if "%K%"=="asan" set "A=/O1 /Zi /fsanitize=address /Fd%K%\test.pdb"
set "FILES=host.c pcm.c old.c"
if "%K%"=="control" set "R=..\..\readers-src\src"
if "%K%"=="control" set "FILES=before.c"
if exist %K%\test.exe exit /b 2
set "J=%R%\game\gsc_host"
cl /nologo /W3 /TC /Gy /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I%R%\client /I%R%\cgame /I%J% /I%R%\qcommon /I%R%\game /I%R% /I. /MT /MP2 /FS %A% /sourceDependencies %K%\deps\ /Fo%K%\ /Fe%K%\test.exe %FILES% /link /OPT:REF /OPT:NOICF /STACK:8388608 > %K%\compile.log 2>&1 || exit /b 1
%K%\test.exe > %K%.txt 2>&1 || exit /b 1
type %K%.txt
popd
