@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0386 || exit /b 1
cl /nologo /TC /O2 /W3 /WX /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /Icandidate-src\src\game /Felocation_abi_probe.exe location_abi_probe.c || exit /b 1
location_abi_probe.exe "%CD%\game-candidate\bin\qagamex86.dll" > GAME_ABI.txt || exit /b 1
type GAME_ABI.txt
