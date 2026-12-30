@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0429 || exit /b 1
set "G=candidate-src\src\game"
set "V=%G%\cod1_gsc"
set "F=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /DCHECK_COMMIT /D_CRT_SECURE_NO_WARNINGS /I%G% /I%G%\..\server /I%G%\..\qcommon /I%V% /I%G%\gsc_host /I. /wd4102"
set "K=track-%~1"
if not exist %K% mkdir %K%
set "A=/O2"
if "%~1"=="asan" set "A=/O1 /Zi /fsanitize=address /Fd%K%\track.pdb"
cl %F% %A% /MD /sourceDependencies %K%\deps.json /Fo%K%\track.obj /Fe%K%\track.exe track.c /link /OPT:REF /STACK:8388608 > %K%\compile.log 2>&1 || exit /b 1
popd
python -B build/native-game-runtime/iteration-0429/tracks.py %~1 "%~2" || exit /b 1
