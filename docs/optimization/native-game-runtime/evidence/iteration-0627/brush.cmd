@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0627 || exit /b 1
set "K=%~1"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
set "C=..\iteration-0625\candidate-src\src"
set "Q=%C%\qcommon"
set "S=%C%\server"
set "B=..\iteration-0624\rebuilt\obj\wolf"
set "V=%Q%\v59"
set "F=/nologo /W3 /fp:strict /std:c11 /DWIN32 /DNDEBUG /D_CRT_SECURE_NO_WARNINGS /I%Q% /I%S% /I%C%\game /Gy /MT /MP2 /FS /sourceDependencies %K%\deps\ /Fo%K%\ "
set "A=/O2"
if /i "%K%"=="asan" set "A=/O1 /Zi /fsanitize=address /Fd%K%\check.pdb"
set "L=%Q%\cm_trace.c %C%\game\q_math.c %V%\v59_query.c %V%\v59_narrow.c %V%\v59_load.c %V%\v59_curve_build.c %V%\v59_math.c %V%\v59_polylib.c"
cl %F% %A% /Fe%K%\test.exe brush.c model.c %L% /link /OPT:REF /MAP:%K%\program.map > %K%\compile.log 2>&1 || exit /b 1
%K%\test.exe ..\iteration-0344\pathfinder.bsp <nul >nul || exit /b 1
popd
exit /b 0
