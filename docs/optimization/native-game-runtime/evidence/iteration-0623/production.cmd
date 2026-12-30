@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
python -B "build\native-game-runtime\iteration-0623\production.py" || exit /b 1
pushd build\native-game-runtime\iteration-0623\native || exit /b 1
for %%F in (compile-7 compile-10 compile-11 compile-12 server.c cm.c) do (
 cl @%%F.rsp > %%F.log 2>&1 || exit /b 1
)
link /nologo /out:test.exe /OPT:REF server.obj cm.obj v59_curve_build.obj v59_load.obj v59_math.obj v59_narrow.obj v59_polylib.obj v59_query.obj > link.log 2>&1 || exit /b 1
test.exe fixture point <nul >nul || exit /b 1
popd
exit /b 0
