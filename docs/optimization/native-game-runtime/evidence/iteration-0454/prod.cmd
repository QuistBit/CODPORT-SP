@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0454 || exit /b 1
set "G=candidate-src\src\game"
if not exist prod mkdir prod
if not exist prod\deps mkdir prod\deps
cl /nologo /c /O2 /Ob2 /Oy- /MT /GS /Gy /fp:precise /W3 /TC /std:c11 /DWIN32 /DNDEBUG /D_WINDOWS /D_CRT_SECURE_NO_WARNINGS /DGAMEDLL /DCOD1_WATER_RUNTIME_R50=1 /DCOD1_BSP59_EXACT_VERTEX_ALPHA=1 /DCOD1_NATIVE_STAGE_FOG_COLOR_WIP=1 /DCOD1_DIRECT_FOG_WIP=1 /DCOD1_STAGE_BACKEND_INFRA=1 /DCOD1_MATERIAL_STAGE_COMPILER=1 /DCOD1_WATER_FIXED2_CANDIDATE=1 /DCOD1_WATER_FIXED2_CONSTLIGHT_SCALE=1.0f /DCOD1_BSP59_SORT_ADDITIVE_CANDIDATE=1 /DCOD1_GSC_TEST_WIP=1 /DCOD1_GSC_R216_GAMEPLAY_WIP=1 /I%G% /MP2 /sourceDependencies prod\deps\ /Foprod\ %G%\bg_pmove.c %G%\g_active.c %G%\g_client.c %G%\gsc_host\g_cod1_entity_host.c >prod\compile.log 2>&1 || exit /b 1
popd
