@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0" || exit /b 1
set "bin=%~dp0bin"
if not exist "%bin%\WolfSP.exe" set "bin=%~dp0."
for %%F in (WolfSP.exe qagamex86.dll cgamex86.dll uix86.dll main\maps\actor_benchmark.bsp main\maps\actor_benchmark.gsc) do if not exist "%bin%\%%F" goto incomplete
set "game=%~1"
if not defined game if exist "%~dp0Main\pak0.pk3" set "game=%~dp0."
if not defined game if exist "%~dp0..\Main\pak0.pk3" set "game=%~dp0.."
if not defined game if exist "%ProgramFiles(x86)%\Steam\steamapps\common\Call of Duty\Main\pak0.pk3" set "game=%ProgramFiles(x86)%\Steam\steamapps\common\Call of Duty"
if not defined game if exist "%ProgramFiles%\Steam\steamapps\common\Call of Duty\Main\pak0.pk3" set "game=%ProgramFiles%\Steam\steamapps\common\Call of Duty"
if not defined game set /p "game=Path to Call of Duty (2003) folder containing Main: "
if not defined game goto missing
set "game=%game:"=%"
for %%I in ("%game%") do set "game=%%~fI"
if not exist "%game%\Main\pak0.pk3" goto missing
set "home=%~dp0profile-actors"
if not exist "%home%\main" mkdir "%home%\main"
if not exist "%home%\main" goto error
cd /d "%bin%" || goto error
echo CODPORT-SP Actor Benchmark
echo Game data in "%game%\Main"
echo Private profile in "%home%"
echo Start from the diary for a manual run with 5 moving actors.
echo To change the scenario in the console, enter each command separately.
echo   set ab_case follow
echo   set ab_count 16
echo   spmap actor_benchmark
WolfSP.exe +set fs_basepath "." +set fs_homepath "%home%" +set fs_cdpath "%game%" +set logfile 1 +set com_introplayed 1 +set com_recommendedSet 1 +set r_fullscreen 0 +set r_mode 6 +set r_allowSoftwareGL 1 +set r_ignorehwgamma 1 +set r_picmip 1 +set r_cod1NativeXModel 3 +set sv_fps 20 +set com_maxfps 60 +set g_skill 1 +set ab_batch 0 +set ab_exit 0 +set ab_case move +set ab_count 5 +set ab_seed 2003 +spmap actor_benchmark
if errorlevel 1 goto error
exit /b 0
:incomplete
echo Missing CODPORT-SP modules or actor_benchmark map files.
pause
exit /b 3
:missing
echo Cannot find Main\pak0.pk3. Drag the Call of Duty installation folder onto this CMD.
pause
exit /b 2
:error
echo Startup failed. Check "%home%\main\console.log".
pause
exit /b 1
