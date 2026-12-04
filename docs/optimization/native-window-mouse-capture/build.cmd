@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvars32.bat" >vcvars.log 2>&1
if errorlevel 1 exit /b 1
set "LIB=C:\Program Files\Microsoft Visual Studio\18\Community\VC\Tools\MSVC\14.52.37025\lib\x86;C:\Program Files (x86)\Windows Kits\10\Lib\10.0.26100.0\ucrt\x86;C:\Program Files (x86)\Windows Kits\10\Lib\10.0.26100.0\um\x86"
set "LINK="
set "_LINK_="
"C:\Program Files\Microsoft Visual Studio\18\Community\VC\Tools\MSVC\14.52.37025\bin\Hostx86\x86\cl.exe" @"C:\Users\Administrator\Documents\Codex\CODPORT-SP-window-capture-test\build\native-campaign-runtime\window-capture-candidate\compile.private.rsp" >compile.log 2>&1
if errorlevel 1 exit /b 2
"C:\Program Files\Microsoft Visual Studio\18\Community\VC\Tools\MSVC\14.52.37025\bin\Hostx86\x86\link.exe" @"C:\Users\Administrator\Documents\Codex\CODPORT-SP-window-capture-test\build\native-campaign-runtime\window-capture-candidate\link.private.rsp" >link.log 2>&1
if errorlevel 1 exit /b 3
exit /b 0
