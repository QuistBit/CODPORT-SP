@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0594 || exit /b 1
set "K=%~1"
set "C=candidate"
set "G=%CD%\candidate-src\src\game"
if "%K%"=="base" set "C=control"
if "%K%"=="base" set "G=%CD%\..\iteration-0592\candidate-src\src\game"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
set "F=/nologo /Gy /W3 /std:c11 /Ob2 /Oy- /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /DLATER_PHASE_CANDIDATE=1 /DPHASE_EXPECT_ACCEPT=1 /I%G% /I%G%\cod1_gsc /I%G%\..\qcommon /I%C% /MT /bigobj /sourceDependencies %K%\deps\ /Fo%K%\ "
set "A=/O2"
if "%K%"=="asan" set "A=/O1 /Zi /fsanitize=address /Fdasan\test.pdb"
cl %F% %A% /Fe%K%\prone.exe %C%\prone.c /link /OPT:REF /STACK:8388608 > %K%\prone.log 2>&1 || exit /b 1
if "%K%"=="base" exit /b 0
cl %F% %A% /Fe%K%\course.exe %C%\course.c /link /OPT:REF /STACK:8388608 > %K%\course.log 2>&1 || exit /b 1
popd
