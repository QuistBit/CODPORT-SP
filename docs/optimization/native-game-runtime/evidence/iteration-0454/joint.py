from pathlib import Path
import shutil
w=Path('build/native-game-runtime/iteration-0454')
j=w/'joint'
base=w.parent/'iteration-0443/joint'
g=w/'candidate-src/src/game'
def read(p):return p.read_text(encoding="utf-8-sig")
def save(name,data):
    if isinstance(data,str):data=data.encode()
    if __name__=='verify':assert (j/name).read_bytes()==data,name
    else:
        (j/name).parent.mkdir(exist_ok=True,parents=True)
        (j/name).write_bytes(data)
for name in ['frame.inc','session_fixture.inc','model_fixture.inc','spatial.inc','driver.inc','first.atr','second.atr','extracted.inc','dispatch.inc','probe.inc','bank.inc',*[p.relative_to(base) for p in (base/'vfs').rglob('*') if p.is_file()]]:
    save(name,(base/name).read_bytes())
raw=read(g/'g_active.c')
save('endframe.inc',raw[raw.index('void ClientEndFrame( gentity_t *ent ) {'):].rstrip()+'\n')
engine=read(base/'engine.c').replace('COD1_STATE_ABI==84','COD1_STATE_ABI==85')
for flag,point in enumerate(['assert(s->owner&&s->owner->playback&&!s->client.tree);','assert(s->client.tree==s->owner&&s->owner->playback->names[0]);']):
    assert engine.count(point)==1
    engine=engine.replace(point,point+'\n    {extern void issue454(int);issue454(%d);}'%flag)
save('engine.c',engine)
host=read(base/'host.c').replace('#include "player.inc"','#include "exercise.inc"\n#include "player.inc"')
host=host.replace('    releaseHuman();','    releaseHuman();detached454();')
host=host[:host.index('        for(scenario=0;scenario<8;scenario++)run();')]+'''        for(scenario=0;scenario<=4;scenario+=2)run();
    CHECK(ftell(frames)==18*sizeof(playerState_t));fclose(frames);
    CHECK(goodTails==6&&detachTails==6&&preCopy==6&&deadTails==2&&checks454==42);
    printf("post calls=%d changed=%d\\n",calls454,changed454);
    printf("PASS physical=%u detach=%u interrupts=%d\\n",goodTails,detachTails,checks454);
    return 0;
}
'''
host=host.replace('int n;frames=fopen','extern void compare454(void);int n;compare454();frames=fopen')
save('host.c',host)
player=read(base/'player.inc')
needle='    CHECK(G_Cod1EntityLinkPlayerBound(&tailRef));'
assert player.count(needle)==1
player=player.replace(needle,needle+'''
    if(scenario==4){
        cod1CommandEdge_t prior,next;
        C1EntityLink before=cod1EntityLinks[0];
        CHECK(G_Cod1PlayerLinkEdge(&tailRef,&prior));
        CHECK(host->invoke(host->user,&q,err,sizeof(err),context,&level));
        CHECK(G_Cod1PlayerLinkEdge(&tailRef,&next));
        CHECK(!memcmp(&before,cod1EntityLinks,sizeof(before)));
        CHECK(next.binding==prior.binding+1 && next.revision==prior.revision);
    }''')
save('player.inc',player)
save('exercise.inc',read(w/'exercise.inc'))
# Isolate only the ordinary path. Keep the full bound entry, adjacent
# implementation and return. Observe after the real post-timer call.
pm=read(g/'bg_pmove.c')
idx=pm.index('int Pmove( pmove_t *pmove ) {')
pm=pm[:pm.index('\tint finalTime;',idx)]+'    abort();\n}\n'
at='    PM_Weapon();\n    return 1;'
assert pm.count(at)==1
pm=pm.replace(at,'''    playerState_t saved454=*m->ps;
    int before=m->ps->pm_time;
    PM_Weapon();
    {extern void afterTimer454(pmove_t *,int,int,const playerState_t *);afterTimer454(m,slice->msec,before,&saved454);}
    return 1;''')
save('life.inc',read(base/'life.inc').replace('gitem_t bg_itemlist[2];\nint bg_numItems=1;',''))
basic=read(base/'basic.inc')
save('basic.inc',basic[basic.index('int Q_islower'):])
def body(src,name):
    start=src.index(name)
    return src[start:src.index('\n}',start)+2]+'\n'
q=read(g/'q_shared.c')
more=''.join(body(q,k) for k in ('qboolean COM_BitCheck(', 'void COM_BitClear('))
more+=read(w/'unused.inc')+'\n'+read(w/'curve.inc')
save('movement.c', '#define GAMEDLL 1\n#define COD1_GSC_TEST_WIP 1\n'+pm+'\nvmCvar_t g_reloading;\n'+more)
