@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0628 || exit /b 1
set "G=candidate-src\src\game"
set "V=%G%\cod1_gsc"
set "K=%~1"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
set "F=/nologo /Gy /W3 /std:c11 /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /I%G% /I%V% /I%G%\gsc_host /I. /Icandidate-src\src\server /Icandidate-src\src\qcommon /MT /DCOD1_WATER_RUNTIME_R50=1 /DCOD1_BSP59_EXACT_VERTEX_ALPHA=1 /DCOD1_NATIVE_STAGE_FOG_COLOR_WIP=1 /DCOD1_DIRECT_FOG_WIP=1 /DCOD1_STAGE_BACKEND_INFRA=1 /DCOD1_MATERIAL_STAGE_COMPILER=1 /DCOD1_WATER_FIXED2_CANDIDATE=1 /DCOD1_WATER_FIXED2_CONSTLIGHT_SCALE=1.0f /DCOD1_BSP59_SORT_ADDITIVE_CANDIDATE=1 /DGAMEDLL /D_WINDOWS /DCOD1_GSC_R216_GAMEPLAY_WIP=1 /bigobj /MP2 /FS /sourceDependencies %K%\deps\ /Fo%K%\ "
set "A=/O2 /fp:precise"
if "%K%"=="asan" set "A=/O1 /fp:precise /Zi /fsanitize=address /Fdasan\test.pdb"
if "%K%"=="draft" set "A=/Od"
set "Q=candidate-src\src\qcommon\v59"
set "L=%K%\touch_cm.obj %K%\cm_trace.obj %K%\trigger.obj %K%\native.obj %K%\geometry.obj %K%\v59_query.obj %K%\v59_narrow.obj"
if "%~3"=="scene" (
 cl %F% /O2 /c native.c > %K%\native.log 2>&1
 if errorlevel 1 exit /b 1
 cl %F% %A:precise=strict% /c geometry.c %Q%\v59_query.c %Q%\v59_narrow.c > %K%\geometry.log 2>&1
 if errorlevel 1 exit /b 1
 cl %F:/DGAMEDLL=% %A% /c touch_cm.c candidate-src\src\qcommon\cm_trace.c > %K%\collision.log 2>&1
 if errorlevel 1 exit /b 1
 cl %F% %A% /c world.c trigger.c > %K%\world.log 2>&1
 if errorlevel 1 exit /b 1
 popd
 exit /b 0
)
set "N=map.c row.c world.c probe.c"
if "%~3"=="solid" (
 cl %F% %A% /c row.c world.c > %K%\world.log 2>&1
 if errorlevel 1 exit /b 1
 popd
 exit /b 0
)
if "%~3"=="world" (
 cl %F% %A% /c world.c > %K%\world.log 2>&1
 if errorlevel 1 exit /b 1
 popd
 exit /b 0
)
if "%~3"=="batch" set "N=map.c row.c %K%\world.obj probe.c"
if "%~3"=="row" set "N=%K%\map.obj row.c %K%\world.obj %K%\probe.obj"
if "%~3"=="actor" set "N=%K%\map.obj %K%\row.obj %K%\world.obj probe.c"
if "%~3"=="map" set "N=map.c %K%\row.obj %K%\world.obj %K%\probe.obj"
if "%~3"=="session" (
 cl %F% %A% /c %V%/gsc_session.c > %K%\session.log 2>&1
 if errorlevel 1 exit /b 1
 popd
 exit /b 0
)
if "%~3"=="vm" (
 cl %F% %A% /c %V%/gsc_session.c %V%/gsc_fixture.c > %K%\vm.log 2>&1
 if errorlevel 1 exit /b 1
 popd
 exit /b 0
)
if "%~3"=="tu" (
 cl %F% %A% /c map.c row.c world.c probe.c > %K%\tu.log 2>&1
 if errorlevel 1 exit /b 1
 popd
 exit /b 0
)
if "%~3"=="tests" set "N=%K%\map.obj %K%\row.obj %K%\world.obj %K%\probe.obj"
cl %F% %A% /Fe%K%\test.exe %N% %L% %K%\gsc_session.obj %K%\gsc_fixture.obj @objects.rsp winmm.lib /link /LTCG /OPT:REF /OPT:NOICF /STACK:8388608 > %K%\compile.log 2>&1
 if errorlevel 1 exit /b 1
python -B vfs.py %K% "%~2" > %K%.txt 2>&1
 if errorlevel 1 exit /b 1
findstr /c:"PASS " %K%.txt || exit /b 1
popd
