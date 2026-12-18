@echo off
setlocal
cd /d "%~f1" || exit /b 1
set "TEMP=%CD%\temp"
set "TMP=%TEMP%"
if exist game_owner.obj exit /b 3
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
where cl
cl @unit.rsp
exit /b %errorlevel%
