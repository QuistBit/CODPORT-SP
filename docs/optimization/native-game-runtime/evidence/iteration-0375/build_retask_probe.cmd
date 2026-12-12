@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
python build\native-game-runtime\iteration-0375\extract_retask_probe.py || exit /b 1
pushd build\native-game-runtime\iteration-0375 || exit /b 1
set "CODPORT_RETASKGAME=candidate-src\src\game"
set "CODPORT_RETASKFLAGS=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I%CODPORT_RETASKGAME% /I."
if not exist retask-plain\dependencies mkdir retask-plain\dependencies
if not exist retask-asan\dependencies mkdir retask-asan\dependencies
cl %CODPORT_RETASKFLAGS% /O2 /MD /Fo"retask-plain\\" /Feretask-plain\actor_retask.exe /sourceDependencies retask-plain\dependencies actor_retask_probe.c /link /OPT:REF > retask-plain\compile.log || exit /b 1
retask-plain\actor_retask.exe > RETASK_PLAIN.txt || exit /b 1
cl %CODPORT_RETASKFLAGS% /O1 /MD /Zi /fsanitize=address /Fdretask-asan\retask.pdb /Fo"retask-asan\\" /Feretask-asan\actor_retask.exe /sourceDependencies retask-asan\dependencies actor_retask_probe.c /link /OPT:REF > retask-asan\compile.log || exit /b 1
retask-asan\actor_retask.exe > RETASK_ASAN.txt || exit /b 1
fc /b RETASK_PLAIN.txt RETASK_ASAN.txt >nul || exit /b 1
findstr /c:"PASS native Actor retask cases=14" RETASK_PLAIN.txt || exit /b 1
python compare_retask_hints.py || exit /b 1
cl /nologo /TC /O2 /W3 /WX /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I%CODPORT_RETASKGAME% /Felocation_abi_probe.exe location_abi_probe.c || exit /b 1
location_abi_probe.exe "%CD%\game-verified\bin\qagamex86.dll" > GAME_ABI.txt || exit /b 1
type GAME_ABI.txt
