from pathlib import Path
w=Path('build/native-game-runtime/iteration-0427/clock')
here=Path(__file__).resolve().parent
def read(p):return p.read_text(encoding="utf-8-sig")
def emit(name,data):
    data=(data.rstrip()+'\n').encode()
    if __name__=='verify':assert (w/name).read_bytes()==data
    else:(w/name).write_bytes(data)
p=read(w.parent/'joint/vm.c')
emit('probe.c',p[:p.index('/* Real compile/link')]+read(here/'probe.inc'))
s=read(w/'candidate-src/src/game/gsc_host/g_cod1_entity_links.inc')
emit('context.inc',s[s.index('static int EntityLinkContext('):s.index('static int EntityLinkInvoke(')])
cmd=read(w.parent/'joint/bank.cmd').replace('0427\\joint','0427\\clock').split('set "S=')[0]+r'''set "K=probe-%~1"
set "B=..\joint\bank-%~1"
if not exist %K% mkdir %K%
set "A=/O2"
if "%~1"=="asan" set "A=/O1 /Zi /fsanitize=address /Fd%K%\probe.pdb"
cl %F% %A% /MD /sourceDependencies %K%\deps.json /Fo%K%\probe.obj /Fe%K%\probe.exe probe.c /link %B%\gsc_fixture.obj %B%\gsc_native_imports.obj /OPT:REF /STACK:8388608 > %K%\compile.log 2>&1 || exit /b 1
%K%\probe.exe > %K%.txt || exit /b 1
type %K%.txt
popd'''
emit('probe.cmd',cmd)
