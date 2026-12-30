@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
python -B "build\native-game-runtime\iteration-0622\verify.py" "%~1"
exit /b %errorlevel%
