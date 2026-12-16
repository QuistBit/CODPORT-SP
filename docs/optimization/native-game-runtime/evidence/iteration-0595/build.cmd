@echo off
setlocal
set "BASE=build\native-game-runtime"
set "W=%BASE%\iteration-0595"
set "P=%BASE%\iteration-0594"
if exist "%W%\observer" exit /b 1
if exist "%W%\PAIR.json" exit /b 1
if exist "build\native-campaign-runtime\e0597-natural-course" exit /b 1
"%BASE%\iteration-0458\pair.exe" "%CD%\%P%\game-fields\bin\qagamex86.dll" "%CD%\%BASE%\iteration-0593\observer\bin\cgamex86.dll" > "%W%\ABI_PAIR.txt" || exit /b 1
type "%W%\ABI_PAIR.txt"
python -B "%W%\inputs.py" iteration-0594 E0597 e0597-natural-course 97bfe2b047816b3f583d3c2001270b6ea9f8a277 || exit /b 1
python -B "%W%\controls.py" e0597-natural-course || exit /b 1
