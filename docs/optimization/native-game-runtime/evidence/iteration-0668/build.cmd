@echo off
setlocal
if not "%~3"=="" exit /b 1
call "%ProgramFiles%\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvars32.bat" || exit /b 1
if /I not "%VSCMD_ARG_TGT_ARCH%"=="x86" exit /b 2
if defined CL exit /b 2
if defined _CL_ exit /b 2
if defined LINK exit /b 2
python -I -B "%~dp0assemble.py" "%~f1" "%~f2"
exit /b %errorlevel%
