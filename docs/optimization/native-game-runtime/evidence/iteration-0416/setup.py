from pathlib import Path
import sys,zipfile
w=Path('build/native-game-runtime/iteration-0416')
base=w.parent/'iteration-0415'
e=Path(__file__).resolve().parent
def read(p):return p.read_text(encoding="utf-8-sig")
def save(name,data):
    if isinstance(data,str):data=data.encode()
    (w/name).parent.mkdir(exist_ok=True,parents=True)
    (w/name).write_bytes(data)
for p in ['basic.inc','frame.inc','session_fixture.inc','life.inc','model_fixture.inc','spatial.inc','first.atr','second.atr',*[p.relative_to(base) for p in (base/'vfs').rglob('*') if p.is_file()]]:
    save(p,(base/p).read_bytes())

c=w/'candidate-src/src'
g=c/'game'
h=g/'gsc_host'
for key in ['player_landing_roll','parachute_idleA']:save('vfs/xanim/'+key,(base/key).read_bytes())
def replace(start,stop,data):
    global a
    left=a.index(start);right=a.index(stop,left+len(start))
    a=a[:left]+data+'\n'+a[right:]
def piece(p,left,right):
    text=read(p)
    start=text.index(left)
    return text[start:text.index(right,start)].rstrip()
a=read(base/'extracted.inc')
replace('} GscTreeModel;', 'int G_Cod1EntitySameAllocation(',piece(g/'g_cod1_entity_host.h','} GscTreeModel;','#include "g_cod1_actor.h"'))
replace('/* Allocation authority','static int ScriptSetModelReady',piece(h/'g_cod1_script_model_thread.inc','/* Allocation authority','/* Actual supported spawn'))
a=a[:a.index('/* The sealed request')]+piece(h/'g_cod1_gsc_test.c','/* The sealed request','#include "g_cod1_actor_methods_game.inc"')+'\n'
save('extracted.inc',a)
a=read(base/'dispatch.inc')
a=a.replace('\tcase G_COD1_DOBJ_SCRIPT_MODEL:',piece(c/'server/sv_game.c','\tcase G_COD1_DOBJ_PLAYBACK:','\tcase G_COD1_DOBJ_SCRIPT_MODEL:')+'\n\tcase G_COD1_DOBJ_SCRIPT_MODEL:')
save('dispatch.inc',a)
a=read(base/'host.c')
replace('#include "bridge.h"','void treeDispatched', '#include "gsc_host/g_cod1_entity_playback.inc"')
a=a.replace('GscMapTreeInvoke,normalProvider','GscMapTreeInvoke,GscPlaybackInvoke')
replace('static unsigned signals','/* Execute the production',read(e/'step.inc'))
replace('    rowChecks=','    if(scenario>=4)','    stops=signals=wakes=postSteps=0;')
a=a.replace('view.state==GSC_SESSION_COMPLETED','view.state==(scenario>=8?GSC_SESSION_FAILED:GSC_SESSION_COMPLETED)')
a=a.replace('    CHECK(wakes==1+','    if(scenario<8){\n    CHECK(wakes==1+').replace('&&starts==1','')
a=a.replace('    G_Cod1EntityMapEnd();','    }\n    G_Cod1EntityMapEnd();')
replace('    loadClip(1,','    return 0;\n}', '''    for(backend=0;backend<2;backend++)
        for(scenario=0;scenario<10;scenario++)run();''')
save('host.c',a)
a=read(base/'engine.c')
a=a.replace('static void retireDuringLoad(void){abort();}', 'extern void duringRead(void);\nstatic void retireDuringLoad(void){duringRead();}')
a=a.replace('COD1_STATE_ABI==80','COD1_STATE_ABI==81')
a=a.replace('static int counted(int *args){', 'static int playback(int *);\nstatic int counted(int *args){\n    if(args[0]==G_COD1_DOBJ_PLAYBACK)return playback(args);')
replace('#include "bridge.h"','void lifecycle(int mode)',read(e/'engine.inc'))
a=a.replace('    if(mode%2){','''    modeNow=mode;loads=starts=stops=controls=0;
    assert(!cdAssetList);
    if(mode<8&&mode%2){''')
a=a.replace('    assert(s->owner&&s->owner->playback&&!s->client.tree);','''    if(mode>=8){
        assert(!interruptLoad&&loads==1&&!starts&&!stops);
        if(mode==8)assert(!s->owner&&!cdAssetList);
        else assert(s->owner&&s->owner->assets&&!s->owner->playback);
        assert(execute(GAME_RUN_FRAME_SLICE,17000,1)==COD1_FRAME_TAIL);
        assert(execute(GAME_RUN_FRAME,17000,0)==COD1_FRAME_DONE);
        return;
    }
    assert(s->owner&&s->owner->playback&&!s->client.tree);''')
a=a.replace('    printf("clock prepare=',r'''    assert(loads==1&&starts==1&&stops==(mode%4==2));
    printf("calls load=%u start=%u stop=%u controls=%u\n",loads,starts,stops,controls);
    printf("clock prepare=''')
a=a.replace('    assert(resets==1);','    assert(resets==1&&!cdAssetList);')
a=a.replace('    assert(sizeof(q)==120',r'''    printf("wire %u %u %u %u\n",sizeof(cod1PlayRequest_t),sizeof(cod1PlayLayout_t),sizeof(cod1PlayResult_t),sizeof(cod1PlayBatch_t));
    assert(sizeof(q)==120''')
save('engine.c',a)
cmd=read(base/'probe.cmd').replace('0415','0416')
save('probe.cmd',cmd.replace('type %K%.txt', 'copy /Y trajectory*.bin %K%\\ >nul || exit /b 1\ntype %K%.txt'))
