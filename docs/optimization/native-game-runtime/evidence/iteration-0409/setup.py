from pathlib import Path
import sys,hashlib,zipfile
ev=Path('docs/optimization/native-game-runtime/evidence')
e=ev/'iteration-0407'
w=Path('build/native-game-runtime/iteration-0409')
base=w.parent/'iteration-0408'
def read(p):return p.read_text(encoding="utf-8")
def save(name,text):
    (w/name).write_bytes(text.rstrip().encode()+b'\r\n')
def part(name):return read(Path(__file__).with_name(name+'.inc')).strip()+'\n'
def between(text,start,stop):
    i=text.index(start)
    return text[i:text.index(stop,i+len(start))]
def copy(path):
    dest=w/path
    dest.parent.mkdir(parents=True,exist_ok=True)
    data=(base/path).read_bytes()
    if dest.exists():assert dest.read_bytes()==data
    else:dest.write_bytes(data)
for p in ('first.atr','second.atr','vfs/xmodel/c47','vfs/xmodelparts/c471','vfs/xmodel/crate_misc1','vfs/xmodelparts/crate_misc10'):copy(p)
with zipfile.ZipFile(Path(sys.argv[1])/'main/pak0.pk3') as z:data=z.read('vehicles/C47')
assert hashlib.sha256(data).hexdigest()=='e566983a0da3858f1046be948e6b93e9fd89b3ffe3bcda0b09d16e38d0595a91'
(w/'C47.def').write_bytes(data)
save('probe.cmd',read(e/'probe.cmd').replace('0407','0409'))
script=read(e/'slice.py').replace('0407','0409').replace('The provider owns the final compiled node count.','The sealed request carries the compiled node count.')
script=script.replace("+case(sv,'G_COD1_DOBJ_FREE')","+case(sv,'G_COD1_DOBJ_BUILD')+'\\n'+case(sv,'G_COD1_DOBJ_FREE')")
scope={}
exec(script,scope)
func=scope['func']
game=scope['game']
host=scope['host']
g=w/'candidate-src/src/game'
h=g/'gsc_host'
vehicles=read(h/'g_cod1_vehicle_host.inc')
deletion=read(h/'g_cod1_vehicle_delete.inc')
utils=read(g/'g_utils.c')
extra=(
    func(host,'uint64_t G_Cod1EntityMapEpoch(')+func(host,'int G_Cod1EntityCapture(')+
    func(game,'static void GscTestError( char *error,')+
    func(utils,'void G_SetOrigin( gentity_t *ent, vec3_t origin ) {')+
    func(utils,'void G_SetAngle( gentity_t *ent, vec3_t angle ) {')+
    'static char gscSoundIndices[256][128];\n'+
    vehicles[vehicles.index('#include "../g_cod1_vehicle.h"'):vehicles.index('typedef struct {uint64_t epoch,soundEpoch;')].replace('#include "../','#include "').replace('#include "g_cod1_vehicle_nodes.h"','#define COD1_GSC_TEST_WIP 1\n#include "g_cod1_vehicle_nodes.h"\n#undef COD1_GSC_TEST_WIP')+
    between(vehicles,'static int GscVehicleRef(', 'int G_Cod1VehicleMapCleanup(')+
    between(vehicles,'typedef struct {GscVehicleSpawnRequest request;', '#include "g_cod1_vehicle_methods.inc"')+
    deletion[:deletion.index('static int GscVehicleDeleteSlot(')]+
    'static int GscVehicleDeleteBeforeFree(const GscEntityRef *q){abort();return 0;}\n')
cut='/* The sealed request carries'
save('extracted.inc',read(w/'extracted.inc').replace(cut,extra+cut))
save('session_fixture.inc','static void interruptOwner(void);\n'+read(w/'session_fixture.inc').replace('return live&&!memcmp','interruptOwner();return live&&!memcmp'))
v=read(base/'host.c').replace('GscScriptModelTreeApply','GscEntityTreeApply')
v=v.replace('x=#animtree;t useAnimTree(x);','t.tree=#animtree;t useAnimTree(t.tree);').replace('wait 0.05;t useanimtree(x);','wait 0.05;t useanimtree(t.tree);')
v=v[:v.index('static int checkBoundary(')]+v[v.index('int main(void){'):]
v=v.replace('static int step(int now,','static int vehicleStep(int);\nstatic int step(int now,').replace('    if(visits==1){','    if(scenario)return vehicleStep(now);\n    if(visits==1){')
v=v.replace('int main(void){',part('test_host')+'int main(void){').replace('    compareDefinitions();','    loadVehicle();')
v=v[:v.index('    for(backend=0;backend<2;backend++)')]+'''    for(backend=0;backend<2;backend++){
        scenario=0;run();
        for(scenario=1;scenario<=4;++scenario)vehicleRun();
    }
    printf("request=%u row=%u\\n",(unsigned)sizeof(GscEntityTreeRequest),(unsigned)sizeof(GscVehicleRow));
    return 0;
}'''
save('host.c',v)
v=read(base/'engine.c')
v=v.replace('    assert(ent==SV_GentityNum(slot)', '''    if(ent->s.density==COD1_VEHICLE_NET_MARKER){
        assert(ent==SV_GentityNum(slot)&&!s->script&&cod1DObjInstances[slot]&&!ent->r.linked);
        ent->r.linked=qtrue;++links;return;
    }
    assert(ent==SV_GentityNum(slot)''')
save('engine.c',v+'\n'+part('test_engine'))
