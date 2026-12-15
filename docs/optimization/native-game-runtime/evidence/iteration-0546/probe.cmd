@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0546 || exit /b 1
set "G=candidate-src\src\game"
set "V=%G%\cod1_gsc"
set "K=%~1"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
set "F=/nologo /Gy /W3 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /I%G% /I%V% /I%G%\gsc_host /I. /MT /DCOD1_WATER_RUNTIME_R50=1 /DCOD1_BSP59_EXACT_VERTEX_ALPHA=1 /DCOD1_NATIVE_STAGE_FOG_COLOR_WIP=1 /DCOD1_DIRECT_FOG_WIP=1 /DCOD1_STAGE_BACKEND_INFRA=1 /DCOD1_MATERIAL_STAGE_COMPILER=1 /DCOD1_WATER_FIXED2_CANDIDATE=1 /DCOD1_WATER_FIXED2_CONSTLIGHT_SCALE=1.0f /DCOD1_BSP59_SORT_ADDITIVE_CANDIDATE=1 /DGAMEDLL /D_WINDOWS /DCOD1_GSC_R216_GAMEPLAY_WIP=1 /bigobj /MP2 /FS /sourceDependencies %K%\deps\ /Fo%K%\ "
set "A=/O2"
if "%K%"=="asan" set "A=/O1 /Zi /fsanitize=address /Fdasan\test.pdb"
set "S=%V%\gsc_session.c %V%\gsc_fixture.c %V%\gsc_native_imports.c"
set "N=map.c probe.c life.c"
if "%~3"=="actor" set "N=%K%\map.obj probe.c %K%\life.obj"
if "%~3"=="map" set "N=map.c %K%\probe.obj %K%\life.obj"
if "%~3"=="life" set "N=%K%\map.obj %K%\probe.obj life.c"
if "%~3"=="vm" (
 cl %F% %A% /c %V%/gsc_session.c %V%/gsc_fixture.c > %K%\vm.log 2>&1 || exit /b 1
 popd
 exit /b 0
)
if "%~3"=="server" set "N=%K%\map.obj %K%\probe.obj %K%\life.obj"
if not "%~3"=="server" if not "%~3"=="sv" if not "%~3"=="" goto run
cl %F% %A% /c /UGAMEDLL server.c > %K%\server.log 2>&1 || exit /b 1
if "%~3"=="sv" exit /b 0
:run
cl %F% %A% /Fe%K%\test.exe %N% %K%\server.obj %K%\gsc_session.obj %K%\gsc_fixture.obj @objects.rsp winmm.lib /link /LTCG /OPT:REF /OPT:NOICF /STACK:8388608 > %K%\compile.log 2>&1 || exit /b 1
python -B vfs.py %K% "%~2" > %K%.txt 2>&1 || exit /b 1
findstr /c:"PASS " %K%.txt || exit /b 1
popd
