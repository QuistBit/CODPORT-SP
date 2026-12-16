@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0602\owner-study || exit /b 1
set "G=readers-src\src\game"
set "V=%G%\cod1_gsc"
set "K=integration"
if not exist %K% mkdir %K%
if not exist %K%\deps mkdir %K%\deps
set "F=/nologo /Gy /W3 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /I%G% /I%V% /I%G%\gsc_host /I%K% /I. /MT /DCOD1_WATER_RUNTIME_R50=1 /DCOD1_BSP59_EXACT_VERTEX_ALPHA=1 /DCOD1_NATIVE_STAGE_FOG_COLOR_WIP=1 /DCOD1_DIRECT_FOG_WIP=1 /DCOD1_STAGE_BACKEND_INFRA=1 /DCOD1_MATERIAL_STAGE_COMPILER=1 /DCOD1_WATER_FIXED2_CANDIDATE=1 /DCOD1_WATER_FIXED2_CONSTLIGHT_SCALE=1.0f /DCOD1_BSP59_SORT_ADDITIVE_CANDIDATE=1 /DGAMEDLL /D_WINDOWS /DCOD1_GSC_R216_GAMEPLAY_WIP=1 /bigobj /MP2 /FS /sourceDependencies %K%\deps\ /Fo%K%\ "
set "A=/O2"
if "%K%"=="asan" set "A=/O1 /Zi /fsanitize=address /Fdasan\test.pdb"
if "%~1"=="profiles" (
 for %%s in (b d e i) do (
    cl %F% %A% %K%\profile_%%s.c /Fe%K%\profile_%%s.exe > %K%\profile_%%s.log 2>&1 || exit /b 1
    %K%\profile_%%s.exe > %K%\profile_%%s.txt 2>&1 || exit /b 1
    type %K%\profile_%%s.txt
 )
 popd
 exit /b 0
)
if "%~1"=="headers" (
 cl %F% %A% %K%\headers.c ..\game-fields\obj\game\*.obj /Fe%K%\headers.exe winmm.lib /link /LTCG /OPT:REF /OPT:NOICF /STACK:8388608 > %K%\headers.log 2>&1 || exit /b 1
 %K%\headers.exe > %K%\headers.txt 2>&1 || exit /b 1
 type %K%\headers.txt
 popd
 exit /b 0
)
exit /b 2
