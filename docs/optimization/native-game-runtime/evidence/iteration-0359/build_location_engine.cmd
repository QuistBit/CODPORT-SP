@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul
if errorlevel 1 exit /b %errorlevel%
pushd "build\native-game-runtime\iteration-0359"
cl @sv_world.rsp > sv_world.txt 2>&1
set "CODPORT_ENGINE_RESULT=%errorlevel%"
type sv_world.txt
exit /b %CODPORT_ENGINE_RESULT%
