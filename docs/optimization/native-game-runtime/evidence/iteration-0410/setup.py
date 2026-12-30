from pathlib import Path
w=Path('build/native-game-runtime/iteration-0410')
base=w.parent/'iteration-0409'
e=Path('docs/optimization/native-game-runtime/evidence')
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
for p in ('first.atr','second.atr','vfs/xmodel/c47','vfs/xmodelparts/c471','vfs/xmodel/crate_misc1','vfs/xmodelparts/crate_misc10','C47.def'):copy(p)
script=read(e/'iteration-0409/setup.py')
exec(between(script,"save('probe.cmd'","v=read(base/'host.c')").replace('0409','0410'),dict(globals(),e=e/'iteration-0407'))
jobs=read(w/'candidate-src/src/game/gsc_host/g_cod1_map_animation_namespace.inc')
provider=between(jobs,'/* Only a certified map','static int GscMapAnimationNamespace(')
assert provider.strip()==part('provider').strip()
controls='''#include "gsc_declaration_namespace.h"
static uint64_t gscTestMapEpoch=77;
static int gscTestStopRequested;
void treeDispatched(void){++calls;}
'''
save('session_fixture.inc',read(w/'session_fixture.inc').replace('static GscSession *session;', 'static GscSession *gscTestSession;').replace('static uint64_t id;', 'static uint64_t gscTestId;'))
v=read(base/'host.c')
v=v.replace(between(v,'static int receive(','static int vehicleStep(int);'),controls+provider+'#define session gscTestSession\n#define id gscTestId\n'+part('intake'))
v=v.replace(between(v,'static int vehicleReceive(','static int vehicleStep(int now)'),"")
v=v.replace('    GscEntityTreeHost host={NULL,receive};\n','').replace('    GscEntityTreeHost host={NULL,vehicleReceive};\n','')
v=v.replace('    host.user=session;\n','')
target='''    CHECK(gsc_session_select_map_animation_namespace(session,&selection,error,sizeof(error)));
    CHECK(gsc_session_select_entity_tree(session,&host,error,sizeof(error)));'''
assert v.count(target)==2
v=v.replace(target,'    selectMap(&selection);')
v=v.replace('    CHECK(gsc_session_prepare_program(session,"diagnostic/tree.gsc",1,&id,error,sizeof(error)));','    CHECK(prepare());checkIntake();')
v=v.replace('childrenFreed==4&&guardChecks==9','childrenFreed==4')
v=v.replace('printf("backend=%d case=%d calls=%d visits=%u abi=%d\\n",backend,scenario,calls,visits,COD1_STATE_ABI);',
            'printf("backend=%d script=%d requests=%d visits=%u reads=%d\\n",backend,intake,calls,visits,attempts);')
v=v.replace('printf("backend=%d vehicle=%d calls=%d guards=%d childFree=%d\\n",backend,scenario,calls,guardChecks,childrenFreed);',
            'printf("backend=%d vehicle=%d requests=%d childFree=%d reads=%d\\n",backend,intake,calls,childrenFreed,attempts);')
v=v[:v.index('    for(backend=0;backend<2;backend++)')]+'''    boundaries();
    for(backend=0;backend<2;backend++){
        for(intake=0;intake<=1;++intake){
            scenario=0;run();
            scenario=1;vehicleRun();
        }
    }
    return 0;
}'''
save('host.c',v)
save('engine.c',read(base/'engine.c'))
d=read(w/'dispatch.inc')
anchor='static int pairedDispatch(int *args){'
assert d.count(anchor)==1
save('dispatch.inc',d.replace(anchor,'extern void treeDispatched(void);\n'+anchor+'\n    if(args[0]==G_COD1_DOBJ_TREE)treeDispatched();'))
