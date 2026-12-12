@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
set "W=%CD%\build\native-game-runtime\iteration-0403"
set "A=/DORIGINAL_PORT=0"
set "G=%W%\game-final\obj\inputs\src\game"
if "%~1"=="baseline" (
 set "A=/DORIGINAL_PORT=1"
 set "G=%W%\..\iteration-0402\candidate-src\src\game"
)
if "%~1"=="asan" set "A=/DORIGINAL_PORT=0 /fsanitize=address /Zi /Fdprobe.pdb"
pushd "%W%\%~1" || exit /b 1
cl /nologo /TC /O1 /MD /W3 /std:c11 /DCOD1_GSC_TEST_WIP=1 /DGAMEDLL /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I. /I"%G%" %A% /Foprobe.obj /Feprobe.exe ..\fixture.c /link /STACK:8388608 > build.log 2>&1 || (type build.log & exit /b 1)
probe.exe >result.txt || exit /b 1
type result.txt
popd
