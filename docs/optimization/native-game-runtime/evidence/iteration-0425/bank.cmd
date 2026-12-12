@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0425 || exit /b 1
set "G=candidate-src\src\game"
set "K=bank-%~1"
if not exist %K% mkdir %K%
set "A=/O2"
if "%~1"=="asan" set "A=/O1 /Zi /fsanitize=address /Fd%K%\bank.pdb"
cl /nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I%G% /I%G%\..\server /I%G%\..\qcommon /I%G%\cod1_gsc /I%G%\gsc_host /I. %A% /MD /sourceDependencies %K%\deps.json /Fo%K%\ /Fe%K%\bank.exe bank.c /link /OPT:REF /STACK:8388608 > %K%\compile.log 2>&1 || exit /b 1
popd
