@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0602\owner-study\integration\sample-loop || exit /b 1
set "R=candidate-src\src"
set "K=%~1"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
set "A=/O2"
if "%K%"=="loopback-asan" set "A=/O1 /Zi /fsanitize=address /Fd%K%\test.pdb"
set "F=/nologo /W3 /Gy /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I%R%\client /I%R%\cgame /I%R%\game\gsc_host /I%R%\qcommon /I%R%\game /I%R% /I. /MT /MP2 /FS %A% /sourceDependencies %K%\deps\ /Fo%K%\ "
if exist %K%\test.exe exit /b 2
cl %F% /TC /std:c11 /c host.c al_pcm.c old.c > %K%\compile.log 2>&1 || exit /b 1
cl %F% /TP /EHsc /std:c++17 /DEAXMANVERSION=3 /c al_backend.cpp %R%\client\al_eal\Chunk.cpp %R%\client\al_eal\EalMan.cpp >> %K%\compile.log 2>&1 || exit /b 1
cl /nologo /MT %A% /Fe%K%\test.exe %K%\host.obj %K%\al_pcm.obj %K%\old.obj %K%\al_backend.obj %K%\Chunk.obj %K%\EalMan.obj /link user32.lib ole32.lib uuid.lib /OPT:REF /OPT:NOICF /STACK:8388608 >> %K%\compile.log 2>&1 || exit /b 1
%K%\test.exe > %K%.txt 2>&1 || exit /b 1
type %K%.txt
popd
