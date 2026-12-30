@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul
if errorlevel 1 exit /b %errorlevel%
set "CODPORT_PROPOSAL_ROOT=%CD%\build\native-game-runtime\iteration-0362\fixture-src"
python docs/optimization/native-game-runtime/evidence/iteration-0101/build_proposal_game.py --output build/native-game-runtime/iteration-0362/game-fixture || exit /b 1
pushd "build\native-game-runtime\iteration-0362"
cl /nologo /TC /O2 /W3 /WX /std:c11 /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I"candidate-src\src\game" /Feforecast_cache_factory_driver.exe forecast_cache_factory_driver.c || exit /b 1
forecast_cache_factory_driver.exe "%CD%\game-fixture\bin\qagamex86.dll" "%~1" > CACHE_FACTORY.txt || exit /b 1
type CACHE_FACTORY.txt
exit /b 0
