@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul
if errorlevel 1 exit /b %errorlevel%
pushd "build\native-game-runtime\iteration-0361"
for %%S in (location_engine location_game) do (
    cl /nologo /TC /O2 /W4 /WX /wd4505 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /I"candidate-src\src\server" /I"candidate-src\src\game" /Fe%%S_probe.exe %%S_probe.c
    if errorlevel 1 exit /b 1
    cl /nologo /TC /O1 /W4 /WX /wd4505 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /fsanitize=address /Zi /I"candidate-src\src\server" /I"candidate-src\src\game" /Fo%%S_probe_asan.obj /Fe%%S_probe_asan.exe %%S_probe.c
    if errorlevel 1 exit /b 1
    %%S_probe.exe > %%S_probe.txt
    if errorlevel 1 exit /b 1
    %%S_probe_asan.exe > %%S_probe_asan.txt
    if errorlevel 1 exit /b 1
    findstr /c:"PASS " %%S_probe.txt >nul || exit /b 1
    findstr /c:"PASS " %%S_probe_asan.txt >nul || exit /b 1
    type %%S_probe.txt
    type %%S_probe_asan.txt
)
python compare_forecast_loop.py RETAIL_FORECAST_LOOP.json location_game_probe.exe > FORECAST_PLAIN.txt || exit /b 1
python compare_forecast_loop.py RETAIL_FORECAST_LOOP.json location_game_probe_asan.exe > FORECAST_ASAN.txt || exit /b 1
type FORECAST_PLAIN.txt
type FORECAST_ASAN.txt
cl /nologo /TC /O2 /W3 /WX /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I"candidate-src\src\game" /Felocation_abi_probe.exe location_abi_probe.c
if errorlevel 1 exit /b 1
location_abi_probe.exe "%CD%\game-checked\bin\qagamex86.dll" > LOCATION_ABI.txt || exit /b 1
type LOCATION_ABI.txt
exit /b 0
