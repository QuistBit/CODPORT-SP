@echo off
setlocal
set "PROBE=%~dp0trial.c"
set "LEDGER=%~dp0."
set "QCOMMON=%~f2"
cd /d "%~f1" || exit /b 1
set "TEMP=%CD%\temp"
set "TMP=%TEMP%"
if exist driver.exe exit /b 3
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
where cl
cl /nologo /MP1 /TC /std:c11 /W3 /O2 /MT /DA46_VARIANT=%3u /I"%LEDGER%" /I"src\qcommon" /I"%QCOMMON%" /Fedriver.exe "%PROBE%"
exit /b %errorlevel%
