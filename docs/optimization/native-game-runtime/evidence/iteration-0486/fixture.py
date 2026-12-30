from pathlib import Path
import hashlib,json
d=Path("docs/optimization/native-game-runtime/evidence/iteration-0480")
def previous(name):
    data=(d/name).read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()==json.loads((d/'MANIFEST.json').read_bytes())['files'][name]['sha256']
    return data.decode()
recipe=previous("fixture.py").replace('iteration-0480','iteration-0486')
recipe=recipe.replace("iteration-0469","iteration-0485").replace("skip={'gsc_fixture','gsc_native_imports','gsc_session','g_cod1_entity_host'}","skip={'g_cod1_entity_host','gsc_session'}").replace('len(objs)==56','len(objs)==58')
exec(recipe)
def unique(t,a,b):
    assert t.count(a)==1
    return t.replace(a,b)
put('filesystem.inc',previous('filesystem.inc').encode())
d=d.parent/'iteration-0478'
extra=previous('map.c')
extra=extra[extra.index('    if(scenario){'):extra.index('#include "select.inc"')].replace('if(scenario){','if(wide){')
d=d.parent/'iteration-0480'
src=previous('map.c')
src=unique(src,'    gsc_animation_catalog_free(cat);','''    GscAnimationCatalogEntry left,right;
    CHECK(gsc_animation_catalog_entry(cat,281,&left)&&gsc_animation_catalog_entry(cat,283,&right));
    CHECK(left.ordinal==282&&right.ordinal==284&&!left.flags&&!right.flags);
    gsc_animation_catalog_free(cat);''')
src=unique(src,'    initCalls=returns=',r'''    if(fault>=6)snprintf(source,sizeof(source),"#using_animtree(\"generic_human\");\nseed(){level.seed=41;}main(){level.a updateprone(%%%s,%%%s,1,0.2,1);wait 0.05;}",left.name,right.name);
'''+extra+'    initCalls=returns=')
src=unique(src,'for(backend=0;backend<2;backend++)for(scenario=0;scenario<11;scenario++)run();','''scenario=3;
    for(backend=0;backend<2;backend++)for(fault=0;fault<12;fault++){if(fault>=2&&fault<6)continue;wide=!!backend;run();}''')
src=unique(src,'level.a setanim(a);','level.a setanim(a,1,0.2,1);')
put('map.c',('int wide,fault;\n'+src).encode())
folder=w/'traced'
if __name__!='verify':folder.mkdir(exist_ok=True)
for f in ('g_cod1_entity_host.c','g_cod1_turret_host.inc','g_cod1_actor_generic_host.inc','g_cod1_actor_immediate_host.inc','g_cod1_actor_active_prone.inc'):
    data=(h/f).read_bytes()
    if f.endswith('generic_host.inc'):
        data=unique(data,b'ActorOverlap(borrowed,bytes,error,cap)||!ActorGenericBuild())return 0;',b'ActorOverlap(borrowed,bytes,error,cap)||(++blocked,!ActorGenericBuild()))return 0;')
    if f.endswith('active_prone.inc'):
        data=unique(data,b' if(!cod1GenericActors[lease.actorIndex].used)goto done;',b' ++graphChecks; if(!cod1GenericActors[lease.actorIndex].used)goto done; ++worldCopies;')
    if f.endswith('immediate_host.inc'):
        needle=b'static int ActorImmediateInvoke(void*unused,'
        data=unique(data,needle,b'#include "inspect.inc"\n'+needle)
        data=unique(data,b'  mapCommand=&scope;',b'  mapCommand=&scope; ++passed; inspect_command(mapCommand);')
    put('traced/'+f,data)
body=previous('probe.c')
body=unique(body,'void publish(', '#include "compare.inc"\nvoid publish(')
body=unique(body,'    assert(G_Cod1ActorPlacedMapResourcesLoad(&b));','    load_test(&b);')
body=body[:body.index('void prepared(')]+body[body.index('int liveActor('):]
body=unique(body,'case 10:case 4:++cod1Actors->serial;++cod1Sentients->serial;', 'case 4:++cod1ActorXAnim->tree.revision;')
body=unique(body,'case 5:++cod1LocoResources.revision;', 'case 5:++cod1ActorXAnim->tree.serverPoseRevision;')
assert body.count('!cod1ActorXAnim[0].tree.slots')==2
body=body.replace('!cod1ActorXAnim[0].tree.slots','!cod1ActorXAnim[0].tree.live&&ActorMapTreeForLease(&lease)')
body=unique(body,'    ActorGenericReset();','    retire_test();')
body=unique(body,'#include "gsc_host/g_cod1_entity_host.c"','static unsigned blocked,passed,graphChecks,worldCopies;\n#include "traced/g_cod1_entity_host.c"')
body=unique(body,'#include "bridge.inc"','''#undef G_Cod1MapReceiverView
#define G_Cod1MapReceiverView ObserveView
#include "bridge.inc"
#undef G_Cod1MapReceiverView
#define G_Cod1MapReceiverView ProbeMapReceiverView''')
body=unique(body,'#include "compare.inc"','')
body=unique(body,'void map_observe(void){','''#include "compare.inc"
void map_observe(void){
    if(armedCommand&&!changed&&(fault==1||cod1ActorLookOperation.busy))inject();
''')
body=unique(body,'    assert(q->method==GSC_ACTOR_ANIMATION_SET&&q->animation[0].ordinal==273&&q->now_ms==level.time);','''    assert(q->now_ms==level.time);
    if(fault<6)assert(q->method==GSC_ACTOR_ANIMATION_SET&&q->animation[0].ordinal==273);
    else assert(q->method==GSC_ACTOR_ANIMATION_UPDATE_PRONE&&q->animation[0].ordinal==282&&q->animation[1].ordinal==284);''')
body=unique(body,'    int ok=an->invoke(an->user,q,why,cap,cur,p);','''    beforeCall();
    int ok=an->invoke(an->user,q,why,cap,cur,p);
    afterCall();''')
put('probe.c',body.encode())
put('vfs.py',unique(previous('vfs.py'),'len(runs)==22','len(runs)==16').encode())
cmd=previous('probe.cmd').replace('iteration-0480','iteration-0486')
cmd=unique(cmd,' %N% %S% @objects.rsp',' %N% %V%/gsc_session.c @objects.rsp')
put('probe.cmd',cmd.encode())
