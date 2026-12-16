@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
python -B -u build\native-game-runtime\iteration-0602\owner-study\integration\control.py
exit /b %errorlevel%
