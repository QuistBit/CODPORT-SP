from pathlib import Path
w=Path('build/native-game-runtime/iteration-0446')
s=w/'candidate-src/src'
g=(s/'game/bg_misc.c').read_bytes()
m=(s/'qcommon/msg.c').read_bytes()
def piece(data,start,end):
    a=data.index(start)
    return data[a:data.index(end,a)]
def body(data,start):return piece(data,start,b'\n}')+b'\n}'
def emit(name,pieces):
    data=b'\n'.join(pieces)+b'\n'
    if __name__=='verify':assert (w/name).read_bytes()==data
    else:(w/name).write_bytes(data)
emit('msg.inc',[
    piece(m,b'static huffman_t msgHuff;',b'void MSG_WriteByte('),
    body(m,b'void MSG_WriteShort('),body(m,b'void MSG_WriteLong('),
    piece(m,b'int MSG_ReadChar(',b'float MSG_ReadFloat('),
    piece(m,b'extern cvar_t *cl_shownet;',b'void MSG_WriteDelta('),
    piece(m,b'void MSG_WriteDelta(',b'void MSG_ReadDeltaUsercmdKey('),body(m,b'void MSG_ReadDeltaUsercmdKey('),
    m[m.rindex(b'typedef struct {',0,m.index(b'} netField_t;')):m.index(b'} netField_t;')+len(b'} netField_t;')],
    *[x for x in m.splitlines() if x.startswith(b'#define FLOAT_INT_')],
    piece(m,b'#define PSF(',b'void MSG_initHuffman() {'),body(m,b'void MSG_initHuffman() {')])
import json,hashlib
ref=json.loads(Path('docs/optimization/native-game-runtime/evidence/iteration-0444/BUILD_INPUTS.json').read_bytes())['exact_inputs']
for name in ['bg_cod1_link_cmd.h','bg_cod1_link_stance.h','bg_cod1_posture_state.h','mode.inc']:
    data=(w.parent/'iteration-0444'/name).read_bytes()
    assert hashlib.sha256(data).hexdigest()==ref[name]['sha256']
    if name=='mode.inc':
        code=(s/'game/g_cod1_player_lifetime.inc').read_bytes()
        assert piece(code,b'enum { C1LINK_FREE',b'static int Cod1LinkTailMode')==data
    if __name__=='verify':assert (w/name).read_bytes()==data
    else:(w/name).write_bytes(data)

p=(w/'bg_cod1_link_stance.h').read_bytes()
a=p.index(b'        m->cmd.wbuttons&=')
b=p.index(b'\n    }',a)
emit('linked.inc',[p[:a]+b'        BG_Cod1StanceCorrection(m,next);'+p[b:]])
emit('add.inc',[body(g,b'void BG_AddPredictableEventToPlayerstate( int newEvent,')])
code=(s/'client/cl_input.c').read_bytes()
emit('keys.inc',[body(code,b'void IN_KeyDown( kbutton_t *b ) {'),body(code,b'void IN_KeyUp( kbutton_t *b ) {'),
    b'\n'.join(x for x in code.splitlines() if x.startswith((b'void IN_UpDown(',b'void IN_UpUp(',b'void IN_DownDown(',b'void IN_DownUp('))),
    b'#include "cl_cod1_stance.h"',body(code,b'void CL_ClearKeys('),
    b'static void registerInput(void){CL_Cod1StanceCommands();',
    b'\n'.join(x for x in code.splitlines() if b'Cmd_AddCommand' in x and any(t in x for t in (b'"+moveup"',b'"-moveup"',b'"+movedown"',b'"-movedown"'))),b'}'])
cv=(s/'qcommon/cvar.c').read_bytes()
emit('cvars.inc',[piece(cv,b'cvar_t      *cvar_vars;',b'void Cvar_Set( const char *var_name,'),body(cv,b'void Cvar_Set( const char *var_name,')])
ev=(s/'cgame/cg_event.c').read_bytes()
ps=(s/'cgame/cg_playerstate.c').read_bytes()
sys=(s/'cgame/cg_syscalls.c').read_bytes()
cl=(s/'client/cl_cgame.c').read_bytes()
emit('events.inc',[piece(ev,b'static void CG_Cod1StanceEvent(',b'/* Native turret packets'),b'assert(!event);\n}',
    body(ps,b'void CG_CheckPlayerstateEvents( playerState_t *ps,'),body(ps,b'void CG_CheckChangedPredictableEvents(')])
emit('traps.inc',[body(sys,b'void    trap_Cvar_Set('),body(sys,b'void trap_Cvar_VariableStringBuffer(')])
emit('route.inc',[piece(cl,b'case CG_CVAR_SET:',b'case CG_ARGC:')])
def cases(path,start,fmt):
    rows=json.loads((w/path).read_bytes())
    rows=rows['rows'] if isinstance(rows,dict) else rows
    return ('\n'.join(start+'('+fmt(r)+');' for r in rows)+'\n').encode()
emit('cases.inc',[cases('input.json','action',lambda r:json.dumps(str(r[0]))),
    cases('ordinary.json','request',lambda r:','.join(map(str,r[:4]))),
    cases('held.json','bound',lambda r:','.join(map(str,r[:5])))])
