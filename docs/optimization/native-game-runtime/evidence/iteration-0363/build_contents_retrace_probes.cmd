@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
pushd "build\native-game-runtime\iteration-0363" || exit /b 1
for %%S in (location_engine location_game) do (
    cl /nologo /TC /O2 /W4 /WX /wd4505 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /I"candidate-src\src\server" /I"candidate-src\src\game" /Fe%%S_probe.exe %%S_probe.c || exit /b 1
    cl /nologo /TC /O1 /W4 /WX /wd4505 /std:c11 /fp:precise /DWIN32 /DCOD1_GSC_TEST_WIP=1 /D_CRT_SECURE_NO_WARNINGS /fsanitize=address /Zi /I"candidate-src\src\server" /I"candidate-src\src\game" /Fo%%S_probe_asan.obj /Fe%%S_probe_asan.exe %%S_probe.c || exit /b 1
    %%S_probe.exe > %%S_probe.txt || exit /b 1
    %%S_probe_asan.exe > %%S_probe_asan.txt || exit /b 1
    fc /b %%S_probe.txt %%S_probe_asan.txt >nul || exit /b 1
    type %%S_probe.txt
)
findstr /c:"PASS native ENGINE exact suppressed slot cases=7" location_engine_probe.txt >nul || exit /b 1
python compare_forecast_loop.py RETAIL_FORECAST_LOOP.json location_game_probe.exe > FORECAST_PLAIN.txt || exit /b 1
python compare_forecast_loop.py RETAIL_FORECAST_LOOP.json location_game_probe_asan.exe > FORECAST_ASAN.txt || exit /b 1
fc /b FORECAST_PLAIN.txt FORECAST_ASAN.txt >nul || exit /b 1
type FORECAST_PLAIN.txt
location_game_probe.exe --contents > CONTENTS_PLAIN.txt || exit /b 1
location_game_probe_asan.exe --contents > CONTENTS_ASAN.txt || exit /b 1
fc /b CONTENTS_PLAIN.txt CONTENTS_ASAN.txt >nul || exit /b 1
findstr /c:"PASS native GAME contents retry cases=9" CONTENTS_PLAIN.txt >nul || exit /b 1
type CONTENTS_PLAIN.txt
cl /nologo /TC /O2 /W3 /WX /std:c11 /fp:precise /DWIN32 /D_CRT_SECURE_NO_WARNINGS /I"candidate-src\src\game" /Felocation_abi_probe.exe location_abi_probe.c || exit /b 1
location_abi_probe.exe "%CD%\game-checked\bin\qagamex86.dll" > LOCATION_ABI.txt || exit /b 1
type LOCATION_ABI.txt
exit /b 0
