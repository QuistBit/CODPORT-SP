@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
set "W=build/native-game-runtime/iteration-0432/compact"
set "CODPORT_PROPOSAL_ROOT=%CD%\build\native-game-runtime\iteration-0432\compact\candidate-src"
python -B build/native-game-runtime/iteration-0386/build_proposal_engine.py --output %W%/engine-paired > %W%/engine.log 2>&1 || exit /b 1
