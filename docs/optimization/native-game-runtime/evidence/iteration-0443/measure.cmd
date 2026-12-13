@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0443 || exit /b 1
set "G=..\iteration-0440\candidate-src\src\game"
cl /nologo /TC /O2 /W3 /std:c11 /DWIN32 /DGAMEDLL /DCOD1_GSC_TEST_WIP=1 /I%G% /Femeasure.exe layout.c >measure.log 2>&1 || exit /b 1
measure.exe >old.txt || exit /b 1
type old.txt
popd
