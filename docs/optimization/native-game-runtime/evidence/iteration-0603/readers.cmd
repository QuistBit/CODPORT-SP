@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0602\owner-study || exit /b 1
set "G=readers-src\src\game"
set "V=%G%\cod1_gsc"
set "K=pilot"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
set "F=/nologo /Gy /W3 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /I%G% /I%V% /I%G%\gsc_host /I. /MT /DCOD1_WATER_RUNTIME_R50=1 /DCOD1_BSP59_EXACT_VERTEX_ALPHA=1 /DCOD1_NATIVE_STAGE_FOG_COLOR_WIP=1 /DCOD1_DIRECT_FOG_WIP=1 /DCOD1_STAGE_BACKEND_INFRA=1 /DCOD1_MATERIAL_STAGE_COMPILER=1 /DCOD1_WATER_FIXED2_CANDIDATE=1 /DCOD1_WATER_FIXED2_CONSTLIGHT_SCALE=1.0f /DCOD1_BSP59_SORT_ADDITIVE_CANDIDATE=1 /DGAMEDLL /D_WINDOWS /DCOD1_GSC_R216_GAMEPLAY_WIP=1 /bigobj /MP2 /FS /sourceDependencies %K%\deps\ /Fo%K%\ "
set "A=/O2"
if "%K%"=="asan" set "A=/O1 /Zi /fsanitize=address /Fdasan\test.pdb"
if "%~1"=="vm" (
 cl %F% %A% /c vm.c session.c > pilot/vm.log 2>&1 || exit /b 1
 popd
 exit /b 0
)
if "%~1"=="context" (
 cl %F% %A% /c context.c probe.c bench.c > pilot/context.log 2>&1 || exit /b 1
 popd
 exit /b 0
)
if "%~1"=="link" (
 cl /nologo /Fe%K%\test.exe %K%\context.obj %K%\probe.obj %K%\bench.obj %K%\vm.obj %K%\session.obj @objects.rsp winmm.lib /link /LTCG /OPT:REF /OPT:NOICF /STACK:8388608 > pilot/link.log 2>&1 || exit /b 1
 popd
 exit /b 0
)
%K%\test.exe %K%\calls.bin ..\..\iteration-0585\expected.bin %~1 > pilot/%~1.log 2>&1 || exit /b 1
type pilot/%~1.log
popd
