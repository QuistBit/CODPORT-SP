@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul
if errorlevel 1 exit /b %errorlevel%
set "CODPORT_LOCATION=build\native-game-runtime\iteration-0359"
set "PYTHONDONTWRITEBYTECODE=1"
set "PYTHONPATH=%CD%\build\native-game-runtime\iteration-0336\x86-tools"
for %%S in (location_probe location_probe_asan) do (
  "%CODPORT_LOCATION%\%%S.exe" > "%CODPORT_LOCATION%\%%S.txt"
  if errorlevel 1 exit /b 1
  python "%CODPORT_LOCATION%\compare_location_probe.py" "%CODPORT_LOCATION%\%%S.exe" "%CODPORT_LOCATION%\RETAIL_LOCATION_ADMISSION.json" "%~1" docs\optimization\native-game-runtime\evidence >> "%CODPORT_LOCATION%\%%S.txt"
  if errorlevel 1 exit /b 1
  type "%CODPORT_LOCATION%\%%S.txt"
)
exit /b 0
