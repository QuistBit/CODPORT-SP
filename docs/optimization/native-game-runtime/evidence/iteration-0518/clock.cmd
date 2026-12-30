@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0518 || exit /b 1
set "K=%~1"
set "Q=candidate-src\src\qcommon"
if "%K%"=="base" set "Q=..\iteration-0517\%Q%"
if not exist %K% mkdir %K%
set "A=/O2"
if "%K%"=="asan" set "A=/O1 /Zi /fsanitize=address /Fdasan\test.pdb"
cl /nologo /W3 /Gy /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I%Q% /MT /sourceDependencies %K%\clock-deps.json /Fo%K%\ /Fe%K%\clock.exe %A% clock.c /link /STACK:8388608 /OPT:REF > %K%\clock-build.log 2>&1 || exit /b 1
python -B match.py "%~2" %K% > %K%\clock.txt 2>&1 || exit /b 1
type %K%\clock.txt
popd
