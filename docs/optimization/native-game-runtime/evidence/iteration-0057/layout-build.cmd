@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvars32.bat" >vcvars.log 2>&1
if errorlevel 1 exit /b 1
where cl.exe >compiler-path.txt
cl.exe /nologo /Bv /c /W4 /O2 /Ob1 /Oy- /MT /GS /Gy /fp:precise /TC /std:c11 /DNDEBUG /D_WINDOWS /D__USEA3D /D__A3D_GEOM /DWIN32 /D_CRT_SECURE_NO_WARNINGS /DCOD1_WATER_RUNTIME_R50=1 /DCOD1_BSP59_EXACT_VERTEX_ALPHA=1 /DCOD1_NATIVE_STAGE_FOG_COLOR_WIP=1 /DCOD1_DIRECT_FOG_WIP=1 /DCOD1_STAGE_BACKEND_INFRA=1 /DCOD1_MATERIAL_STAGE_COMPILER=1 /DCOD1_WATER_FIXED2_CANDIDATE=1 /DCOD1_WATER_FIXED2_CONSTLIGHT_SCALE=1.0f /DCOD1_BSP59_SORT_ADDITIVE_CANDIDATE=1 /D_MBCS /showIncludes /sourceDependencies layout-client-dependencies.json /Fo:layout_metadata.obj layout_metadata.c >compile-client.log 2>&1
if errorlevel 1 exit /b 1
cl.exe /nologo /Bv /c /W4 /O2 /Ob1 /Oy- /MT /GS /Gy /fp:precise /TC /std:c11 /DWIN32 /DNDEBUG /D_WINDOWS /D_USRDLL /DUI_EXPORTS /D_CRT_SECURE_NO_WARNINGS /D_MBCS /showIncludes /sourceDependencies layout-ui-dependencies.json /Fo:layout_ui.obj layout_ui.c >compile-ui.log 2>&1
if errorlevel 1 exit /b 1
cl.exe /nologo layout_metadata.obj layout_ui.obj /Fe:layout_metadata.exe /link /MACHINE:X86 /SUBSYSTEM:CONSOLE /INCREMENTAL:NO >link.log 2>&1
if errorlevel 1 exit /b 1
layout_metadata.exe >layout.json
if errorlevel 1 exit /b 1
exit /b 0
