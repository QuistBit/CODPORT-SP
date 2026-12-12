@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
python -B build\native-game-runtime\iteration-0394\extract.py || exit /b 1
pushd build\native-game-runtime\iteration-0394 || exit /b 1
set "G=candidate-src\src\game"
set "F=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I%G% /I%G%\gsc_host /I%G%\cod1_gsc /I."
set "S=frame_clip.c session_clip.c"
if not exist leaf mkdir leaf
if not exist sanleaf mkdir sanleaf
cl %F% /O2 /MD /Foleaf\ /Feleaf\frame.exe %S% /link plain\gsc_fixture.obj plain\gsc_native_imports.obj /OPT:REF /STACK:8388608 > leaf\compile.log || exit /b 1
leaf\frame.exe > CLIP.txt || exit /b 1
cl %F% /O1 /MD /Zi /fsanitize=address /Fdsanleaf\frame.pdb /Fosanleaf\ /Fesanleaf\frame.exe %S% /link asan\gsc_fixture.obj asan\gsc_native_imports.obj /OPT:REF /STACK:8388608 > sanleaf\compile.log || exit /b 1
sanleaf\frame.exe > CLIP_ASAN.txt || exit /b 1
fc /b CLIP.txt CLIP_ASAN.txt >nul || exit /b 1
type CLIP.txt
popd
exit /b 0
