@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0507 || exit /b 1
set "G=candidate-src\src\game"
set "V=%G%\cod1_gsc"
set "K=%~1"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
set "F=/nologo /Gy /W3 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /I%G% /I%V% /I%G%\gsc_host /I. /MT /DCOD1_WATER_RUNTIME_R50=1 /DCOD1_BSP59_EXACT_VERTEX_ALPHA=1 /DCOD1_NATIVE_STAGE_FOG_COLOR_WIP=1 /DCOD1_DIRECT_FOG_WIP=1 /DCOD1_STAGE_BACKEND_INFRA=1 /DCOD1_MATERIAL_STAGE_COMPILER=1 /DCOD1_WATER_FIXED2_CANDIDATE=1 /DCOD1_WATER_FIXED2_CONSTLIGHT_SCALE=1.0f /DCOD1_BSP59_SORT_ADDITIVE_CANDIDATE=1 /DGAMEDLL /D_WINDOWS /DCOD1_GSC_R216_GAMEPLAY_WIP=1 /bigobj /MP2 /FS /sourceDependencies %K%\deps\ /Fo%K%\ "
set "A=/O2"
if "%K%"=="asan" set "A=/O1 /Zi /fsanitize=address /Fdasan\test.pdb"
set "N=map.c player.c probe.c stage.c method.c %K%\gsc_fixture.obj %K%\gsc_session.obj"
if "%~2"=="lookup" (
 cl %F% %A% /c gsc_fixture.c > %K%\lookup.log 2>&1 || exit /b 1
 popd
 exit /b 0
)
if "%~2"=="pair" set "N=%K%\map.obj %K%\player.obj probe.c stage.c %K%\method.obj %K%\gsc_fixture.obj %K%\gsc_session.obj"
if "%~2"=="stage" set "N=%K%\map.obj %K%\player.obj %K%\probe.obj stage.c %K%\method.obj %K%\gsc_fixture.obj %K%\gsc_session.obj"
if "%~2"=="vm" (
 cl %F% %A% /c gsc_fixture.c %V%\gsc_session.c > %K%\vm.log 2>&1 || exit /b 1
 popd
 exit /b 0
)
if "%~2"=="actor" set "N=%K%\map.obj %K%\player.obj probe.c %K%\stage.obj %K%\method.obj %K%\gsc_fixture.obj %K%\gsc_session.obj"
if "%~2"=="run" set "N=%K%\map.obj %K%\player.obj %K%\probe.obj %K%\stage.obj %K%\method.obj %K%\gsc_fixture.obj %K%\gsc_session.obj"
cl %F% %A% /Fe%K%\test.exe %N% @objects.rsp winmm.lib /link /LTCG:incremental /OPT:REF /OPT:NOICF /STACK:8388608 > %K%\compile.log 2>&1 || exit /b 1
%K%\test.exe > %K%.txt 2>&1 || exit /b 1
type %K%.txt
popd
