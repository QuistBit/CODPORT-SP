@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
python -B build/native-game-runtime/iteration-0432/compact/measure.py "%~1" plain asan "%~2" || exit /b 1
