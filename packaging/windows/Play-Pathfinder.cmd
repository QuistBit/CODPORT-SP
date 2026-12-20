@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0" || exit /b 1
set "game=%~1"
if not defined game if exist "%~dp0..\Main\pak0.pk3" set "game=%~dp0.."
if not defined game if exist "%ProgramFiles(x86)%\Steam\steamapps\common\Call of Duty\Main\pak0.pk3" set "game=%ProgramFiles(x86)%\Steam\steamapps\common\Call of Duty"
if not defined game if exist "%ProgramFiles%\Steam\steamapps\common\Call of Duty\Main\pak0.pk3" set "game=%ProgramFiles%\Steam\steamapps\common\Call of Duty"
if not defined game set /p "game=Path to Call of Duty (2003) folder containing Main: "
if not defined game goto missing
set "game=%game:"=%"
for %%I in ("%game%") do set "game=%%~fI"
if not exist "%game%\Main\pak0.pk3" goto missing
set "bin=%~dp0bin"
set "gl=opengl32"
set "mode=6"
set "home=%~dp0profile-pathfinder"
if not exist "%home%\main" mkdir "%home%\main"
if not exist "%home%\main" goto error
if not exist "%home%\main\wolfconfig.cfg" echo // CODPORT-SP private profile>"%home%\main\wolfconfig.cfg"
cd /d "%bin%" || goto error
echo Assets: "%game%\Main"
echo Profile: "%home%"
echo Loading Pathfinder. First startup may take several minutes.
WolfSP.exe +set dedicated 0 +set fs_basepath "%home%" +set fs_homepath "%home%" +set fs_cdpath "%game%" +set fs_game main +set vm_game 0 +set vm_cgame 0 +set vm_ui 0 +set logfile 2 +set com_introplayed 1 +set r_allowSoftwareGL 1 +set r_glDriver "%gl%" +set r_fullscreen 0 +set r_mode %mode% +set r_ignorehwgamma 1 +set r_picmip 2 +set sv_fps 20 +set g_skill 1 +set ui_e0337ClickPregame 1 +spmap pathfinder
if errorlevel 1 goto error
exit /b 0
:missing
echo Cannot find Main\pak0.pk3. Drag the Call of Duty installation folder onto this CMD.
pause
exit /b 2
:error
echo Startup failed. Check "%home%\main\console.log".
pause
exit /b 1
