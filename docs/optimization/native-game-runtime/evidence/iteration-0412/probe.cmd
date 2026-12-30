@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0412 || exit /b 1
set "F=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I..\iteration-0411\candidate-src\src\qcommon"
set "A=/O2"
if "%~1"=="asan" set "A=/O1 /Zi /fsanitize=address /Fdasan.pdb"
cl %F% %A% /MD /sourceDependencies %~1.json /Fo%~1.obj /Fe%~1.exe probe.c /link /OPT:REF /STACK:8388608 > %~1.log 2>&1 || (type %~1.log & exit /b 1)
popd
python -B build\native-game-runtime\iteration-0412\compare.py %~1 "%~2"
