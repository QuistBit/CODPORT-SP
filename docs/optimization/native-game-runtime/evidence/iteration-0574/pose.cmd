@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0574 || exit /b 1
cl /nologo /W3 /std:c11 /O2 /fp:precise /D_CRT_SECURE_NO_WARNINGS /MT /I..\iteration-0573\candidate-src\src\qcommon /sourceDependencies pose.json /Fepose.exe pose.c > pose.log 2>&1 || exit /b 1
popd
