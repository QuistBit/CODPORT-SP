from pathlib import Path
import hashlib,json
d=Path("docs/optimization/native-game-runtime/evidence/iteration-0480")
def previous(name):
    data=(d/name).read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()==json.loads((d/'MANIFEST.json').read_bytes())['files'][name]['sha256']
    return data.decode()
recipe=previous("fixture.py").replace('iteration-0480','iteration-0484')
recipe=recipe.replace("iteration-0469","iteration-0484").replace("skip={'gsc_fixture','gsc_native_imports','gsc_session','g_cod1_entity_host'}","skip={'g_cod1_entity_host','gsc_fixture','gsc_session'}").replace('len(objs)==56','len(objs)==57')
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
src=unique(src,'    initCalls=returns=',r'''    if(!scenario){
        strcpy(ai,"main(){level.a=self;} precache(){} spawner(){}");
        strcpy(initScript,"main(){}");
        strcpy(source,"#using_animtree(\"generic_human\");\nseed(){level.seed=41;}main(){wait 0.05;}");
    }
'''+extra+'    initCalls=returns=')
src=unique(src,'for(backend=0;backend<2;backend++)for(scenario=0;scenario<11;scenario++)run();','''compareDefinitions();
    for(backend=0;backend<2;backend++)for(wide=0;wide<2;wide++){
        fault=scenario=0;run();
        scenario=3;run();
        if(wide)for(fault=1;fault<=2;fault++)run();
    }''')
put('map.c',('int wide,fault;\nvoid compareDefinitions(void);\n'+src).encode())
put('session.c',b'#include "gsc_session.c"\nGscRuntime*selectedRuntime(GscSession*s){return s->runtime;}\n')
# Count only entries reaching the old transaction guard.
folder=w/'traced'
if __name__!='verify':folder.mkdir(exist_ok=True)
for f in ('g_cod1_entity_host.c','g_cod1_turret_host.inc','g_cod1_actor_generic_host.inc'):
    data=(h/f).read_bytes()
    if f.endswith('generic_host.inc'):
        data=unique(data,b'ActorOverlap(borrowed,bytes,error,cap)||!ActorGenericBuild())return 0;',b'ActorOverlap(borrowed,bytes,error,cap)||(++blocked,!ActorGenericBuild()))return 0;')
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
body=unique(body,'#include "gsc_host/g_cod1_entity_host.c"','static unsigned blocked;\n#include "traced/g_cod1_entity_host.c"')
body=unique(body,'#include "bridge.inc"','''#undef G_Cod1MapReceiverView
#define G_Cod1MapReceiverView ObserveView
#include "bridge.inc"
#undef G_Cod1MapReceiverView
#define G_Cod1MapReceiverView ProbeMapReceiverView''')
body=unique(body,'#include "compare.inc"','')
body=unique(body,'void map_observe(void){','''#include "compare.inc"
void map_observe(void){
    if(fault==1&&seen==1&&cod1GenericOperation.busy&&!changed){
        retireDefinition(selectedRuntime(gscTestSession));++changed;
    }''')
body=unique(body,'    int ok=an->invoke(', '    blocked=0;\n    int ok=an->invoke(')
put('probe.c',body.encode())
put('vfs.py',unique(previous('vfs.py'),'len(runs)==22','len(runs)==12').encode())
cmd=previous('probe.cmd').replace('iteration-0480','iteration-0484')
cmd=unique(cmd,' %N% %S% @objects.rsp',' %N% wrapper.c session.c @objects.rsp')
put('probe.cmd',cmd.encode())
