@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0452 || exit /b 1
set "G=..\iteration-0449\candidate-src\src\game"
set "Q=..\iteration-0449\candidate-src\src\qcommon"
set "V=%Q%\v59"
set "K=world"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
cl /nologo /TC /Gy /W3 /std:c11 /fp:strict /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /I%G% /I%Q% /I%V% /I..\iteration-0450 /O2 /MD /sourceDependencies %K%\deps\ /Fo%K%\ /Fe%K%\test.exe world.c %V%\v59_curve_build.c %V%\v59_load.c %V%\v59_math.c %V%\v59_narrow.c %V%\v59_polylib.c %V%\v59_query.c /link /OPT:REF /STACK:8388608 >%K%\compile.log 2>&1 || exit /b 1
popd
