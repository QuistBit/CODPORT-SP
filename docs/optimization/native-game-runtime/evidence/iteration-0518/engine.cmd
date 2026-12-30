@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
set "W=build\native-game-runtime\iteration-0518"
set "CODPORT_PROPOSAL_ROOT=%CD%\%W%\candidate-src"
python -B %W%\engine.py --output %W%\engine > %W%\engine.log 2>&1 || exit /b 1
