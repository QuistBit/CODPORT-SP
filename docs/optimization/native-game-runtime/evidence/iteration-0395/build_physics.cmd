@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0395 || exit /b 1
set "G=..\iteration-0394\candidate-src\src\game"
set "F=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I%G% /I%G%\gsc_host /I%G%\cod1_gsc /I."
set "S=physics.c"
if not exist plain mkdir plain
if not exist asan mkdir asan
cl %F% /O2 /MD /Foplain\ /Feplain\physics.exe %S% /link /OPT:REF /STACK:8388608 > plain\compile.log || exit /b 1
plain\physics.exe > PHYSICS.txt || exit /b 1
cl %F% /O1 /MD /Zi /fsanitize=address /Fdasan\physics.pdb /Foasan\ /Feasan\physics.exe %S% /link /OPT:REF /STACK:8388608 > asan\compile.log || exit /b 1
asan\physics.exe > SAN_PHYSICS.txt || exit /b 1
fc /b PHYSICS.txt SAN_PHYSICS.txt >nul || exit /b 1
type PHYSICS.txt
popd
exit /b 0
