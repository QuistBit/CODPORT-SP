@echo off
setlocal
call "%ProgramFiles%\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd build\native-game-runtime\iteration-0650 || exit /b 1
set "K=%~1"
if "%K%"=="plain" (set "F=/O2") else if "%K%"=="asan" (set "F=/O1 /Zi /fsanitize=address") else (exit /b 2)
set "TEMP=%CD%\%K%\temp"
set "TMP=%TEMP%"
if "%~2"=="run" goto verify
if exist "%K%" exit /b 2
mkdir "%TEMP%" || exit /b 1
cl /nologo /std:c11 /MT /W3 /fp:precise /Gy /D_CRT_SECURE_NO_WARNINGS /I..\iteration-0646\candidate-src\src\game /I..\..\..\docs\optimization\native-game-runtime\evidence\iteration-0649 /sourceDependencies %K%\deps.json /Fo%K%\check.obj /Fd%K%\check-c.pdb /Fe%K%\check.exe %F% check.c /link /INCREMENTAL:NO /OPT:REF /OPT:NOICF /PDB:%K%\check.pdb > %K%\compile.log 2>&1
if errorlevel 1 (type %K%\compile.log & exit /b 1)
if "%~2"=="build" goto done
:verify
set "ASAN_OPTIONS=halt_on_error=1:abort_on_error=1:detect_leaks=0"
%K%\check.exe input.bin %K%-actual.bin >%K%-output.log 2>&1
if errorlevel 1 (type %K%-output.log & exit /b 1)
type %K%-output.log
python -B -c "from pathlib import Path; a=Path('answers.bin').read_bytes(); b=Path('%K%-actual.bin').read_bytes(); print('matches',a==b,len(a),len(b),'bad rows',[i//44 for i in range(0,len(a),44) if a[i:i+44]!=b[i:i+44]][:8]); assert a==b"
if errorlevel 1 exit /b 1
:done
popd
exit /b 0
