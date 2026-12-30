@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
python build\native-game-runtime\iteration-0374\extract_notice_probe.py || exit /b 1
pushd build\native-game-runtime\iteration-0374 || exit /b 1
set "CODPORT_NOTICEGAME=candidate-src\src\game"
set "CODPORT_NOTICEGSC=%CODPORT_NOTICEGAME%\cod1_gsc"
set "CODPORT_NOTICEFLAGS=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I%CODPORT_NOTICEGAME% /I."
set "CODPORT_NOTICESOURCES=actor_notice_probe.c %CODPORT_NOTICEGSC%\gsc_fixture.c %CODPORT_NOTICEGSC%\gsc_session.c %CODPORT_NOTICEGSC%\gsc_native_imports.c %CODPORT_NOTICEGAME%\q_shared.c"
if not exist notice-plain\dependencies mkdir notice-plain\dependencies
if not exist notice-asan\dependencies mkdir notice-asan\dependencies
cl %CODPORT_NOTICEFLAGS% /O2 /MD /Fo"notice-plain\\" /Fenotice-plain\actor_notice.exe /sourceDependencies notice-plain\dependencies %CODPORT_NOTICESOURCES% /link /OPT:REF /STACK:8388608 > notice-plain\compile.log || exit /b 1
notice-plain\actor_notice.exe > NOTICE_PLAIN.txt || exit /b 1
cl %CODPORT_NOTICEFLAGS% /O1 /MD /Zi /fsanitize=address /Fdnotice-asan\notice.pdb /Fo"notice-asan\\" /Fenotice-asan\actor_notice.exe /sourceDependencies notice-asan\dependencies %CODPORT_NOTICESOURCES% /link /OPT:REF /STACK:8388608 > notice-asan\compile.log || exit /b 1
notice-asan\actor_notice.exe > NOTICE_ASAN.txt || exit /b 1
fc /b NOTICE_PLAIN.txt NOTICE_ASAN.txt >nul || exit /b 1
findstr /c:"PASS native Actor grenade notice cases=18" NOTICE_PLAIN.txt || exit /b 1
cl /nologo /TC /O2 /W3 /WX /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I%CODPORT_NOTICEGAME% /Felocation_abi_probe.exe location_abi_probe.c || exit /b 1
location_abi_probe.exe "%CD%\game-acceptance\bin\qagamex86.dll" > GAME_ABI.txt || exit /b 1
type GAME_ABI.txt
