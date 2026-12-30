@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0457 || exit /b 1
set "G=..\iteration-0456\candidate-src\src\game"
set "F=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I%G% /I%G%\..\qcommon"
set "K=%~1"
set "A=/O2"
if "%K%"=="asan" set "A=/O1 /Zi /fsanitize=address /Fdasan.pdb"
cl %F% %A% /MD /sourceDependencies %K%.json /Fo%K%.obj /Fe%K%.exe probe.c /link /OPT:REF /STACK:8388608 > %K%.log 2>&1 || (type %K%.log & exit /b 1)
%K%.exe > %K%.txt 2>&1 || (type %K%.txt & exit /b 1)
type %K%.txt
