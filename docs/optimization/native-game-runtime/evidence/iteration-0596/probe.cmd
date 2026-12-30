@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0596 || exit /b 1
set "K=%~1"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
set "FLAGS=/nologo /W3 /std:c11 /O2 /MT /Gy /DWIN32 /D_WINDOWS /D_CRT_SECURE_NO_WARNINGS /sourceDependencies %K%\deps\ /Fo%K%\ "
set "S=pcm\obj\win_snd.obj"
if "%K%"=="asan" set "FLAGS=%FLAGS% /fsanitize=address /Zi /Fdasan\test.pdb"
if "%K%"=="asan" set "S=pcm\inputs\src\win32\win_snd.c"
cl.exe %FLAGS% /Fe%K%\entry.exe entry.c %S% /link /OPT:REF ole32.lib user32.lib winmm.lib uuid.lib > %K%\entry.log 2>&1 || exit /b 1
%K%\entry.exe > %K%\result.txt 2>&1 || exit /b 1
type %K%\result.txt
popd
