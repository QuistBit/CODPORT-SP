@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0623 || exit /b 1
set "K=%~1"
set "Q=candidate-src\src\qcommon"
set "A=/O2"
if "%K%"=="asan" set "A=/O1 /Zi /fsanitize=address /Fdasan\test.pdb"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
set "F=/nologo /W3 /fp:precise /std:c11 /DWIN32 /DNDEBUG /D_CRT_SECURE_NO_WARNINGS /I%Q% /Icandidate-src\src\server /Icandidate-src\src\game /Gy /MT /MP2 /FS /sourceDependencies %K%\deps\ /Fo%K%\ "
set "V=%Q%\v59"
cl %F% %A% /c candidate-src\src\server\sv_world.c %Q%\cm_v59.c > %K%\units.log 2>&1 || exit /b 1
cl %F% %A% /Fe%K%\test.exe server.c cm.c %V%\v59_query.c %V%\v59_math.c %V%\v59_narrow.c %V%\v59_load.c %V%\v59_curve_build.c %V%\v59_polylib.c /link /OPT:REF > %K%\compile.log 2>&1 || exit /b 1
%K%\test.exe fixture point <nul >nul || exit /b 1
popd
exit /b 0
