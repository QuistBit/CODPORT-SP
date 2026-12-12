@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul
if errorlevel 1 exit /b %errorlevel%
pushd "build\native-game-runtime\iteration-0416"
cl /nologo /TC /O2 /W3 /std:c11 /DWIN32 /DNDEBUG /I"candidate-src\src\game" /I"candidate-src\src\cgame" /Fe"check_abi81.exe" "check_abi81.c"
if errorlevel 1 exit /b %errorlevel%
check_abi81.exe "%CD%\game-final\bin\qagamex86.dll" "%CD%\..\delivery-fa1c2ac\windows-x86\bin\cgamex86.dll" > ABI_PAIR.txt
exit /b %errorlevel%
