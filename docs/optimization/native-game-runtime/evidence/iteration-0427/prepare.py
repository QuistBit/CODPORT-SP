"""Bind mixed Actor methods on the early map plan and observe catalog identity."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0427')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0426/candidate-src'
stage=w/'candidate-src'
game=Path('src')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def index(root):
    return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
def aggregate(d):
    return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
def apply(name, changes):
    p=game/name
    data=(base/p).read_bytes()
    for before,after in changes:
        x=before.encode()
        if x not in data:
            x=x.replace(b'\n',b'\r\n')
        if x not in data:
            import re
            hits=re.findall(rb'\r?\n'.join(re.escape(part) for part in before.encode().split(b'\n')),data)
            assert len(hits)==1,(p,before[:60])
            x=hits[0]
        assert data.count(x)==1,(p,before)
        y=after.encode()
        if b'\r\n' in x:y=y.replace(b'\n',b'\r\n')
        data=data.replace(x,y)
    if (stage/p).read_bytes() not in (data,(base/p).read_bytes()):
        raise RuntimeError(f'Preserving different local file {p}')
    if __name__=='verify':assert (stage/p).read_bytes()==data,p
    else:(stage/p).write_bytes(data)
source=index(base)
assert aggregate(source)['sha256']=='9d501677936c5f1feaa4922f92998613c96ea9fa93d02d5cf575d203e98f2cc8'
if __name__=='verify':assert stage.is_dir()
elif not stage.exists():shutil.copytree(base,stage)
def read(name):return (e/name).read_text(encoding="utf-8-sig").rstrip()
v='game/cod1_gsc/'
h='game/gsc_host/'
def before(tag,s):return (tag,s+'\n'+tag)
apply(v+'gsc_fixture.h',[before('int gsc_runtime_entity_clock(','''typedef struct {
 uint64_t program,source,instance,space,definition;
 unsigned declared,nodes;int rows_available;
} GscActorCatalogView;
GscActorCatalogView gsc_runtime_actor_catalog_view(const GscRuntime*,const GscAnimationCatalog*,uint64_t,GscMapExecutionCertificate);''')])
apply(v+'gsc_fixture.c',[before('int gsc_runtime_entity_clock(',read('view.inc'))])
apply(v+'gsc_session.h',[before('int gsc_session_select_map_scripted_pair(','''GscActorCatalogView gsc_session_map_actor_catalog_view(const GscSession*,uint64_t,uint64_t,GscMapExecutionCertificate,int);''')])
apply(v+'gsc_session_map_scripted_pair.inc',[before('int gsc_session_select_map_scripted_stop(',read('catalog.inc'))])
apply('game/g_cod1_actor_bootstrap.h',[before('int G_Cod1ActorPlacedMapResourcesLoad(','''int G_Cod1ActorPlacedMapDataCurrent(const cod1ActorBankOwner_t*,unsigned);''')])
apply(h+'g_cod1_actor_placed_init.inc',[before('int G_Cod1ActorPlacedInitReturn(',read('data.inc'))])
apply(h+'g_cod1_gsc_test.c',[
 before('static void GscTestInitPhase( int levelTime,int early ) {',read('map.inc')),
 before('            if(!strcmp(path,"maps/pathfinder.gsc")&&(!gsc_session_select_r222_actor_goal(',r'''            if(gscVehicleFramesSelected){
                if(!GscMapActorScriptedSelect(error,sizeof(error))){
                    G_Printf("[Actor catalog] mixed selection refused: %s\n",error);GscTestDrop();GscTestLeave();return;
                }
                G_Printf("[Actor catalog] selected prefix, direct start and explicit stop before link\n");
            }'''),
 before('    if (trap_Cvar_VariableIntegerValue("g_cod1GscStackVm")) {',r'''    if(gscVehicleFramesSelected&&gsc_session_r243_scripted_init_dependency_selected(gscTestSession)&&
       !GscMapActorBankReport(1)){
        G_Printf("[Actor catalog] prepared map source unavailable\n");GscTestDrop();GscTestLeave();return;
    }'''),
 before(' int selected=G_Cod1GscFeature47(C1CP47_F_PLACED_STATE);',r''' /* Map metadata is separately required by the linked scripted providers.
  * Acquire it without changing any placement or frame selection. */
 if(gscVehicleFramesSelected&&gsc_session_r243_scripted_init_dependency_selected(gscTestSession)){
  if(!GscTestEarlyPending()||!GscTestEarlyCurrent()||!GscLoadPlacedBanks()||
     !GscMapActorBankReport(0)||!GscTestEarlyCurrent()||!level.spawning||level.restarted){
   G_Printf("[Actor catalog] early map resources refused\n");return 0;
  }
 }''')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
if __name__=='verify':assert manifest==json.loads((w/'source.json').read_bytes())
else:(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
