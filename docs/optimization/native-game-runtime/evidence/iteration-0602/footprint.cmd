@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0602 || exit /b 1
set "G=candidate-src\src\game"
set "V=%G%\cod1_gsc"
if not exist size mkdir size
cl /nologo /c /Od /std:c11 /MT /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /DCOD1_GSC_R216_GAMEPLAY_WIP=1 /D_CRT_SECURE_NO_WARNINGS /DGAMEDLL /D_WINDOWS /I%G% /I%V% /I%G%\gsc_host /bigobj /Fo:size\layout.obj footprint.c > size\layout.log 2>&1 || exit /b 1
python -B footprint.py > footprint.json || exit /b 1
type footprint.json
popd
