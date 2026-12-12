from pathlib import Path
w=Path('build/native-game-runtime/iteration-0413')
s=(w/'host.c').read_text(encoding="utf-8")
def sub(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
sub('scenario<4','scenario<1')
i=s.index('    strcpy(source,')
j=s.index('    CHECK(gsc_session_prepare_program',i)
s=s[:i]+r'''    strcpy(source,"#using_animtree(\"animation_rig_parachute\");\nmain(){"
        "t=spawn(\"script_model\",(1,2,3));t setmodel(\"xmodel/c47\");"
        "t.animtree=#animtree;t.player_anim=%player_landing_roll;b=%parachute_idleA;"
        "t useAnimTree(t.animtree);wait 0.05;"
        "t animscripted(\"scriptedanimdone\",(4,5,6),(0,90,0),t.player_anim);"
        "t animscripted(\"again\",(4,5,6),(0,90,0),t.player_anim,\"normal\");"
        "t animscripted(\"loop\",(4,5,6),(0,90,0),b,\"normal\",%root);"
        "t animscripted(\"loop\",(4,5,6),(0,90,0),b);"
        "t stopanimscripted();t stopanimscripted();t delete();"
        "u=spawn(\"script_model\",(2,3,4));u setmodel(\"xmodel/crate_misc1\");"
        "u useAnimTree(#animtree);u stopanimscripted();wait 0.05;u delete();}");
''' + s[j:]
sub('CHECK(ok&&starts==4&&stops==2&&entries==6);','CHECK(ok&&!starts&&!stops&&!entries);')
sub('    ++entries;', '    CHECK(q->now_ms==50&&now==17050);\n    ++entries;')
(w/'field.c').write_bytes(s.encode())
cmd=(w/'probe.cmd').read_text()
cmd=cmd.split('cl %F%')[0]+r'''set "B=field-%~1"
if not exist %B% mkdir %B%
if "%K%"=="paired-asan" set "A=/O1 /Zi /fsanitize=address /Fd%B%\field.pdb"
cl %F% %A% /MD /sourceDependencies %B%\field.json /Fo%B%\ /Fe%B%\field.exe field.c /link %K%\engine.obj %K%\g_syscalls.obj %K%\gsc_session.obj %K%\gsc_fixture.obj %K%\gsc_native_imports.obj /OPT:REF /STACK:8388608 > %B%\compile.log 2>&1 || exit /b 1
%B%\field.exe > %B%.txt || exit /b 1
type %B%.txt
popd
'''
(w/'field.cmd').write_bytes(cmd.encode())
