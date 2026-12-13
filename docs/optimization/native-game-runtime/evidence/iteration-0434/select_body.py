from pathlib import Path
import hashlib,json
root=Path('candidate-src/src')
pieces=[]
pins={}
def piece(name,start,end=None):
    raw=(root/name).read_bytes()
    pins[name]=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
    t=raw.decode('utf-8-sig').replace('\r\n','\n')
    a=t.index(start)
    b=t.index(end,a+len(start)) if end else t.index('\n}',a)+2
    pieces.append(t[a:b])
piece('game/q_shared.c','int Q_islower(')
piece('game/q_shared.c','int Q_stricmpn(')
piece('server/sv_game.c','sharedEntity_t *SV_GentityNum(')
s='server/sv_cod1_spatial.inc'
for n in ('CS_TableReady','CS_KeyEqual','CS_KeyValid'):piece(s,'static int '+n+'(')
piece('game/q_shared.c','int Q_stricmp(')
piece('server/sv_cod1_frame_work.inc','#include "sv_cod1_dobj_frame_work.h"','static int SV_CallDObjFrameWork(')
sp='server/sv_cod1_spatial.inc'
piece(sp,'typedef struct {','#include "sv_cod1_location_trace.h"')
piece(sp,'static cod1SpatialActorState_t cod1SpatialActors','static int cod1SpatialActive')
s='server/sv_cod1_dobj.inc'
piece(s,'#include "sv_cod1_dobj_pool.h"','static int CD_OwnedHull(')
piece(s,'static uint64_t cdScriptFrame;','static int CD_Eligible(')
pieces.append('static int CD_Eligible(const cod1SpatialActorKey_t *key,sharedEntity_t **out){abort();}')
piece(s,'static int CD_TransactionValid(','static void SV_Cod1DObjClearScene(')
piece(s,'static int CD_BuildModel(','int SV_Cod1DObjSceneReset(')
piece('server/sv_cod1_dobj_query.inc','static int CD_QueryResourcesValid(','/* R129')
pieces.append('#include "sv_cod1_play_api.inc"')
Path('query.inc').write_bytes(('\n'.join(pieces)+'\n').encode())
pieces.clear()
piece('server/sv_game.c','\tcase G_COD1_DOBJ_SCRIPT_TAG:','\tcase G_COD1_DOBJ_PLAYBACK:')
Path('dispatch.inc').write_bytes(('\n'.join(pieces)+'\n').encode())
pieces.clear()
piece('game/g_syscalls.c','int trap_Cod1DObjScriptTag(')
p='game/gsc_host/g_cod1_script_model_thread.inc'
piece(p,'/* Allocation authority','/* Returns one slot')
piece(p,'static int ScriptModelThreadBody(')
piece(p,'static int ScriptModelThreadCurrent(')
piece(p,'int G_Cod1ScriptTreeCurrent(')
piece(p,'GscScriptPlayback *G_Cod1ScriptPlayback(')
piece(p,'int G_Cod1ScriptTag(')
piece('game/gsc_host/g_cod1_gsc_test.c','/* Selected namespace belongs','static int GscTreeModelApply(')
Path('game_body.inc').write_bytes(('\n'.join(pieces)+'\n').encode())
Path('bodies.json').write_bytes((json.dumps(pins,indent=2)+'\n').encode())
