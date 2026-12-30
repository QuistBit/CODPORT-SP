@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0532 || exit /b 1
set "G=candidate-src\src\game"
set "V=%G%\cod1_gsc"
if "%1"=="521" goto approved
if "%1"=="522" goto approved
exit /b 2
:approved
set "K=legacy%1"
set "L=..\iteration-0%1"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
set "F=/nologo /Gy /W3 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /I%G% /I%V% /I%G%\gsc_host /I. /MT /DCOD1_WATER_RUNTIME_R50=1 /DCOD1_BSP59_EXACT_VERTEX_ALPHA=1 /DCOD1_NATIVE_STAGE_FOG_COLOR_WIP=1 /DCOD1_DIRECT_FOG_WIP=1 /DCOD1_STAGE_BACKEND_INFRA=1 /DCOD1_MATERIAL_STAGE_COMPILER=1 /DCOD1_WATER_FIXED2_CANDIDATE=1 /DCOD1_WATER_FIXED2_CONSTLIGHT_SCALE=1.0f /DCOD1_BSP59_SORT_ADDITIVE_CANDIDATE=1 /DGAMEDLL /D_WINDOWS /DCOD1_GSC_R216_GAMEPLAY_WIP=1 /bigobj /MP2 /FS /sourceDependencies %K%\deps\ /Fo%K%\ "
cl %F% /O2 /Fe%K%\test.exe %L%\map.c %L%\probe.c %L%\life.c plain\gsc_session.obj plain\gsc_fixture.obj @objects.rsp winmm.lib /link /LTCG /OPT:REF /OPT:NOICF /STACK:8388608 > %K%\compile.log 2>&1 || exit /b 1
%K%\test.exe > %K%.txt 2>&1 || exit /b 1
findstr /c:"PASS" %K%.txt || exit /b 1
fc /b %K%.txt %L%\plain.txt || exit /b 1
popd
