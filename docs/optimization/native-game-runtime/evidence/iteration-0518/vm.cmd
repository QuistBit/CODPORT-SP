@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0518 || exit /b 1
set "G=candidate-src\src\game"
set "V=%G%\cod1_gsc"
set "K=%~1"
if not exist %K%\vm mkdir %K%\vm
if not exist %K%\vm\deps mkdir %K%\vm\deps
set "F=/nologo /Gy /W3 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I%G% /I%V% /I%G%\gsc_host /I. /MT /bigobj /MP2 /FS /sourceDependencies %K%\vm\deps\ /Fo%K%\vm\ "
set "A=/O2"
if "%K%"=="asan" set "A=/O1 /Zi /fsanitize=address /Fdasan\vm\vm.pdb"
if "%~2"=="deps" (
 cl %F% %A% /c %V%\gsc_fixture.c %V%\gsc_native_imports.c > %K%\vm\deps.log 2>&1 || exit /b 1
 popd
 exit /b 0
)
cl %F% %A% /Fe%K%\vm\vm.exe session.c %K%\vm\gsc_fixture.obj %K%\vm\gsc_native_imports.obj /link /OPT:REF /STACK:8388608 > %K%\vm\compile.log 2>&1 || exit /b 1
%K%\vm\vm.exe > %K%\vm.txt 2>&1 || exit /b 1
type %K%\vm.txt
popd
