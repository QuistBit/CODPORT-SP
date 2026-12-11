@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
python build\native-game-runtime\iteration-0374\prepare_terminal_regression.py || exit /b 1
pushd build\native-game-runtime\iteration-0374 || exit /b 1
set "CODPORT_TERMINAL_C_SOURCES=location_game_probe.c wire-engine\src\qcommon\msg.c wire-engine\src\qcommon\huffman.c wire-engine\src\game\q_shared.c"
set "CODPORT_TERMINAL_C_FLAGS=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /Icandidate-src\src\game"
cl %CODPORT_TERMINAL_C_FLAGS% /O2 /Feterminal_regression.exe %CODPORT_TERMINAL_C_SOURCES% /link /OPT:REF > TERMINAL_REGRESSION_COMPILE.txt || exit /b 1
terminal_regression.exe --terminal > TERMINAL_PLAIN.txt || exit /b 1
cl %CODPORT_TERMINAL_C_FLAGS% /O1 /Zi /fsanitize=address /Feterminal_regression_asan.exe %CODPORT_TERMINAL_C_SOURCES% /link /OPT:REF > TERMINAL_REGRESSION_ASAN_COMPILE.txt || exit /b 1
terminal_regression_asan.exe --terminal > TERMINAL_ASAN.txt || exit /b 1
fc /b TERMINAL_PLAIN.txt TERMINAL_ASAN.txt >nul || exit /b 1
fc /b TERMINAL_PLAIN.txt ..\iteration-0371\TERMINAL_PLAIN.txt >nul || exit /b 1
findstr /c:"PASS native terminal lifetime and wire" TERMINAL_PLAIN.txt
