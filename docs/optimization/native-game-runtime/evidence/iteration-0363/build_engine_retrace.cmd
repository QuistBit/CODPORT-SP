@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul
if errorlevel 1 exit /b %errorlevel%
pushd "build\native-game-runtime\iteration-0363"
for %%S in (sv_world sv_game) do (
    cl @%%S.rsp > %%S.txt 2>&1
    if errorlevel 1 (
      type %%S.txt
      exit /b 1
    )
)
exit /b 0
