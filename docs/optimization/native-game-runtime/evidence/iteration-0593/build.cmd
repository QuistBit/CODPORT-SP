@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
set "BASE=build\native-game-runtime"
set "W=%BASE%\iteration-0593"
set "P=%BASE%\iteration-0592"
if exist "%W%\observer" exit /b 1
if exist "%W%\PAIR.json" exit /b 1
if exist "build\native-campaign-runtime\e0595-natural-entry" exit /b 1
set "CODPORT_PROPOSAL_ROOT=%CD%\%P%\candidate-src"
python -B "%W%\observer.py" > "%W%\observer.log" 2>&1 || exit /b 1
"%BASE%\iteration-0458\pair.exe" "%CD%\%P%\game-fields\bin\qagamex86.dll" "%CD%\%W%\observer\bin\cgamex86.dll" > "%W%\ABI_PAIR.txt" || exit /b 1
type "%W%\ABI_PAIR.txt"
python -B "%W%\inputs.py" iteration-0592 E0595 e0595-natural-entry d1cd991e9ac9d7d8ca103e202e1389a4d24ca281 || exit /b 1
python -B "%W%\controls.py" e0595-natural-entry || exit /b 1
