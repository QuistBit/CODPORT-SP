@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0454\joint || exit /b 1
set "G=..\candidate-src\src\game"
set "V=%G%\cod1_gsc"
set "F=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /DCHECK_COMMIT /D_CRT_SECURE_NO_WARNINGS /I%G% /I%G%\..\server /I%G%\..\qcommon /I%V% /I."
set "S=engine.c host.c movement.c %G%\bg_misc.c %G%\q_math.c %G%\g_syscalls.c %V%\gsc_session.c %V%\gsc_fixture.c %V%\gsc_native_imports.c"
set "K=paired-%~1"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
set "A=/O2"
if "%K%"=="paired-asan" set "A=/O1 /Zi /fsanitize=address /Fdpaired-asan\test.pdb"
cl %F% %A% /MD /sourceDependencies %K%\deps\ /Fo%K%\ /Fe%K%\test.exe %S% /link /OPT:REF /STACK:8388608 > %K%\compile.log 2>&1 || exit /b 1
%K%\test.exe > %K%.txt 2>&1 || exit /b 1
copy /Y wide.bin %K%\ >nul || exit /b 1
copy /Y narrow.bin %K%\ >nul || exit /b 1
copy /Y ps.bin %K%\ >nul || exit /b 1

type %K%.txt | findstr "bound PASS"
popd
