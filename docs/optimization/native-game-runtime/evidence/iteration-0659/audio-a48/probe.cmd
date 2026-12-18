@echo off
setlocal
set "PROBE=%~dp0trial.c"
cd /d "%~f1" || exit /b 1
set "TEMP=%CD%\temp"
set "TMP=%TEMP%"
if exist driver.exe exit /b 3
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
where cl
cl /nologo /MP1 /O2 /Ob2 /Oy- /MT /GS /Gy /fp:precise /W3 /TC /std:c11 /DWIN32 /DNDEBUG /D_WINDOWS /D_CRT_SECURE_NO_WARNINGS /DGAMEDLL /DCOD1_GSC_TEST_WIP=1 /GL /Isrc\qcommon /Fedriver.exe "%PROBE%" /link /LTCG /MACHINE:X86 /DYNAMICBASE:NO /MAP:driver.map || exit /b 1
dumpbin /nologo /disasm driver.exe >driver.asm || exit /b 1
exit /b 0
