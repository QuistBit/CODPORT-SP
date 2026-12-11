@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
python build\native-game-runtime\iteration-0373\extract_reference_probe.py || exit /b 1
python build\native-game-runtime\iteration-0373\prepare_item_control.py || exit /b 1
pushd build\native-game-runtime\iteration-0373 || exit /b 1
set "CODPORT_REFGSC=candidate-src\src\game\cod1_gsc"
set "CODPORT_REFFLAGS=/nologo /TC /Gy /W3 /std:c11 /fp:precise /DWIN32 /DNDEBUG /D_CRT_SECURE_NO_WARNINGS /I%CODPORT_REFGSC% /Iitem-control /I..\..\..\tools\tests"
cl %CODPORT_REFFLAGS% /O2 /MD /Fo"item-control\\" /Feitem-control\scalar_item.exe /sourceDependencies item-control\dependencies candidate-src\tools\tests\gsc_declaration_items_test.c %CODPORT_REFGSC%\gsc_session.c %CODPORT_REFGSC%\gsc_fixture.c %CODPORT_REFGSC%\gsc_native_imports.c /link /OPT:REF /STACK:8388608 > item-control\compile.log || exit /b 1
item-control\scalar_item.exe > SCALAR_ITEMS.txt || exit /b 1
findstr /c:"ITEM_RESULT cases=56 passed genuine_GAME=0" SCALAR_ITEMS.txt || exit /b 1
exit /b 0
