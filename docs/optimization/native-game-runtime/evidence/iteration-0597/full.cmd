@echo off
setlocal
set "W=build\native-game-runtime\iteration-0597"
if exist "%W%\full" exit /b 91
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
python -B "%W%\candidate-src\tools\build_windows.py" --output "%W%\full" > "%W%\compile.log" 2>&1 || exit /b 2
set "P=build\native-game-runtime\iteration-0458"
"%P%\abi.exe" "%CD%\%W%\full\bin\qagamex86.dll" > "%W%\ABI_GAME.txt" || exit /b 3
"%P%\pair.exe" "%CD%\%W%\full\bin\qagamex86.dll" "%CD%\%W%\full\bin\cgamex86.dll" > "%W%\ABI_PAIR.txt" || exit /b 4
type "%W%\ABI_GAME.txt"
type "%W%\ABI_PAIR.txt"
