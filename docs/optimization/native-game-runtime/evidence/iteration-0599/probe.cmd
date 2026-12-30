@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0599 || exit /b 1
set "R=objects"
set "G=candidate-src\src\game"
if "%~1"=="base" set "R=base-objects"
if "%~1"=="base" set "G=..\iteration-0598\candidate-src\src\game"
set "V=%G%\cod1_gsc"
set "K=%~1"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
set "F=/nologo /Gy /W3 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /I%G% /I%V% /I%G%\gsc_host /I. /MT /DCOD1_WATER_RUNTIME_R50=1 /DCOD1_BSP59_EXACT_VERTEX_ALPHA=1 /DCOD1_NATIVE_STAGE_FOG_COLOR_WIP=1 /DCOD1_DIRECT_FOG_WIP=1 /DCOD1_STAGE_BACKEND_INFRA=1 /DCOD1_MATERIAL_STAGE_COMPILER=1 /DCOD1_WATER_FIXED2_CANDIDATE=1 /DCOD1_WATER_FIXED2_CONSTLIGHT_SCALE=1.0f /DCOD1_BSP59_SORT_ADDITIVE_CANDIDATE=1 /DGAMEDLL /D_WINDOWS /DCOD1_GSC_R216_GAMEPLAY_WIP=1 /bigobj /MP2 /FS /sourceDependencies %K%\deps\ /Fo%K%\ "
set "A=/O2 /DCANDIDATE=1"
if "%K%"=="base" set "A=/O2 /DCANDIDATE=0"
if "%K%"=="asan" set "A=/O1 /Zi /DCANDIDATE=1 /fsanitize=address /Fdasan\test.pdb"
if "%~2"=="units" (
 cl %F% %A% /c context.c %V%\gsc_fixture.c %G%\gsc_host\g_cod1_entity_host.c > %K%\units.log 2>&1 || exit /b 1
 popd
 exit /b 0
)
cl %F% %A% /Fe%K%\test.exe session.c %K%\context.obj %K%\gsc_fixture.obj %K%\g_cod1_entity_host.obj @%R%.rsp winmm.lib /link /LTCG /OPT:REF /OPT:NOICF /STACK:8388608 > %K%\compile.log 2>&1 || exit /b 1
python -B run.py %K% "%~2" > %K%.txt 2>&1 || exit /b 1
findstr /c:"PASS " %K%.txt || exit /b 1
popd
