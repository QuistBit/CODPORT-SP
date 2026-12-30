@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd "build\native-game-runtime\iteration-0365" || exit /b 1
set "CODPORT_MATERIAL_C_SOURCES=location_game_probe.c wire-engine\src\qcommon\msg.c wire-engine\src\qcommon\huffman.c wire-engine\src\game\q_shared.c"
set "CODPORT_MATERIAL_C_FLAGS=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /Icandidate-src\src\game"
cl %CODPORT_MATERIAL_C_FLAGS% /O2 /Fematerial_probe.exe %CODPORT_MATERIAL_C_SOURCES% /link /OPT:REF || exit /b 1
material_probe.exe --material > MATERIAL_PLAIN.txt || exit /b 1
findstr /c:"PASS material event GAME allocation" MATERIAL_PLAIN.txt >nul || exit /b 1
cl %CODPORT_MATERIAL_C_FLAGS% /O1 /Zi /fsanitize=address /Fematerial_probe_asan.exe %CODPORT_MATERIAL_C_SOURCES% /link /OPT:REF || exit /b 1
material_probe_asan.exe --material > MATERIAL_ASAN.txt || exit /b 1
fc /b MATERIAL_PLAIN.txt MATERIAL_ASAN.txt >nul || exit /b 1
cl /nologo /TC /W3 /WX /std:c11 /DWIN32 /Icandidate-src\src\game /Fematerial_cgame_abi_probe.exe material_cgame_abi_probe.c || exit /b 1
material_cgame_abi_probe.exe "%CD%\modules-checked\bin\cgamex86.dll" > MATERIAL_CGAME_ABI.txt || exit /b 1
type MATERIAL_PLAIN.txt
type MATERIAL_CGAME_ABI.txt
exit /b 0
