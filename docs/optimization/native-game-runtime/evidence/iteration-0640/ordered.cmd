@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
set "CODPORT_PROPOSAL_ROOT=%CD%\build\native-game-runtime\iteration-0640\candidate-src"
python -B build\native-game-runtime\iteration-0640\ordered.py || exit /b 1
