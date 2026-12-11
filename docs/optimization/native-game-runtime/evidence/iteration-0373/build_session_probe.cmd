@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
python build\native-game-runtime\iteration-0373\extract_reference_probe.py || exit /b 1
pushd build\native-game-runtime\iteration-0373 || exit /b 1
set "CODPORT_REFGSC=candidate-src\src\game\cod1_gsc"
set "CODPORT_REFSOURCES=reference_session_probe.c %CODPORT_REFGSC%\gsc_fixture.c %CODPORT_REFGSC%\gsc_native_imports.c"
set "CODPORT_REFFLAGS=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /DNDEBUG /D_CRT_SECURE_NO_WARNINGS /I%CODPORT_REFGSC% /I. /I..\..\..\tools\tests"
if not exist reference-plain\dependencies mkdir reference-plain\dependencies
if not exist reference-asan\dependencies mkdir reference-asan\dependencies
cl %CODPORT_REFFLAGS% /O2 /MD /Fo"reference-plain\\" /Fereference-plain\reference_session.exe /sourceDependencies reference-plain\dependencies %CODPORT_REFSOURCES% /link /OPT:REF /STACK:8388608 > reference-plain\compile.log || exit /b 1
reference-plain\reference_session.exe > SESSION_PLAIN.txt || exit /b 1
cl %CODPORT_REFFLAGS% /O1 /MD /Zi /fsanitize=address /Fdreference-asan\reference.pdb /Fo"reference-asan\\" /Fereference-asan\reference_session.exe /sourceDependencies reference-asan\dependencies %CODPORT_REFSOURCES% /link /OPT:REF /STACK:8388608 > reference-asan\compile.log || exit /b 1
reference-asan\reference_session.exe > SESSION_ASAN.txt || exit /b 1
fc /b SESSION_PLAIN.txt SESSION_ASAN.txt >nul || exit /b 1
findstr /c:"PASS VM and Session reference cases=88" SESSION_PLAIN.txt || exit /b 1
exit /b 0
