@echo off
setlocal
set "W=%CD%\build\native-game-runtime"
"%W%\iteration-0458\pair.exe" "%W%\iteration-0602\game-fields\bin\qagamex86.dll" "%W%\iteration-0593\observer\bin\cgamex86.dll" > "%W%\iteration-0602\ABI_OBSERVER.txt" || exit /b 1
type "%W%\iteration-0602\ABI_OBSERVER.txt"
