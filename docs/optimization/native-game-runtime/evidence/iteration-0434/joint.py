from pathlib import Path
import shutil
w=Path('build/native-game-runtime/iteration-0434')
base=w.parent/'iteration-0417'
j=w/'joint'
j.mkdir(exist_ok=True)
src=w/'candidate-src/src'
g=src/'game'
h=g/'gsc_host'
def text(p):return p.read_text(encoding="utf-8-sig")
def piece(p,b,e):
    raw=text(p)
    start=raw.index(b)
    return raw[start:raw.index(e,start)].rstrip()
def save(name,data):
    if isinstance(data,str):data=data.encode()
    if __name__=='verify':assert (j/name).read_bytes()==data
    else:
        (j/name).parent.mkdir(exist_ok=True,parents=True)
        (j/name).write_bytes(data)
for name in ['basic.inc','frame.inc','session_fixture.inc','model_fixture.inc','spatial.inc','life.inc','driver.inc','first.atr','second.atr',*[p.relative_to(base) for p in (base/'vfs').rglob('*') if p.is_file()]]:
    save(name,(base/name).read_bytes())
def replace(b,e,new):
    global a
    start=a.index(b)
    a=a[:start]+new.rstrip()+'\n'+a[a.index(e,start+len(b)):]
a=text(base/'extracted.inc')
replace('} GscTreeModel;', 'int G_Cod1EntitySameAllocation(',piece(g/'g_cod1_entity_host.h','} GscTreeModel;','#include "g_cod1_actor.h"'))
replace('/* Allocation authority','static int ScriptSetModelReady',piece(h/'g_cod1_script_model_thread.inc','/* Allocation authority','/* Actual supported spawn'))
a=a[:a.index('/* The sealed request')]+piece(h/'g_cod1_gsc_test.c','/* The sealed request','#include "g_cod1_actor_methods_game.inc"')+'\n'
save('extracted.inc',a)
a=text(base/'dispatch.inc')
mark='\tcase G_COD1_DOBJ_PLAYBACK:'
a=a.replace(mark,piece(src/'server/sv_game.c','\tcase G_COD1_DOBJ_SCRIPT_TAG:',mark)+'\n'+mark)
save('dispatch.inc',a)
a=text(base/'engine.c').replace('COD1_STATE_ABI==82','COD1_STATE_ABI==83')
save('engine.c',a)
a=text(base/'host.c')
mark='static int GscMapSelectTreeNamespace('
insert=r"""
static unsigned tagBefore,tagAfter;
static int observeCall(void *user,const GscEntityTreeRequest *q,char *error,size_t cap,
    GscEntityTreeCurrent current,void *context){
    int selection=q->method==GSC_ANIMATION_USE_TREE;
    int ok=(selection?GscMapTreeInvoke:GscPlaybackInvoke)(user,q,error,cap,current,context);
    if(ok && (selection || q->method==GSC_ENTITY_NORMAL_START)){
        GscTreeModel *m=G_Cod1ScriptTreeAcquire(&q->entity);
        GscScriptPlayback *play=G_Cod1ScriptPlayback(&q->entity,m);
        cod1PlaySpace_t expected=GscTreeSpace(q);
        CHECK(m&&play&&!memcmp(&play->space,&expected,sizeof(expected)));
        if(selection)CHECK(!play->cursor);
        else CHECK(play->cursor);
        if(!strcmp(g_entities[q->entity.slot].model,"xmodel/c47")){
            cod1ScriptTagResult_t lookup,pose;
            CHECK(G_Cod1ScriptTag(&q->entity,m,"TAG_origin",-1,&lookup));
            CHECK(lookup.index==0&&!lookup.hasMatrix&&lookup.frame);
            if(selection){
                CHECK(G_Cod1ScriptTag(&q->entity,m,"tag_origin",lookup.index,&pose));
                CHECK(pose.hasMatrix&&pose.frame==lookup.frame);
                tagBefore++;
            }else tagAfter++;
        }
    }
    return ok;
}
static int observeSelect(void *u,const GscEntityTreeRequest *q,char *e,size_t n,GscEntityTreeCurrent f,void *c){
    CHECK(q->method==GSC_ANIMATION_USE_TREE);
    return observeCall(u,q,e,n,f,c);
}
"""
a=a.replace(mark,insert+mark).replace('host={session,GscMapTreeInvoke,GscPlaybackInvoke}','host={session,observeSelect,observeCall}')
a=a.replace('    for(backend=0;backend<2;backend++)','    for(backend=0;backend<2;backend++)').replace('scenario++)run();','scenario++)run();\n    printf("tag before=%u after=%u\\n",tagBefore,tagAfter);\n    CHECK(tagBefore==16&&tagAfter>=16);')
save('host.c',a)
