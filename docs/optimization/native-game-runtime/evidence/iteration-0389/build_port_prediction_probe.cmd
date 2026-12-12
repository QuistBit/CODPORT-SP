@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
set "PROBE=%~dp0port_predicted_anim_probe.c"
if "%~1"=="" exit /b 2
set "W=%~f1\"
if not exist "%W%" mkdir "%W%" || exit /b 1
cl /nologo /TC /std:c11 /O2 /MD /fp:precise /D_CRT_SECURE_NO_WARNINGS /Isrc\qcommon /Fo"%W%port_prediction.obj" /Fe"%W%port_prediction.exe" "%PROBE%" > "%W%port_prediction_compile.log" || exit /b 1
"%W%port_prediction.exe" > "%W%PORT_PREDICTION_PLAIN.txt" || exit /b 1
cl /nologo /TC /std:c11 /O1 /MD /fp:precise /Zi /fsanitize=address /D_CRT_SECURE_NO_WARNINGS /Isrc\qcommon /Fo"%W%port_prediction_asan.obj" /Fd"%W%port_prediction_asan.pdb" /Fe"%W%port_prediction_asan.exe" "%PROBE%" > "%W%port_prediction_asan_compile.log" || exit /b 1
"%W%port_prediction_asan.exe" > "%W%PORT_PREDICTION_ASAN.txt" || exit /b 1
fc /b "%W%PORT_PREDICTION_PLAIN.txt" "%W%PORT_PREDICTION_ASAN.txt" >nul || exit /b 1
type "%W%PORT_PREDICTION_PLAIN.txt"
