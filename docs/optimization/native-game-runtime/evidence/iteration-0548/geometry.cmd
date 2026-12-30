@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0548 || exit /b 1
if not exist geometry mkdir geometry
cl /nologo /W3 /MT /O2 /Gy /fp:precise /DCOD1_GSC_TEST_WIP=1 /DWIN32 /D_WINDOWS /D_CRT_SECURE_NO_WARNINGS /std:c11 /Icandidate-src\src /LD /sourceDependencies geometry\engine.json /Fogeometry\engine.obj /Fegeometry\geometry.dll engine.c @geometry.rsp winmm.lib /link /LTCG /OPT:REF /OPT:NOICF /IMPLIB:geometry\geometry.lib > geometry\compile.log 2>&1 || exit /b 1
popd
