from pathlib import Path
import hashlib,json
root=Path('../iteration-0429/candidate-src/src')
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
piece('server/sv_cod1_dobj_pool.h','#include "sv_cod1_model_collision.h"','static void CD_ReleaseResource(')
s='server/sv_cod1_dobj.inc'
piece(s,'static uint64_t cod1DObjEpoch','static void CD_Mutated(')
piece(s,'static int CD_String(','static int CD_OwnedHull(')
piece('server/sv_cod1_dobj_query.inc','static int CD_QueryResourcesValid(','/* R129')
piece('server/sv_cod1_frame_work.inc','#include "sv_cod1_dobj_frame_work.h"','static int SV_CallDObjFrameWork(')
sp='server/sv_cod1_spatial.inc'
piece(sp,'typedef struct {','#include "sv_cod1_location_trace.h"')
piece(sp,'static cod1SpatialActorState_t cod1SpatialActors','static int cod1SpatialActive')
piece(s,'typedef struct cdAssets_s cdAssets_t;','static void CDPA_Release(')
piece(s,'typedef struct cdPlayback_s cdPlayback_t;','static int CDT_Active(')
piece(s,'static uint64_t cdScriptFrame;','\n')
piece(s,'static int CD_ScriptEligible(')
sp='server/sv_cod1_script_playback.inc'
piece(sp,'#include "../qcommon/cod1_actor_tree_clock14.h"','static void CDP_Destroy(')
piece(sp,'static int CDP_SameSpace(','static void CDP_Read(')
piece('server/sv_cod1_play_api.inc','static cdTree_t *CDPA_Find(','static int CDPA_Decode(')
Path('query.inc').write_bytes(('\n'.join(pieces)+'\n').encode())
Path('bodies.json').write_bytes((json.dumps(pins,indent=2)+'\n').encode())
