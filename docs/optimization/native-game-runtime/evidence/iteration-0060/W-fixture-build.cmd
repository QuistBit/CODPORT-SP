@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvars64.bat" >vcvars.log 2>&1
if errorlevel 1 exit /b 1
cl /nologo /std:c++17 /EHsc /W4 /O2 /DUNICODE /D_UNICODE /DCODPORT_FIXTURE_W_WITNESS=1 "C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime\tools\automation\native_desktop_fixture.cpp" /Fe:"C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime\build\native-campaign-runtime\e0062-keyfixture\native_desktop_fixture.exe" /Fo:"C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime\build\native-campaign-runtime\e0062-keyfixture\native_desktop_fixture.obj" /link user32.lib gdi32.lib shell32.lib /SUBSYSTEM:WINDOWS >build.log 2>&1
exit /b %errorlevel%
