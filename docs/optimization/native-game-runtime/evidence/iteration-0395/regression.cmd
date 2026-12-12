@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0395 || exit /b 1
set "G=candidate-src\src\game"
set "F=/nologo /Gy /W3 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I%G% /I%G%\gsc_host /I%G%\cod1_gsc /I."
copy /b ..\iteration-0394\frame_probe.c prior_frame.c >nul || exit /b 1
copy /b ..\iteration-0394\session_probe.c prior_session.c >nul || exit /b 1
set "S=prior_frame.c prior_session.c"
if not exist plain mkdir plain
if not exist asan mkdir asan
cl %F% /O2 /MD /Foplain\ /Feplain\prior.exe %S% plain\gsc_fixture.obj plain\gsc_native_imports.obj /link /OPT:REF /STACK:8388608 > plain\prior.log || exit /b 1
plain\prior.exe > PREVIOUS.txt || exit /b 1
cl %F% /O1 /MD /Zi /fsanitize=address /Fdasan\prior.pdb /Foasan\ /Feasan\prior.exe %S% asan\gsc_fixture.obj asan\gsc_native_imports.obj /link /OPT:REF /STACK:8388608 > asan\prior.log || exit /b 1
asan\prior.exe > SAN_PREVIOUS.txt || exit /b 1
fc /b PREVIOUS.txt SAN_PREVIOUS.txt >nul || exit /b 1
fc /b PREVIOUS.txt ..\iteration-0394\PLAIN.txt >nul || exit /b 1
echo PASS E0396 unchanged
popd
exit /b 0
