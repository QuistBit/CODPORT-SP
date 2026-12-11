@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
python build/native-game-runtime/iteration-0371/build_terminal_modules.py --output build/native-game-runtime/iteration-0371/modules-verified
exit /b %errorlevel%
