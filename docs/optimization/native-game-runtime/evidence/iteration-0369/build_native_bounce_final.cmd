@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul
if errorlevel 1 exit /b %errorlevel%
set "CODPORT_PROPOSAL_ROOT=%CD%\build\native-game-runtime\iteration-0369\candidate-src"
python docs/optimization/native-game-runtime/evidence/iteration-0101/build_proposal_game.py --output build/native-game-runtime/iteration-0369/game-final-owner
exit /b %errorlevel%
