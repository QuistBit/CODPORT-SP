@echo off
setlocal
set "INCLUDE40=%~f2"
cd /d "%~f1" || exit /b 1
set "TEMP=%CD%\temp"
set "TMP=%TEMP%"
if exist driver.exe exit /b 3
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
where cl
cl /nologo /MP1 /TC /std:c11 /W3 /WX /O2 /MT /I"%INCLUDE40%" /Fe:driver.exe driver.c frame0.c frame1.c host1.c anim0.c anim1.c
exit /b %errorlevel%
