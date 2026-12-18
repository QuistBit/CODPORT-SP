@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
python -I -B build\native-game-runtime\iteration-0659\bench.py bench %1 || exit /b 1
exit /b 0
