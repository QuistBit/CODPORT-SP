@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd "build\native-game-runtime\iteration-0371" || exit /b 1
set "CODPORT_TERMINAL_C_SOURCES=location_game_probe.c wire-engine\src\qcommon\msg.c wire-engine\src\qcommon\huffman.c wire-engine\src\game\q_shared.c"
set "CODPORT_TERMINAL_C_FLAGS=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /Icandidate-src\src\game"
cl %CODPORT_TERMINAL_C_FLAGS% /O2 /Feterminal_probe.exe %CODPORT_TERMINAL_C_SOURCES% /link /OPT:REF || exit /b 1
terminal_probe.exe --terminal > TERMINAL_PLAIN.txt || exit /b 1
cl %CODPORT_TERMINAL_C_FLAGS% /O1 /Zi /fsanitize=address /Feterminal_probe_asan.exe %CODPORT_TERMINAL_C_SOURCES% /link /OPT:REF || exit /b 1
terminal_probe_asan.exe --terminal > TERMINAL_ASAN.txt || exit /b 1
fc /b TERMINAL_PLAIN.txt TERMINAL_ASAN.txt >nul || exit /b 1
findstr /c:"PASS native terminal lifetime and wire" TERMINAL_PLAIN.txt || exit /b 1
cl /nologo /TC /W3 /WX /std:c11 /DWIN32 /Icandidate-src\src\game /Feterminal_cgame_abi_probe.exe terminal_cgame_abi_probe.c || exit /b 1
terminal_cgame_abi_probe.exe "%CD%\modules-verified\bin\cgamex86.dll" > TERMINAL_CGAME_ABI.txt || exit /b 1
exit /b 0
