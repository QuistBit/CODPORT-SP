@echo off
setlocal
set "TEMP=%~f1\temp"
set "TMP=%TEMP%"
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
cd /d "%~f1" || exit /b 1
if "%2"=="cl" goto compile
if "%2"=="link" goto combine
if "%2"=="audit" goto audit
exit /b 2
:compile
if exist obj\cg_ents.obj exit /b 3
where cl
cl @cl.rsp
exit /b %errorlevel%
:combine
if exist bin\cgamex86.dll exit /b 4
where link
link @link.rsp
exit /b %errorlevel%
:audit
dumpbin /nologo /headers /exports /imports bin\cgamex86.dll
exit /b %errorlevel%
