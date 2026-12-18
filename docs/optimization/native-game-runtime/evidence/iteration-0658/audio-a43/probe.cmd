@echo off
setlocal
set "FIT=%~f2"
set "INC=%~f3"
cd /d "%~f1" || exit /b 1
set "TEMP=%CD%\temp"
set "TMP=%TEMP%"
if exist driver.exe exit /b 3
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
if "%4"=="reuse" goto combine
where cl
cl /nologo /MP1 /TC /std:c11 /W3 /WX /O2 /MT /I. /I"%INC%" /c main.c host.c || exit /b 1
:combine
link /nologo /out:driver.exe main.obj host.obj "%FIT%"
exit /b %errorlevel%
