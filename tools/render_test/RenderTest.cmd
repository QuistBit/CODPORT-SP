@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0" || exit /b 1
if not exist "%~dp0WolfSP.exe" goto incomplete
if not exist "%~dp0main\maps\render_test.bsp" goto incomplete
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
set "home=%~dp0render-profile"
if not exist "%home%\main" mkdir "%home%\main"
if not exist "%home%\main" goto error
if not exist "%home%\main\wolfconfig.cfg" echo // CODPORT-SP private profile>"%home%\main\wolfconfig.cfg"
echo Assets: "%game%\Main"
echo Profile: "%home%"
echo Loading render_test. Use the console command rt for help.
"%~dp0WolfSP.exe" +set dedicated 0 +set fs_basepath "%~dp0." +set fs_homepath "%home%" +set fs_cdpath "%game%" +set fs_game main +set vm_game 0 +set vm_cgame 0 +set vm_ui 0 +set logfile 1 +set com_introplayed 1 +set r_fullscreen 0 +set r_mode 6 +set r_ignorehwgamma 1 +set r_picmip 0 +set sv_fps 20 +set ui_e0337ClickPregame 1 +set con_notifytime 0 +set r_cod1NativeXModel 3 +spmap render_test
if errorlevel 1 goto error
exit /b 0
:incomplete
echo Extract the full ZIP before starting render_test.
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
