from pathlib import Path
w=Path('build/native-game-runtime/iteration-0407')
s=w/'candidate-src/src/server'
g=s.parent/'game'
def body(p,pattern):
    data=p.read_bytes()
    start=data.index(pattern.encode())
    return data[start:data.index(b'\n}',start)+2]+b'\n'
(w/'spatial.inc').write_bytes((s/'sv_cod1_spatial.inc').read_bytes().split(b'static int CS_Contents(')[0])
(w/'basic.inc').write_bytes(body(g/'q_math.c','int VectorCompare(')+b''.join(
    body(g/'q_shared.c',name) for name in ['int Q_islower(', 'int Q_stricmpn(', 'int Q_stricmp(']))
def between(data,a,b):
    start=data.index(a)
    return data[start:data.index(b,start+len(a))]
def read(path):
    return path.read_text(encoding='utf-8')
def emit(name,data):
    (w/name).write_bytes(data.encode('utf-8'))
vm=read(g.parent/'qcommon/vm.c')
sv=read(s/'sv_game.c')
frame=read(s/'sv_cod1_frame_work.inc')
gm=read(g/'g_main.c')
def case(data,label):
    return between(data,'\tcase '+label+':','\n\tcase ')
def func(data,a):
    return between(data,a,'\n}\n')+'\n}\n'
dispatch='''/* x86 cdecl VM adapter uses its caller's argument area. */
__declspec(no_sanitize_address)
'''+func(vm,'int QDECL VM_DllSyscall(')+func(vm,'void *VM_ArgPtr(')+'''
#define VMA(x) VM_ArgPtr(args[x])
static int pairedDispatch(int *args){
    switch(args[0]){
'''+case(sv,'G_COD1_DOBJ_SCRIPT_MODEL')+'\n'+case(sv,'G_COD1_DOBJ_TREE')+'\n'+case(sv,'G_COD1_DOBJ_FREE')+'''
    case G_GET_CONFIGSTRING:
        assert(args[1]>=CS_MODELS && args[1]<CS_MODELS+MAX_MODELS);
        snprintf(VMA(2),args[3],"%s",sv.configstrings[args[1]]?sv.configstrings[args[1]]:"");return 0;
    case G_LINKENTITY: linkProbe(VMA(1));return 0;
    case G_MILLISECONDS: return 0;
    default: abort();
    }
}
#undef VMA
'''
emit('dispatch.inc',dispatch+frame.split('int SV_FrameSliceDrainMsec(')[0])
game=read(g/'gsc_host/g_cod1_gsc_test.c')
host=read(g/'gsc_host/g_cod1_entity_host.c')
maps=read(g/'g_cod1_mapspawn.h')
registry=read(g/'gsc_host/g_cod1_actor_registry.inc')
thread=read(g/'gsc_host/g_cod1_script_model_thread.inc')
emit('extracted.inc',
    between(read(g/'g_cod1_entity_host.h'),'typedef struct {\n    cod1SpatialActorKey_t key;', '#include "g_cod1_actor.h"')+
    func(host,'int G_Cod1EntitySameAllocation(')+func(host,'static int EntityValidate( void *user,')+
    func(host,'static void EntityError( char *error,')+
    func(registry,'static int ActorMapAvailable( void ) {')+
    func(registry,'static int ActorOwnerAllowed( const GscEntityRef *ref, int player ) {')+
    '\n'.join(line for line in maps.splitlines() if line.startswith('static ') and 'g_cod1ScriptModel' in line and ';' in line)+'\n'+
    func(maps,'int G_Cod1ScriptModelResolve( ')+
    thread.split('/* Actual supported spawn(model/origin)')[0]+
    between(host,'/* Only a bound owner enters here.', 'const GscEntityAccessHost *G_Cod1EntityAccessHost(')+
    between(game,'/* The provider owns the final compiled node count.', '#include "g_cod1_actor_methods_game.inc"'))
emit('frame.inc',between(gm,'enum { G_FRAME_CLOSED,','void G_ShutdownGame( int restart );')+
     func(gm,'static int G_OpenFrame(int levelTime) {')+func(gm,'static int G_RunFrameSliceImpl(')+
     func(gm,'static int G_RunFrameSlice(int levelTime,int budgetMs){')+func(gm,'int G_RunFrame(int levelTime){')+
     '''static int runCommand(int command,int arg0,int arg1) {
    switch(command) {
'''+''.join(case(gm,c)+'\n' for c in ['GAME_OPEN_FRAME','GAME_RUN_FRAME_SLICE','GAME_RUN_FRAME'])+'''
    default: abort();
    }
}
''')
e=Path("docs/optimization/native-game-runtime/evidence")
f=read(e/'iteration-0404/fixture.c')
emit("session_fixture.inc",between(f,'static int scenario,','static int receive(').replace('controls.setorigin=record;', 'controls.setorigin=record;access.setmodel=EntitySetModel;'))
f=read(e/'iteration-0405/fixture.c')
emit("model_fixture.inc",between(f,'server_t sv;', 'static void watch(')+
 'sharedEntity_t *SV_GentityNum(int slot) {return (sharedEntity_t*)((char*)sv.gentities+sv.gentitySize*slot);}\n'+
 between(f,'void SV_C1SP_ResetDraw','static void init(').replace('    ++reads;', '    ++reads;if(interruptLoad){interruptLoad=0;retireDuringLoad();}'))
