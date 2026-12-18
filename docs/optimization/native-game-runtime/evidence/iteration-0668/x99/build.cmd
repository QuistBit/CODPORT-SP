@echo off
setlocal
set "OUT=%~f1"
set "W=%CD%\build\worker\x87"
set "G=%W%\src\game"
set "TEMP=%OUT%"
set "TMP=%OUT%"
call "%ProgramFiles%\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvars32.bat" || exit /b 1
if /i not "%VSCMD_ARG_TGT_ARCH%"=="x86" exit /b 2
if exist "%OUT%\compile.log" exit /b 2
if defined CL exit /b 2
if defined _CL_ exit /b 2
if defined LINK exit /b 2
pushd "%OUT%" || exit /b 2
cl /nologo /Gy /W3 /MP1 /std:c11 /fp:precise /DWIN32 /DCHECK_COMMIT /D_CRT_SECURE_NO_WARNINGS /I"%G%" /I"%G%\..\server" /I"%G%\..\qcommon" /I"%G%\cod1_gsc" /I"%G%\gsc_host" /I"%W%\stand" /O2 /MD /sourceDependencies deps.json /Feprobe.exe probe.c /link /OPT:REF /STACK:8388608 /INCREMENTAL:NO >compile.log 2>&1
set "RC=%errorlevel%"
popd
exit /b %RC%
