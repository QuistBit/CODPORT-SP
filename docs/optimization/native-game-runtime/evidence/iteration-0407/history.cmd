@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0407 || exit /b 1
set "S=candidate-src\src\server"
set "F=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I%S% /MD"
set "K=history-%~1"
if not exist %K%\deps mkdir %K%\deps
set "A=/O2"
if "%K%"=="history-asan" set "A=/O1 /Zi /fsanitize=address /Fdhistory-asan\test.pdb"
set "O=/sourceDependencies %K%\deps\ /Fo%K%\"
if "%K%"=="engine" (
cl %F% /O2 /DNDEBUG /c %O% %S%\sv_world.c > %K%\compile.log 2>&1 || exit /b 1
exit /b 0
)
cl %F% %A% %O% /Fe%K%\test.exe history.c /link /OPT:REF /STACK:8388608 > %K%\compile.log 2>&1 || exit /b 1
%K%\test.exe > %K%.txt || exit /b 1
type %K%.txt
popd
