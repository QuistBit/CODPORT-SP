@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
python build/native-game-runtime/iteration-0365/build_material_modules.py --output build/native-game-runtime/iteration-0365/modules-checked
exit /b %errorlevel%
