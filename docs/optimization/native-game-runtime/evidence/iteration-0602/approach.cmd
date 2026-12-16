@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0602 || exit /b 1
set "G=candidate-src\src\game"
set "A=owner-study\integration\approach"
if exist %A%\delta.exe exit /b 2
cl /nologo /W3 /Od /MT /std:c11 /fp:precise /D_CRT_SECURE_NO_WARNINGS /I%G%\cod1_gsc /I%G%\..\qcommon /Fo:%A%\delta.obj /Fe:%A%\delta.exe /sourceDependencies %A%\dep.json %A%\delta.c > %A%\compile.log 2>&1 || exit /b 1
popd
