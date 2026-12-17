@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0641 || exit /b 1
set "G=candidate-src\src\game"
if "%~1"=="stock" set "G=..\iteration-0638\candidate-src\src\game"
set "V=%G%\cod1_gsc"
set "K=%~1"
set "R=plain"
if "%~1"=="asan" set "R=asan"
set "P=..\iteration-0634\%R%"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
set "F=/nologo /Gy /W3 /std:c11 /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /I%G% /I%V% /I%G%\gsc_host /I. /Icandidate-src\src\server /Icandidate-src\src\qcommon /MT /DCOD1_WATER_RUNTIME_R50=1 /DCOD1_BSP59_EXACT_VERTEX_ALPHA=1 /DCOD1_NATIVE_STAGE_FOG_COLOR_WIP=1 /DCOD1_DIRECT_FOG_WIP=1 /DCOD1_STAGE_BACKEND_INFRA=1 /DCOD1_MATERIAL_STAGE_COMPILER=1 /DCOD1_WATER_FIXED2_CANDIDATE=1 /DCOD1_WATER_FIXED2_CONSTLIGHT_SCALE=1.0f /DCOD1_BSP59_SORT_ADDITIVE_CANDIDATE=1 /DGAMEDLL /D_WINDOWS /DCOD1_GSC_R216_GAMEPLAY_WIP=1 /bigobj /MP2 /FS /sourceDependencies %K%\deps\ /Fo%K%\ "
set "A=/O2 /fp:precise"
if "%K%"=="stock" set "A=/O2 /fp:precise /DBASELINE=1"
if "%K%"=="asan" set "A=/O1 /fp:precise /Zi /fsanitize=address /Fdasan\test.pdb"
if "%K%"=="draft" set "A=/Od"
set "N=map.c probe.c row.c"
if "%~3"=="map" set "N=map.c %K%\probe.obj %K%\row.obj"
if "%~3"=="actor" set "N=%K%\map.obj probe.c %K%\row.obj"
if "%~3"=="row" set "N=%K%\map.obj %K%\probe.obj row.c"
if "%~3"=="run" goto verify
cl %F% %A% /Fe%K%\test.exe %N% %P%\gsc_session.obj %P%\gsc_fixture.obj @%R%-prior.rsp @objects.rsp winmm.lib /link /LTCG /CGTHREADS:1 /OPT:REF /OPT:NOICF /STACK:8388608 > %K%\compile.log 2>&1
 if errorlevel 1 exit /b 1
:verify
python -B vfs.py %K% "%~2" > %K%.txt 2>&1
 if errorlevel 1 exit /b 1
findstr /c:"PASS " %K%.txt || exit /b 1
popd
exit /b 0
