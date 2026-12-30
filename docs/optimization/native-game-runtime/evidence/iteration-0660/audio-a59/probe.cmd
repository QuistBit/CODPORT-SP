@echo off
setlocal
cd /d "%~f1" || exit /b 1
if exist driver.exe exit /b 3
set "TEMP=%CD%\temp"
set "TMP=%TEMP%"
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
where cl
cl /nologo /O2 /Ob2 /Oy- /MT /GS /Gy /fp:precise /W3 /we4013 /TC /std:c11 /DWIN32 /DNDEBUG /D_WINDOWS /D_CRT_SECURE_NO_WARNINGS /DGAMEDLL /DCOD1_WATER_RUNTIME_R50=1 /DCOD1_BSP59_EXACT_VERTEX_ALPHA=1 /DCOD1_NATIVE_STAGE_FOG_COLOR_WIP=1 /DCOD1_DIRECT_FOG_WIP=1 /DCOD1_STAGE_BACKEND_INFRA=1 /DCOD1_MATERIAL_STAGE_COMPILER=1 /DCOD1_WATER_FIXED2_CANDIDATE=1 /DCOD1_WATER_FIXED2_CONSTLIGHT_SCALE=1.0f /DCOD1_BSP59_SORT_ADDITIVE_CANDIDATE=1 /DCOD1_GSC_TEST_WIP=1 /DCOD1_GSC_R216_GAMEPLAY_WIP=1 /GL /Isrc/game /MP1 /DQUERY_CONTEXT_CANDIDATE=1 /DCOD1_TOWER_GREETING /Isrc/game/cod1_gsc /Isrc/qcommon /I. /sourceDependencies deps.json /Fedriver.exe test.c /link /LTCG /MACHINE:X86 /OPT:REF /STACK:8388608
exit /b %errorlevel%
