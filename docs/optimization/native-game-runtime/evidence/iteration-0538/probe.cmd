@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0538 || exit /b 1
set "F=/nologo /W4 /WX /std:c11 /D_CRT_SECURE_NO_WARNINGS /MT /Icandidate-src\src\game"
for %%k in (plain asan) do call :check %%k || exit /b 1
popd
exit /b 0
:check
set "K=%~1"
if not exist %K% mkdir %K%
set "A=/O2"
if "%K%"=="asan" set "A=/O1 /Zi /fsanitize=address /Fdasan\test.pdb"
cl %F% %A% /Fo%K%\ /Fe%K%\test.exe /sourceDependencies %K%\nav.json nav.c > %K%\compile.log 2>&1 || exit /b 1
%K%\test.exe > %K%.txt 2>&1 || exit /b 1
findstr /c:"PASS 33" %K%.txt || exit /b 1
exit /b 0
