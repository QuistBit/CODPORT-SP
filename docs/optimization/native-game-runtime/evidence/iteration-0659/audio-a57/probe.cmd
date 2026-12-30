@echo off
setlocal
cd /d "%~f1" || exit /b 1
if exist driver.exe exit /b 3
set "TEMP=%CD%\temp"
set "TMP=%TEMP%"
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
where cl
cl /nologo /MP1 /DQUERY_CONTEXT_CANDIDATE=1 /DCOD1_TOWER_GREETING /Isrc\qcommon /Isrc\game\cod1_gsc /Isrc\game /I. /std:c11 /O2 /Ob2 /Oy- /MT /Gy /fp:precise /D_CRT_SECURE_NO_WARNINGS /DGAMEDLL /DCOD1_GSC_TEST_WIP=1 /sourceDependencies deps.json /Fedriver.exe test.c /link /OPT:REF /STACK:8388608
exit /b %errorlevel%
