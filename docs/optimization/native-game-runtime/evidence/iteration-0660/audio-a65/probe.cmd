@echo off
setlocal
cd /d "%~f1" || exit /b 1
if exist driver.exe exit /b 3
set "TEMP=%CD%\temp"
set "TMP=%CD%\temp"
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
where cl
cl /nologo /O2 /Ob2 /Oy- /MT /GS /Gy /fp:precise /W3 /we4013 /TC /std:c11 /DWIN32 /DNDEBUG /D_WINDOWS /DGAMEDLL /DCOD1_GSC_TEST_WIP=1 /MP1 /sourceDependencies deps.json /Fedriver.exe test.c
exit /b %errorlevel%
