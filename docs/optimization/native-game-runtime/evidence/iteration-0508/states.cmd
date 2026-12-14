@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0508 || exit /b 1
set "K=states-%~1"
if not exist %K%\deps mkdir %K%\deps
set "A=/O2"
if "%~1"=="asan" set "A=/O1 /Zi /fsanitize=address /Fd%K%\states.pdb"
cl /nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /Icandidate-src\src\game /MT %A% /Fo%K%\states.obj /Fe%K%\states.exe /sourceDependencies %K%\deps states.c /link /OPT:REF > %K%\compile.log 2>&1 || exit /b 1
%K%\states.exe > %K%.txt 2>&1 || exit /b 1
type %K%.txt
popd
