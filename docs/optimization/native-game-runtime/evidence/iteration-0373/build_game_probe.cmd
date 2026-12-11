@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
python build\native-game-runtime\iteration-0373\extract_reference_probe.py || exit /b 1
pushd build\native-game-runtime\iteration-0373 || exit /b 1
set "CODPORT_REF_GAME=candidate-src\src\game"
set "CODPORT_REF_SOURCES=reference_game_probe.c %CODPORT_REF_GAME%\q_shared.c"
set "CODPORT_REF_FLAGS=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /I%CODPORT_REF_GAME%"
if not exist game-plain\dependencies mkdir game-plain\dependencies
if not exist game-asan\dependencies mkdir game-asan\dependencies
cl %CODPORT_REF_FLAGS% /O2 /MD /Fo"game-plain\\" /Fegame-plain\reference_game.exe /sourceDependencies game-plain\dependencies %CODPORT_REF_SOURCES% /link /OPT:REF > game-plain\compile.log || exit /b 1
game-plain\reference_game.exe > GAME_PLAIN.txt || exit /b 1
cl %CODPORT_REF_FLAGS% /O1 /MD /Zi /fsanitize=address /Fdgame-asan\reference.pdb /Fo"game-asan\\" /Fegame-asan\reference_game.exe /sourceDependencies game-asan\dependencies %CODPORT_REF_SOURCES% /link /OPT:REF > game-asan\compile.log || exit /b 1
game-asan\reference_game.exe > GAME_ASAN.txt || exit /b 1
fc /b GAME_PLAIN.txt GAME_ASAN.txt >nul || exit /b 1
findstr /c:"PASS GAME reference owner cases=18" GAME_PLAIN.txt || exit /b 1
cl /nologo /TC /O2 /W3 /WX /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I%CODPORT_REF_GAME% /Felocation_abi_probe.exe location_abi_probe.c || exit /b 1
location_abi_probe.exe "%CD%\game-verified\bin\qagamex86.dll" > GAME_ABI.txt || exit /b 1
type GAME_ABI.txt
exit /b 0
