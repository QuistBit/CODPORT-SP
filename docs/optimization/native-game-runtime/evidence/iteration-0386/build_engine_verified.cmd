@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
set "CODPORT_PROPOSAL_ROOT=%CD%\build\native-game-runtime\iteration-0386\candidate-src"
python build/native-game-runtime/iteration-0386/build_proposal_engine.py --output build/native-game-runtime/iteration-0386/engine-candidate
exit /b %errorlevel%
