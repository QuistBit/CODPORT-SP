from pathlib import Path
import json
w=Path('build/native-game-runtime/iteration-0513')
def read(p):return (w/p).read_text(encoding="utf-8-sig")
def put(p,t):
    b=t.encode()
    if __name__=='verify':assert (w/p).read_bytes()==b,p
    else:(w/p).write_bytes(b)
def change(t,x,y):
    assert t.count(x)==1,x
    return t.replace(x,y)
info=json.loads(read('INDEX.json'))
assert info['absent']==[48,49] and len(info['children'])==15
q='static const unsigned group='+str(info['first_complete'])+',desc[]={'+','.join(map(str,info['children']))+'};\n'
s=change(read('support.inc'),'int MapCurrent(uint64_t epoch){map_observe();return map_live', 'static int watch_now(void);\nint MapCurrent(uint64_t epoch){map_observe();return watch_now()&&map_live')
put('life_support.inc',s)
s=change(read('map.c'),'#include "support.inc"','#include "life_support.inc"')
s=change(s,'static void run(void){',q+read('life_source.inc')+'\nstatic void run(void){')
s=s[:s.index('    k=272;')]+'''    life_source(cat);
    gsc_animation_catalog_free(cat);
'''+s[s.index('    initCalls=returns='):]
s=s[:s.index('    publish(s,id,compiled);')]+read('life_body.inc')
put('life_map.c',s)
f=change(read('filesystem.inc'),'static int opened,readsDone,closed,remaining;','static int opened,readsDone,closed,remaining,missing;')
f=change(f,'assert(fread(&remaining,4,1,stdin)==1&&remaining>0);','''assert(fread(&remaining,4,1,stdin)==1&&remaining>=0);
        if(!remaining){missing++;va_end(ap);return -1;}''')
put('life_filesystem.inc',f)
s=change(read('probe.c'),'#include "filesystem.inc"','#include "life_filesystem.inc"')
s=s[:s.index('    load_test(&b);')]+r'''    ActorPoolReset();cod1EntityReady=0;level.time=17050;level.num_entities=145;
    g_gametype.integer=GT_SINGLE_PLAYER;missing=0;
    assert(!G_Cod1ActorPlacedMapResourcesLoad(&b)&&missing==1&&opened&&readsDone==opened&&closed==opened&&!remaining);
    assert(!cod1PlacedBankBusy&&!cod1LocoResources.epoch&&!cod1LocoResources.count&&!cod1LocoResources.busy&&!cod1LocoStage);
    assert(!G_Cod1ActorPlacedMapDataCurrent(&b,v.declared));
    for(unsigned n=0;n<C1GA_COUNT;n++)assert(!cod1LocoResources.metadata[n]);
    ActorPoolReset();ActorGenericReset();assert(!cod1GenericMapOwner.program&&!cod1GenericTopology.count);
    gscTestSession=NULL;
    printf("vm=missing case=%d opened=%d closed=%d empty=1\n",fault,opened,closed);
}
'''+s[s.index('int liveActor('):]
put('life_probe.c',s)
v=read('vfs.py').replace("'test.exe'","'life.exe'").replace('len(runs)==24','len(runs)==2').replace("Path(kind+'-clips.json')","Path('life-'+kind+'-clips.json')")
v=change(v,'        assert key in index,key',"""        if key not in index:
            chain.append([digest(key.encode()),None,0,None])
            proc.stdin.write(bytes(4));proc.stdin.flush()
            continue""")
v=change(v,'step=len(runs)//2','''assert all(x[-1][1]==None and all(y[1] for y in x[:-1]) for x in runs)
assert runs[0][-1][0]!=runs[1][-1][0]
step=len(runs)//2''')
put('life_vfs.py',v)
cmd=read('probe.cmd')
cmd=cmd[:cmd.index('set "N=map.c')]+r'''if "%~3"=="vm" (
 cl %F% %A% /c life_session.c life_fixture.c > %K%\life-vm.log 2>&1 || exit /b 1
 popd
 exit /b 0
)
set "N=life_map.c life_probe.c"
if "%~3"=="map" set "N=life_map.c %K%\life_probe.obj"
if "%~3"=="probe" set "N=%K%\life_map.obj life_probe.c"
if "%~3"=="link" set "N=%K%\life_map.obj %K%\life_probe.obj"
'''+cmd[cmd.index('cl %F% %A% /Fe'):]
cmd=cmd.replace('test.exe','life.exe').replace('gsc_session.obj','life_session.obj').replace('gsc_fixture.obj','life_fixture.obj').replace('compile.log','life.log')
cmd=cmd.replace('vfs.py','life_vfs.py').replace('%K%.txt','life-%K%.txt')
put('life.cmd',cmd)
