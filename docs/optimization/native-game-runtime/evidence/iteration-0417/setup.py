from pathlib import Path
w=Path('build/native-game-runtime/iteration-0417')
base=w.parent/'iteration-0416'
e=Path(__file__).resolve().parent
def read(p):return p.read_text(encoding="utf-8-sig")
def save(name,data):
    if isinstance(data,str):data=data.encode()
    (w/name).parent.mkdir(exist_ok=True,parents=True)
    (w/name).write_bytes(data)
for p in ['basic.inc','frame.inc','session_fixture.inc','dispatch.inc','model_fixture.inc','spatial.inc','first.atr','second.atr',*[p.relative_to(base) for p in (base/'vfs').rglob('*') if p.is_file()]]:
    save(p,(base/p).read_bytes())
c=w/'candidate-src/src'
g=c/'game'
h=g/'gsc_host'
def replace(start,stop,data):
    global a
    left=a.index(start);right=a.index(stop,left+len(start))
    a=a[:left]+data.rstrip()+'\n'+a[right:]
def piece(p,left,right):
    text=read(p)
    start=text.index(left)
    return text[start:text.index(right,start)].rstrip()
a=read(base/'extracted.inc')
replace('} GscTreeModel;', 'int G_Cod1EntitySameAllocation(',piece(g/'g_cod1_entity_host.h','} GscTreeModel;','#include "g_cod1_actor.h"'))
replace('/* Allocation authority','static int ScriptSetModelReady',piece(h/'g_cod1_script_model_thread.inc','/* Allocation authority','/* Actual supported spawn'))
a=a[:a.index('/* The sealed request')]+piece(h/'g_cod1_gsc_test.c','/* The sealed request','#include "g_cod1_actor_methods_game.inc"')+'\n'
save('extracted.inc',a)
a=read(base/'life.inc')
for marker in ['void G_Cod1EntityMapBegin( void ) {','void G_Cod1EntityMapEnd( void ) {']:
    old=piece(base/'candidate-src/src/game/gsc_host/g_cod1_entity_host.c',marker,'\n}')
    assert a.count(old)==1
    a=a.replace(old,piece(h/'g_cod1_entity_host.c',marker,'\n}'))
save('life.inc',a)
save('driver.inc',piece(h/'g_cod1_native_thread_frame.inc','typedef struct {GscSession*session;uint64_t id,epoch,generation;int now;} GscVehicleSessionFrame;','#include "g_cod1_trigger_queue_host.inc"')+'\n')
a=read(base/'host.c')
replace('#include "gsc_host/g_cod1_entity_playback.inc"','void treeDispatched',read(e/'step.inc'))
replace('/* Only a certified map','#define session',piece(h/'g_cod1_map_animation_namespace.inc','/* Only a certified map','static int GscMapAnimationNamespace('))
replace('static GscEntityRef receiver;','/* Execute the production',read(e/'slice.inc'))
replace('    stops=signals=', '    strcpy(source,','''    signals=wakes=postSteps=pauses=0;memset(&active,0,sizeof(active));
    CHECK(gsc_session_select_r237_frame_buckets(session,error,sizeof(error)));''')
replace('    if(scenario%4==1)strcat','    CHECK(gsc_session_prepare_program',r'''    if(scenario==4||scenario==6||scenario==5){
        if(scenario==5)strcat(source,"t waittillmatch(\"scriptedanimdone\",\"detach player\");");
        strcat(source,"u=spawn(\"script_model\",(2,3,4));u setmodel(\"xmodel/crate_misc1\");"
            "u useAnimTree(#animtree);u animscripted(\"scriptedanimdone\",(4,5,6),(0,90,0),%player_landing_roll);");
        if(scenario!=5)strcat(source,"t waittillmatch(\"scriptedanimdone\",\"detach player\");");
        if(scenario==6)strcat(source,"u delete();wait 0.05;t delete();}");
        else strcat(source,"t delete();wait 0.05;u delete();}");
    }else{
        if(scenario==1)strcat(source,"t waittillmatch(\"scriptedanimdone\",\"end\");");
        else strcat(source,"t waittillmatch(\"scriptedanimdone\",\"detach player\");");
        if(!scenario)strcat(source,"t delete();u=spawn(\"script_model\",(2,3,4));"
            "u setmodel(\"xmodel/crate_misc1\");wait 0.05;u delete();}");
        else if(scenario==2)strcat(source,"t stopanimscripted();wait 0.05;t delete();}");
        else if(scenario==3)strcat(source,"t setmodel(\"xmodel/crate_misc1\");"
            "t waittillmatch(\"scriptedanimdone\",\"end\");wait 0.05;t delete();}");
        else if(scenario==7)strcat(source,"t animscripted(\"scriptedanimdone\",(4,5,6),(0,90,0),%player_landing_roll);wait 0.05;t delete();}");
        else strcat(source,"wait 0.05;t delete();}");
    }''')
replace('    if(scenario<8){','    G_Cod1EntityMapEnd();',r'''    CHECK(wakes==1+(scenario==3));
    CHECK(signals==(scenario==1||scenario==3?3:scenario==4?2:1));
    CHECK(postSteps==(scenario==1||scenario==3||scenario==4?2:1));
    CHECK(pauses==(scenario<4?2:0));
    CHECK(!G_Cod1ScriptPlayingNext(4,&replacement));
    printf("signals=%u wakes=%u partial_currents=%u slices=%u\n",signals,wakes,postSteps,pauses);''')
a=a.replace('scenario<10','scenario<8').replace('(scenario>=8?GSC_SESSION_FAILED:GSC_SESSION_COMPLETED)','GSC_SESSION_COMPLETED')
save('host.c',a)
a=read(base/'engine.c')
a=a.replace('COD1_STATE_ABI==81','COD1_STATE_ABI==82').replace('SV_GentityNum(slot)->r.linked','SV_GentityNum(((cod1DObjFree_t*)args[1])->key.slot)->r.linked')
replace('static int modeNow;','void closed(int mode)',read(e/'engine.inc'))
save('engine.c',a)
save('probe.cmd',read(base/'probe.cmd').replace('0416','0417'))
