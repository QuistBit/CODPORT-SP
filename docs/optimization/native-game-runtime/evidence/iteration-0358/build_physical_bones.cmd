call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul
if errorlevel 1 exit /b %errorlevel%
python build\native-game-runtime\iteration-0358\run_physical_bones.py build\native-game-runtime\iteration-0358\candidate-src build\native-game-runtime\iteration-0358\game-bone-cases
exit /b %errorlevel%
