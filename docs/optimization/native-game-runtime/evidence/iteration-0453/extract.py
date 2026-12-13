from pathlib import Path
import json
w=Path('build/native-game-runtime/iteration-0453')
s=w.parent/'iteration-0449/candidate-src/src'
def data(path):return (s/path).read_bytes().replace(b'\r\n',b'\n')
def piece(text,start,end):
    a=text.index(start)
    return text[a:text.index(end,a+len(start))]
def body(text,start):return piece(text,start,b'\n}')+b'\n}'
def emit(name,pieces):
    code=b'\n'.join(pieces)+b'\n'
    if __name__=='verify':assert (w/name).read_bytes()==code
    else:(w/name).write_bytes(code)
def struct_decl(text,tag):
    at=text.index(tag)
    return text[text.rindex(b'typedef struct',0,at):at+len(tag)]
m=data('qcommon/msg.c')
emit('codec.inc',[piece(m,b'static huffman_t msgHuff;',b'void MSG_WriteFloat('),
    piece(m,b'int MSG_ReadChar(',b'float MSG_ReadFloat('),
    piece(m,b'extern cvar_t *cl_shownet;',b'void MSG_WriteDelta('),
    piece(m,b'#define CHANGE_VECTOR_BYTES',b'#define PSF('),
    m[m.index(b'int msg_hData['):m.index(b'void MSG_initHuffman() {')],body(m,b'void MSG_initHuffman() {')])
sv=data('server/sv_world.c')
sc=data('server/sv_cod1_spatial.inc')
cg=data('cgame/cg_predict.c')
ss=data('cgame/cg_snapshot.c')
emit('types.inc',[struct_decl(data('game/g_cod1_actor.h'),b'} cod1ActorNativeEntityDefaults_t;'),struct_decl(sc,b'} cod1SpatialActorState_t;')])
emit('server.inc',[body(sc,start) for start in [b'static int CS_TableReady(',b'static int CS_KeyEqual(',b'static int CS_KeyValid(',b'static int CS_StateValid(']]+[
    body(data('server/sv_cod1_dobj_pool.h'),b'static int CD_Associated('),
    body(data('server/sv_cod1_actor_model_apply.inc'),b'static int CS_ModelLaneCurrent(int slot) {'),
    body(sc,b'static int CS_Contents('),
    body(sv,b'static int CS_ActorSnapshotPose('),body(sv,b'qboolean SV_Cod1UnmountedSnapshotCurrent(')])
emit('packing.inc',[piece(sv,b'if ( gEnt->r.bmodel ) {',b'// get the position')])
emit('client.inc',[piece(cg,b'static int cg_numSolidEntities;',b'/*\n====================\nCG_ClipMoveToEntities'),
    body(ss,b'static void CG_ResetEntity('),body(ss,b'static qboolean CG_SetNextSnap('),body(ss,b'static void CG_TransitionEntity(')])
emit('transition.inc',[piece(ss,b'// clear the currentValid flag',b'// check for playerstate transition events')])
emit('birth.inc',[piece(data('game/gsc_host/g_cod1_actor_registry.inc'),b'data.entity.mins[0] =',b'data.entity.cell01b4')])
pub=data("game/gsc_host/g_cod1_actor_unmounted_publisher.inc")
emit('publish.inc',[piece(pub,b'wire=c->body.s;',b'scripted=ActorScriptedClockSelected('),piece(pub,b'wire.cod1TurretActorVersion=scripted?',b'if(scripted){')])
