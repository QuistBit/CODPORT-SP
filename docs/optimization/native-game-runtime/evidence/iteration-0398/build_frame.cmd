@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
python -B build\native-game-runtime\iteration-0398\extract.py || exit /b 1
pushd build\native-game-runtime\iteration-0398 || exit /b 1
set "G=candidate-src\src\game"
set "F=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I%G% /I%G%\gsc_host /I%G%\cod1_gsc /I."
set "S=frame_probe.c session_probe.c %G%\cod1_gsc\gsc_fixture.c %G%\cod1_gsc\gsc_native_imports.c"
if not exist plain mkdir plain
if not exist asan mkdir asan
cl %F% /O2 /MD /Foplain\ /Feplain\frame.exe %S% /link /OPT:REF /STACK:8388608 > plain\compile.log || exit /b 1
plain\frame.exe plain.local > PLAIN.txt || exit /b 1
cl %F% /O1 /MD /Zi /fsanitize=address /Fdasan\frame.pdb /Foasan\ /Feasan\frame.exe %S% /link /OPT:REF /STACK:8388608 > asan\compile.log || exit /b 1
asan\frame.exe asan.local > ASAN.txt || exit /b 1
fc /b PLAIN.txt ASAN.txt >nul || exit /b 1
fc /b plain.local asan.local >nul || exit /b 1
type PLAIN.txt
popd
exit /b 0
