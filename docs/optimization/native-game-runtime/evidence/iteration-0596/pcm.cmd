@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
set "W=build\native-game-runtime\iteration-0596"
set "CODPORT_PROPOSAL_ROOT=%CD%\build\native-game-runtime\iteration-0594\candidate-src"
python -B "%W%\pcm.py" || exit /b 1
