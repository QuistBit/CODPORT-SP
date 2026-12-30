@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0504 || exit /b 1
set "K=reader-%~1"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
set "A=/O2"
if "%~1"=="asan" set "A=/O1 /Zi /fsanitize=address /Fdasan\test.pdb"
cl /nologo /Gy /W3 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /Icandidate-src\src\game /Icandidate-src\src\game\cod1_gsc /Icandidate-src\src\game\gsc_host /DGAMEDLL /DCOD1_GSC_TEST_WIP=1 /DCOD1_GSC_R216_GAMEPLAY_WIP=1 /MT /sourceDependencies %K%\deps\ /Fo%K%\ %A% /Fe%K%\test.exe reader.c /link /OPT:REF /OPT:NOICF >%K%\compile.log 2>&1 || exit /b 1
%K%\test.exe > %K%.txt 2>&1 || exit /b 1
type %K%.txt
popd
