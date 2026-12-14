@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0504 || exit /b 1
set "K=%~1"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
set "A=/O2"
if "%K%"=="asan" set "A=/O1 /Zi /fsanitize=address /Fdasan\test.pdb"
cl /nologo /Gy /W3 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I..\iteration-0503\candidate-src\src\game /MT /sourceDependencies %K%\deps\ /Fo%K%\ %A% /Fe%K%\test.exe probe.c /link /OPT:REF /OPT:NOICF >%K%\compile.log 2>&1 || exit /b 1
%K%\test.exe burnville chateau dawnville pathfinder pavlov pegasusnight redsquare > %K%.txt 2>&1 || exit /b 1
type %K%.txt
popd
